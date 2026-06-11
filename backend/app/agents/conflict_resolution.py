from dataclasses import dataclass

from app.schemas.research import FactValue


SOURCE_CONFIDENCE = {
    "oem_pdf": 100,
    "oem_product_page": 95,
    "oem_brochure": 95,
    "vahan": 90,
    "arai": 90,
    "icat": 90,
    "truckdekho": 80,
    "cardekho": 80,
    "truck_junction": 80,
    "91trucks": 75,
    "commercial_vehicle_india": 70,
    "llm_inferred": 70,
}


@dataclass(frozen=True)
class ResolvedConflict:
    accepted: FactValue
    rejected: list[FactValue]
    reason: str


class ConflictResolutionAgent:
    def resolve(self, field_name: str, facts: list[FactValue]) -> ResolvedConflict | None:
        valid = [fact for fact in facts if fact.value and fact.value != "REJECT"]
        if not valid:
            return None
        accepted = max(valid, key=self._score)
        rejected = [fact for fact in valid if fact is not accepted and fact.value != accepted.value]
        reason = (
            f"Accepted {field_name} from the highest-confidence evidence "
            f"({self._score(accepted)}), with {len(rejected)} conflicting value(s) retained for audit."
        )
        return ResolvedConflict(accepted=accepted, rejected=rejected, reason=reason)

    def _score(self, fact: FactValue) -> int:
        method_score = SOURCE_CONFIDENCE.get(fact.recovery_method, 0)
        return max(method_score, fact.evidence_weight, fact.confidence)
