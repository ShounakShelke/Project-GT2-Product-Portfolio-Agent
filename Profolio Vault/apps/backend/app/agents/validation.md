# validation.py

**Path:** `apps\backend\app\agents\validation.py`

## Imports
- `re`
- `urllib.parse`
- `app.agents.product_validation`
- `app.schemas.enums`
- `app.schemas.research`
- `app.services.oem_registry`
- `app.services.zero_placeholder_policy`

## Classes
- `FactValidator`

## Functions
- `__init__`
- `validate`
- `_source_mismatch`
- `_field_value_is_plausible`
- `_max_number`

## Source Code
```python
import re
from urllib.parse import urlparse

from app.agents.product_validation import MenuCleanerAgent, ProductValidatorAgent
from app.schemas.enums import VerificationStatus
from app.schemas.research import ExtractedProduct
from app.services.oem_registry import load_oem_registry
from app.services.zero_placeholder_policy import is_placeholder


class FactValidator:
    def __init__(self) -> None:
        self.cleaner = MenuCleanerAgent()
        self.product_validator = ProductValidatorAgent()
        self.oem_domains = {
            profile.name: tuple(domain.lower() for domain in profile.domains)
            for profile in load_oem_registry()
        }

    def validate(self, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        accepted: list[ExtractedProduct] = []
        for product in products:
            if not self.product_validator.is_valid_product(product):
                continue
            for label, fact in product.attributes.items():
                fact.value = self.cleaner.clean_value(fact.value)
                if (
                    fact.value == "REJECT"
                    or fact.evidence_weight <= 0
                    or self._source_mismatch(product, fact.source)
                    or not self._field_value_is_plausible(label, fact.value)
                ):
                    fact.verification_status = VerificationStatus.REJECT
                    fact.value = "REJECT"
                elif fact.evidence_weight < 80:
                    fact.verification_status = VerificationStatus.PARTIAL
                else:
                    fact.verification_status = VerificationStatus.VERIFIED
            accepted.append(product)
        return accepted

    def _source_mismatch(self, product: ExtractedProduct, source: str) -> bool:
        if not source:
            return False
        expected_domains = self.oem_domains.get(product.manufacturer, ())
        if not expected_domains:
            return False
        host = urlparse(source).netloc.lower()
        if not host:
            return False
        if any(domain in host for domain in expected_domains):
            return False
        if any(
            token in host
            for token in (
                "cardekho",
                "truckjunction",
                "91trucks",
                "trucksbuses",
                "morth",
                "arai",
                "icat",
                "parivahan",
                "gov",
            )
        ):
            return False
        return True

    def _field_value_is_plausible(self, label: str, value: str) -> bool:
        lowered = label.lower()
        if value == "REJECT" or is_placeholder(value):
            return False
        if lowered in {"payload", "loading capacity", "gvw", "gvw/gtw", "gcw", "gtw"}:
            number = self._max_number(value)
            return number is not None and number > 0
        if "price" in lowered:
            return bool(re.search(r"\d", value))
        if lowered in {"primary application", "secondary application", "target industry"}:
            return len(value.strip()) >= 3 and "view more" not in value.lower()
        if lowered in {"image", "image url"}:
            return not any(
                term in value.lower() for term in ("logo", "banner", "homepage", "generic")
            )
        return True

    def _max_number(self, value: str) -> float | None:
        matches = re.findall(r"\d[\d,]*(?:\.\d+)?", value)
        if not matches:
            return None
        return max(float(item.replace(",", "")) for item in matches)

```
