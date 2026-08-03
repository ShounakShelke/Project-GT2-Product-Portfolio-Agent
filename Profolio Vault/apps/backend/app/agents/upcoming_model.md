# upcoming_model.py

**Path:** `apps\backend\app\agents\upcoming_model.py`

## Imports
- `re`
- `app.schemas.research`

## Classes
- `UpcomingModelAgent`

## Functions
- `extract`
- `_allowed_source`
- `_source_confidence`
- `_valid_sentence`
- `_build_model`
- `_extract_name`
- `_vehicle_type`
- `_powertrain`
- `_launch_date`

## Source Code
```python
import re

from app.schemas.research import RawDocument, UpcomingModel


# Only accept sources that are clearly official OEM press/media/investor content
ACCEPTED_SOURCE_TERMS = (
    "press",
    "newsroom",
    "investor",
    "media-center",
    "media-release",
    "media_center",
    "press-release",
    "press_release",
    "auto-expo",
    "autoexpo",
    "auto_expo",
    "auto-show",
    "investor-relations",
    "ir.tatamotors",
    "ir.ashokleyland",
)

# Tier-1 OEM domains that are always accepted
ACCEPTED_OEM_DOMAINS = (
    "tatamotors.com",
    "ashokleyland.com",
    "bharatbenz.com",
    "daimler-india.com",
    "volvocars.com",
    "volvotrucks.com",
    "volvobuses.com",
    "scania.com",
    "mahindra.com",
    "eicher.in",
    "vectus.in",
    "eichers.in",
    "man.eu",
    "man.india",
    "forcemotors.com",
    "smlisuzu.com",
    "piaggio.com",
    "bajaj.com",
    "maruti.co.in",
    "isuzu.com",
    "isuzutrucks.co.in",
    "smltrucks.com",
    "jbm.in",
    "olaelectric.com",
    "ampere.live",
    "etergo.com",
    "euler.motors",
    "altigreenenergy.com",
    "evey.in",
    "switch-mobility.com",
    "electriclogitics.com",
)

# Source terms that indicate blogs, speculation, or unreliable content — always reject
REJECT_URL_TERMS = (
    "blog",
    "forum",
    "news-article",
    "speculation",
    "rumor",
    "whatsapp",
    "reddit",
    "quora",
    "facebook",
    "twitter",
    "instagram",
    "comment",
    "opinion",
)

# Patterns that indicate official upcoming model announcements
UPCOMING_TERMS = re.compile(
    r"\b(upcoming|future|expected launch|will launch|to launch|showcased|"
    r"prototype|concept|auto expo|auto show|unveil(?:ed)?|next-generation|"
    r"next generation|scheduled launch|planned launch|roadmap|ev roadmap)\b",
    re.IGNORECASE,
)
PRODUCT_TERMS = re.compile(
    r"\b(truck|bus|tractor|tipper|pickup|van|ev|electric vehicle|"
    r"commercial vehicle|hydrogen|fuel cell|battery electric)\b",
    re.IGNORECASE,
)

# Terms indicating content that must be rejected (navigation pollution etc.)
REJECT_TERMS = re.compile(
    r"\b(latest news|see more|workshop|training programme|sign in|"
    r"buy trucks|popular trucks|about us|contact us|rumor|speculation|"
    r"blog|forum|read more|subscribe|newsletter|launched in [a-z]+ \d{4})\b",
    re.IGNORECASE,
)

# Confidence levels by source class
SOURCE_CONFIDENCE_MAP = {
    "press": 90,
    "newsroom": 90,
    "investor": 88,
    "auto-expo": 85,
    "autoexpo": 85,
    "media-center": 85,
    "media_center": 85,
}


class UpcomingModelAgent:
    """Extract upcoming model announcements from official OEM sources only.

    Acceptance criteria (Phase-4/5):
    - Source URL must be from an accepted OEM domain OR contain accepted source terms.
    - Source must NOT contain any reject URL terms (blogs, forums, speculation).
    - Sentence must contain an upcoming/launch term AND a product type term.
    - Sentence must NOT match reject content patterns.
    - Maximum 5 upcoming models returned per OEM (highest confidence first).
    """

    def extract(self, oem: str, documents: list[RawDocument]) -> list[UpcomingModel]:
        rows: dict[str, UpcomingModel] = {}

        for doc in documents:
            if not self._allowed_source(doc.source_url):
                continue

            source_confidence = self._source_confidence(doc.source_url)
            text = " ".join(doc.raw_text.split())

            for sentence in re.split(r"(?<=[.!?])\s+", text):
                if not self._valid_sentence(sentence):
                    continue

                name = self._extract_name(oem, sentence)
                if name in rows:
                    # Keep the higher-confidence record
                    if source_confidence > rows[name].confidence:
                        rows[name] = self._build_model(
                            name, sentence, doc.source_url, source_confidence
                        )
                    continue

                rows[name] = self._build_model(name, sentence, doc.source_url, source_confidence)

        # Sort by confidence, return top 5
        sorted_models = sorted(rows.values(), key=lambda m: m.confidence, reverse=True)
        return sorted_models[:5]

    # ──────────────────────────────────────────────────────────────────────
    # Source acceptance
    # ──────────────────────────────────────────────────────────────────────

    def _allowed_source(self, url: str) -> bool:
        lowered = url.lower()
        # Reject known bad patterns first
        if any(term in lowered for term in REJECT_URL_TERMS):
            return False
        # Accept if it's a known OEM domain
        if any(domain in lowered for domain in ACCEPTED_OEM_DOMAINS):
            return True
        # Accept if it contains accepted press/media source terms
        if any(term in lowered for term in ACCEPTED_SOURCE_TERMS):
            return True
        return False

    def _source_confidence(self, url: str) -> int:
        lowered = url.lower()
        for term, conf in SOURCE_CONFIDENCE_MAP.items():
            if term in lowered:
                return conf
        # Default OEM page confidence
        if any(domain in lowered for domain in ACCEPTED_OEM_DOMAINS):
            return 80
        return 70

    # ──────────────────────────────────────────────────────────────────────
    # Sentence-level validation
    # ──────────────────────────────────────────────────────────────────────

    def _valid_sentence(self, sentence: str) -> bool:
        return (
            20 <= len(sentence) <= 400
            and bool(UPCOMING_TERMS.search(sentence))
            and bool(PRODUCT_TERMS.search(sentence))
            and not REJECT_TERMS.search(sentence)
        )

    # ──────────────────────────────────────────────────────────────────────
    # Model building
    # ──────────────────────────────────────────────────────────────────────

    def _build_model(
        self,
        name: str,
        sentence: str,
        source_url: str,
        confidence: int,
    ) -> UpcomingModel:
        return UpcomingModel(
            name=name,
            vehicle_type=self._vehicle_type(sentence),
            powertrain=self._powertrain(sentence),
            expected_launch=self._launch_date(sentence),
            description=sentence[:280],
            source_url=source_url,
            confidence=confidence,
        )

    def _extract_name(self, oem: str, sentence: str) -> str:
        # Prefer a model name pattern like "Tata Prima XL" or "BharatBenz 5532T"
        match = re.search(r"\b([A-Z][A-Za-z]+(?:\s+[A-Z0-9][A-Za-z0-9.\-]+){1,4})\b", sentence)
        if match:
            candidate = match.group(1).strip()
            # Only use if it's not a generic phrase
            generic = {
                "Auto Expo",
                "Upcoming Model",
                "Commercial Vehicle",
                "Electric Vehicle",
                "New Launch",
                "Press Release",
            }
            if candidate not in generic and len(candidate) > 5:
                if candidate.lower() != oem.lower():
                    return candidate
        return f"{oem} upcoming commercial vehicle programme"

    def _vehicle_type(self, sentence: str) -> str:
        lowered = sentence.lower()
        if "bus" in lowered or "coach" in lowered:
            return "Bus"
        if "tractor" in lowered and ("trailer" in lowered or "haulage" in lowered):
            return "Tractor"
        if "tipper" in lowered:
            return "Tipper"
        if "pickup" in lowered or "pick-up" in lowered:
            return "Pickup"
        if "electric" in lowered or "ev " in lowered or "battery" in lowered:
            return "Electric Commercial Vehicle"
        if "truck" in lowered:
            return "Commercial Truck"
        return "Commercial Vehicle"

    def _powertrain(self, sentence: str) -> str:
        lowered = sentence.lower()
        if "hydrogen" in lowered or "fuel cell" in lowered:
            return "Hydrogen Fuel Cell"
        if "electric" in lowered or "ev" in lowered or "battery" in lowered:
            return "Battery Electric"
        if "cng" in lowered or "compressed natural gas" in lowered:
            return "CNG"
        if "hybrid" in lowered:
            return "Hybrid"
        return "Internal Combustion / Platform TBD"

    def _launch_date(self, sentence: str) -> str:
        # Try to find a year or quarter
        year_match = re.search(r"\b(202[4-9]|203\d)\b", sentence)
        quarter_match = re.search(r"\bQ[1-4]\s*(?:FY)?(?:20)?\d{2}\b", sentence, re.IGNORECASE)
        if quarter_match:
            return quarter_match.group(0)
        if year_match:
            return year_match.group(0)
        if "launch" in sentence.lower():
            return "Announced launch roadmap — date not confirmed"
        return "Not publicly confirmed"

```
