# product_validation.py

**Path:** `apps\backend\app\agents\product_validation.py`

## Imports
- `re`
- `app.schemas.research`

## Classes
- `NavigationDetectorAgent`
- `MenuCleanerAgent`
- `ProductValidatorAgent`

## Functions
- `is_navigation_text`
- `clean_value`
- `__init__`
- `is_valid_product`

## Source Code
```python
import re

from app.schemas.research import ExtractedProduct


NAVIGATION_TERMS = (
    "about us",
    "contact us",
    "media center",
    "media centre",
    "news",
    "investor relations",
    "careers",
    "csr",
    "press release",
    "view more",
    "sign in",
)


class NavigationDetectorAgent:
    def is_navigation_text(self, text: str) -> bool:
        lowered = re.sub(r"\s+", " ", text).strip().lower()
        if not lowered:
            return False
        hits = sum(1 for term in NAVIGATION_TERMS if term in lowered)
        menu_density = len(re.findall(r"\b(view more|trucks|tippers|haulage|about us)\b", lowered))
        return hits >= 2 or menu_density >= 5


class MenuCleanerAgent:
    def clean_value(self, value: str) -> str:
        if NavigationDetectorAgent().is_navigation_text(value):
            return "REJECT"
        return re.sub(r"\s+", " ", value).strip()


class ProductValidatorAgent:
    def __init__(self) -> None:
        self.navigation = NavigationDetectorAgent()

    def is_valid_product(self, product: ExtractedProduct) -> bool:
        identity = f"{product.product_name} {product.category} {product.vehicle_type}"
        if self.navigation.is_navigation_text(product.product_name):
            return False
        if not product.product_name.strip():
            return False
        if re.fullmatch(
            r"(official website|homepage|home|about us|contact us)",
            product.product_name.strip(),
            re.IGNORECASE,
        ):
            return False
        return not self.navigation.is_navigation_text(identity)

```
