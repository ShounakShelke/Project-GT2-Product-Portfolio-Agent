from app.schemas.enums import VerificationStatus
from app.schemas.research import ExtractedProduct


class FactValidator:
    def validate(self, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        for product in products:
            for fact in product.attributes.values():
                if fact.value == "REJECT" or fact.evidence_weight <= 0:
                    fact.verification_status = VerificationStatus.REJECT
                elif fact.evidence_weight < 80:
                    fact.verification_status = VerificationStatus.PARTIAL
                else:
                    fact.verification_status = VerificationStatus.VERIFIED
        return products

