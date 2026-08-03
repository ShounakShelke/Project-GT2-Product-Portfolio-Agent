# synchronization.py

**Path:** `apps\backend\app\services\synchronization.py`

## Imports
- `typing`
- `app.schemas.research`

## Classes
- `SynchronizationService`

## Functions
- `__init__`
- `sync_crawled_data`
- `_extract_products`
- `_normalize`
- `_is_valid`
- `_find_existing_product`
- `_update_product`
- `_insert_product`

## Source Code
```python
from typing import List, Dict, Any, Optional

# Mock models for DB operations
from app.schemas.research import ExtractedProduct


class SynchronizationService:
    def __init__(self):
        # Initialize DB sessions or repositories here
        pass

    def sync_crawled_data(
        self, manufacturer: str, crawled_pages: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Processes crawled pages, extracts products, normalizes them, and merges them into the database.
        Returns a summary of changes.
        """
        stats = {
            "pages_processed": len(crawled_pages),
            "products_found": 0,
            "new_products_inserted": 0,
            "existing_products_updated": 0,
        }

        # 1. Extraction: (In real code, pass page content to an LLM extractor)
        extracted_products = self._extract_products(crawled_pages)
        stats["products_found"] = len(extracted_products)

        # 2. Normalization & Validation
        valid_products = [self._normalize(p) for p in extracted_products if self._is_valid(p)]

        # 3. Database Merge
        for product in valid_products:
            existing = self._find_existing_product(product.manufacturer, product.product_name)
            if existing:
                self._update_product(existing, product)
                stats["existing_products_updated"] += 1
            else:
                self._insert_product(product)
                stats["new_products_inserted"] += 1

        return stats

    def _extract_products(self, pages: List[Dict[str, Any]]) -> List[ExtractedProduct]:
        """Mock extraction from text."""
        # For this prototype, we return an empty list or mock products.
        # It relies on agents to parse the HTML/text.
        return []

    def _normalize(self, product: ExtractedProduct) -> ExtractedProduct:
        """Normalize units, casing, and field names."""
        product.manufacturer = product.manufacturer.strip().title()
        product.product_name = product.product_name.strip().title()
        # Normalization logic for attributes goes here
        return product

    def _is_valid(self, product: ExtractedProduct) -> bool:
        """Ensure minimum required fields are present."""
        return bool(product.product_name and product.manufacturer)

    def _find_existing_product(
        self, manufacturer: str, product_name: str
    ) -> Optional[ExtractedProduct]:
        """Mock DB lookup."""
        return None

    def _update_product(self, existing: ExtractedProduct, new_data: ExtractedProduct) -> None:
        """Merge logic."""
        # In a real setup, existing.last_updated = datetime.datetime.now().isoformat()
        # Update attributes while preserving history/existing data
        pass

    def _insert_product(self, product: ExtractedProduct) -> None:
        """Mock DB insert."""
        pass

```
