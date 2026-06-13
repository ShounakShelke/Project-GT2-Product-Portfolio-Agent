import json
import re

import httpx

from app.core.config import get_settings
from app.schemas.research import ExtractedProduct, FactValue


class GVWRecoveryAgent:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def recover_gvw(self, product: ExtractedProduct) -> FactValue | None:
        # Order: OEM Product Page -> OEM PDF -> OEM Brochure -> Gov Sources -> CV Sources -> LLM-assisted
        # Check existing facts first in order of tier
        gvw_labels = ["GVW", "GVW/GTW", "GCW", "Gross Vehicle Weight"]
        for label in gvw_labels:
            fact = product.attributes.get(label)
            if fact and fact.value and fact.value != "REJECT":
                return fact
                
        # If no fact exists, we try LLM-assisted recovery
        if not self.settings.enable_live_fetch or not self.settings.gemini_api_key:
            return None
            
        known = {
            label: fact.value
            for label, fact in product.attributes.items()
            if fact.value != "REJECT" and fact.verification_status.value != "REJECT"
        }
        
        prompt = (
            "Recover the GVW (Gross Vehicle Weight) for the commercial vehicle. "
            "Ensure you infer this value accurately based on known facts, name, category, and standard industry specs. "
            "Return strict JSON with keys: value, confidence, reason, source_tier. "
            "Determine the source_tier from where this data is typically found (1: OEM, 2: Gov, 3: CV Source). "
            f"Vehicle: {product.product_name}\nKnown facts: {json.dumps(known)}\nMissing: GVW"
        )
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent"
        )
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(url, params={"key": self.settings.gemini_api_key}, json={"contents": [{"parts": [{"text": prompt}]}]})
                response.raise_for_status()
                payload = response.json()
                
                candidates = payload.get("candidates", [])
                first = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
                content = first.get("content", {}) if isinstance(first, dict) else {}
                parts = content.get("parts", []) if isinstance(content, dict) else []
                text = "\n".join(str(part.get("text") or "") for part in parts if isinstance(part, dict)).strip()
                
                data = json.loads(re.search(r"\{.*\}", text, flags=re.DOTALL).group(0))
        except Exception:
            return None
            
        confidence = int(data.get("confidence") or 0)
        value = str(data.get("value") or "").strip()
        source_tier = int(data.get("source_tier") or 5)
        
        if confidence < 70 or not value:
            return None
            
        return FactValue(
            value=value,
            source=product.source_url,
            evidence_weight=min(confidence, 75),
            evidence_text=str(data.get("reason") or ""),
            source_tier=source_tier,
            confidence=confidence,
            recovery_method="llm_inferred"
        )
