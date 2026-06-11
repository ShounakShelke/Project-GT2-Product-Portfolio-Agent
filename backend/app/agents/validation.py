from app.agents.product_validation import MenuCleanerAgent, ProductValidatorAgent
from app.schemas.enums import VerificationStatus
from app.schemas.research import ExtractedProduct


class FactValidator:
    def __init__(self) -> None:
        self.cleaner = MenuCleanerAgent()
        self.product_validator = ProductValidatorAgent()

    def validate(self, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        accepted: list[ExtractedProduct] = []
        for product in products:
            if not self.product_validator.is_valid_product(product):
                continue
            for fact in product.attributes.values():
                fact.value = self.cleaner.clean_value(fact.value)
                if fact.value == "REJECT" or fact.evidence_weight <= 0:
                    fact.verification_status = VerificationStatus.REJECT
                elif fact.evidence_weight < 80:
                    fact.verification_status = VerificationStatus.PARTIAL
                else:
                    fact.verification_status = VerificationStatus.VERIFIED
            accepted.append(product)
        return accepted
