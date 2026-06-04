from app.schemas.enums import TrustLevel, VerificationStatus
from app.schemas.research import ExtractedProduct, TrustData


class TrustEngine:
    def assess(self, products: list[ExtractedProduct], official_source_count: int) -> TrustData:
        facts = [fact for p in products for fact in p.attributes.values()]
        accepted = [f for f in facts if f.verification_status != VerificationStatus.REJECT]
        rejected = [f for f in facts if f.verification_status == VerificationStatus.REJECT]
        partial = [f for f in accepted if f.verification_status == VerificationStatus.PARTIAL]

        base = 60
        base += min(20, official_source_count * 5)
        base += min(20, len(accepted) * 2)
        base -= min(20, len(rejected) * 3)
        base -= min(10, len(partial) * 2)
        score = max(0, min(100, base))

        if score >= 90:
            level = TrustLevel.TRUSTED
            cross = "Passed"
        elif score >= 60:
            level = TrustLevel.PARTIALLY_TRUSTED
            cross = "Partial"
        else:
            level = TrustLevel.NOT_TRUSTED
            cross = "Failed"

        return TrustData(
            score=score,
            evidenceCount=len(accepted),
            officialSources=official_source_count,
            crossVerification=cross,
            level=level,
        )
