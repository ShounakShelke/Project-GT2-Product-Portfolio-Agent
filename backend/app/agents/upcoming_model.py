import re

from app.schemas.research import RawDocument, UpcomingModel


UPCOMING_SOURCE_TERMS = ("press", "newsroom", "investor", "auto-expo", "autoexpo", "media", "media-center", "press-release")
UPCOMING_TERMS = re.compile(r"\b(upcoming|future|expected launch|will launch|to launch|showcased|prototype|concept|auto expo)\b", re.IGNORECASE)
PRODUCT_TERMS = re.compile(r"\b(truck|bus|tractor|tipper|pickup|van|commercial vehicle|electric vehicle|ev)\b", re.IGNORECASE)
REJECT_TERMS = re.compile(r"\b(latest news|see more|workshop|training|sign in|buy trucks|popular trucks|about us|contact us|rumor|speculation|blog|forum)\b", re.IGNORECASE)
REJECT_URL_TERMS = ("blog", "forum", "news-article", "speculation")


class UpcomingModelAgent:
    def extract(self, oem: str, documents: list[RawDocument]) -> list[UpcomingModel]:
        rows: dict[str, UpcomingModel] = {}
        for doc in documents:
            if not self._allowed_source(doc.source_url):
                continue
            text = " ".join(doc.raw_text.split())
            for sentence in re.split(r"(?<=[.!?])\s+", text):
                if not self._valid_sentence(sentence):
                    continue
                name = self._name(oem, sentence)
                rows.setdefault(
                    name,
                    UpcomingModel(
                        name=name,
                        vehicle_type=self._vehicle_type(sentence),
                        powertrain=self._powertrain(sentence),
                        expected_launch="Announced launch roadmap" if "launch" in sentence.lower() else "Not publicly confirmed",
                        description=sentence[:220],
                        source_url=doc.source_url,
                        confidence=80,
                    ),
                )
        return list(rows.values())[:5]

    def _allowed_source(self, url: str) -> bool:
        lowered = url.lower()
        if any(term in lowered for term in REJECT_URL_TERMS):
            return False
        return any(term in lowered for term in UPCOMING_SOURCE_TERMS) or any(term in lowered for term in ("tatamotors", "ashokleyland", "bharatbenz", "volvo", "scania"))

    def _powertrain(self, sentence: str) -> str:
        lowered = sentence.lower()
        if "hydrogen" in lowered or "fuel cell" in lowered:
            return "Hydrogen fuel cell"
        if "electric" in lowered or "ev" in lowered or "battery" in lowered:
            return "Battery electric"
        return "Internal combustion or platform"

    def _valid_sentence(self, sentence: str) -> bool:
        return (
            20 <= len(sentence) <= 320
            and bool(UPCOMING_TERMS.search(sentence))
            and bool(PRODUCT_TERMS.search(sentence))
            and not REJECT_TERMS.search(sentence)
        )

    def _name(self, oem: str, sentence: str) -> str:
        match = re.search(r"\b([A-Z][A-Za-z]+(?:\s+[A-Z0-9][A-Za-z0-9.-]+){1,4})\b", sentence)
        if match:
            return match.group(1).strip()
        return f"{oem} upcoming commercial vehicle program"

    def _vehicle_type(self, sentence: str) -> str:
        lowered = sentence.lower()
        if "bus" in lowered:
            return "Bus"
        if "tractor" in lowered:
            return "Tractor"
        if "electric" in lowered or "ev" in lowered:
            return "Electric commercial vehicle"
        if "truck" in lowered:
            return "Commercial truck"
        return "Commercial vehicle"
