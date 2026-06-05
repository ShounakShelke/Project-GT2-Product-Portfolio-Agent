from app.schemas.enums import TrustLevel, VerificationStatus
from app.schemas.research import ExtractedProduct, TrustData


class TrustEngine:
    def assess(self, products: list[ExtractedProduct], official_source_count: int) -> TrustData:
        facts = [fact for p in products for fact in p.attributes.values()]
        accepted = [f for f in facts if f.verification_status != VerificationStatus.REJECT]
        rejected = [f for f in facts if f.verification_status == VerificationStatus.REJECT]
        partial = [f for f in accepted if f.verification_status == VerificationStatus.PARTIAL]

        if not facts and official_source_count == 0:
            score = 0
        else:
            base = 60
            base += min(20, official_source_count * 5)
            base += min(20, len(accepted) * 2)
            base -= min(20, len(rejected) * 3)
            base -= min(10, len(partial) * 2)
            score = max(0, min(100, base))

        if score >= 71:
            level = TrustLevel.TRUSTED
            cross = "Passed"
            badge = "GREEN"
        elif score >= 50:
            level = TrustLevel.SOMEHOW_TRUSTED
            cross = "Partial"
            badge = "ORANGE"
        else:
            level = TrustLevel.NOT_TRUSTED
            cross = "Failed"
            badge = "RED"

        return TrustData(
            score=score,
            evidenceCount=len(accepted),
            officialSources=official_source_count,
            crossVerification=cross,
            level=level,
            missingInformation=len(rejected),
            conflictingInformation=0,
            status=level.value,
            badge=badge,
        )
