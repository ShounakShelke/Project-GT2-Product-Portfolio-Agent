# payload_agent.py

**Path:** `apps\backend\app\services\recovery\agents\payload_agent.py`

## Imports
- `typing`
- `re`
- `app.services.recovery.agents.base`
- `app.utils.scraper_utils`

## Classes
- `PayloadRecoveryAgent`

## Functions
- `_extract_number`

## Source Code
```python
from typing import List, Optional
import re
from app.services.recovery.agents.base import BaseRecoveryAgent, RecoveryResult
from app.utils.scraper_utils import TieredScraperMixin


class PayloadRecoveryAgent(BaseRecoveryAgent, TieredScraperMixin):
    """
    Recovers Payload.
    Keywords: payload, loading capacity, cargo capacity, carrying capacity, load body capacity.
    Fallback logic: GVW - Kerb Weight.
    """

    def _extract_number(self, text: str) -> Optional[str]:
        # Simple extraction logic to pluck raw number
        match = re.search(
            r"(?i)(?:payload|loading capacity|cargo capacity).*?([\d,]+(?:\.\d+)?)\s*(kg|tons|lbs)",
            text,
        )
        if match:
            return f"{match.group(1).replace(',', '')} {match.group(2)}"
        return None

    async def _handle_tier(self, tier: int) -> List[RecoveryResult]:
        keywords = ["payload", "loading capacity", "kerb weight"]
        raw_text = await self.execute_tiered_search(
            self.oem_name, self.product_name, tier, keywords
        )

        if raw_text:
            val = self._extract_number(raw_text)
            if val:
                return [
                    RecoveryResult(
                        value=val,
                        source_url="scraped_live_domain",  # Can be extracted better but placeholder for now
                        source_tier=tier,
                        source_title=f"Live scrape tier {tier}",
                        recovery_method="live_scrape",
                        confidence=85 - (tier * 5),
                        evidence="Extracted from raw web text",
                    )
                ]
        return []

    async def extract_from_tier_1(self) -> List[RecoveryResult]:
        return await self._handle_tier(1)

    async def extract_from_tier_2(self) -> List[RecoveryResult]:
        return await self._handle_tier(2)

    async def extract_from_tier_3(self) -> List[RecoveryResult]:
        return await self._handle_tier(3)

    async def extract_from_tier_4(self) -> List[RecoveryResult]:
        return await self._handle_tier(4)

    async def extract_from_tier_5(self) -> List[RecoveryResult]:
        # Handled by batched LLM
        return []

```
