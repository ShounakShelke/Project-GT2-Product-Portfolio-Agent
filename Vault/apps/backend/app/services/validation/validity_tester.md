# validity_tester.py

**Path:** `apps\backend\app\services\validation\validity_tester.py`

## Imports
- `typing`

## Classes
- `ValidityTester`

## Functions
- `__init__`
- `test_validity`

## Source Code
```python
from typing import Dict, Any


class ValidityTester:
    def __init__(self, threshold_score: int = 70):
        self.threshold_score = threshold_score

    def test_validity(self, product_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Runs automated validation checks on recovered product data.
        Returns a dictionary with 'is_valid', 'score', and 'flags'.
        """
        score = 100
        flags = []

        # 1. Verify units
        # (Mock logic for unit validation)
        if "payload" in product_data and isinstance(product_data["payload"], dict):
            unit = product_data["payload"].get("unit", "")
            if unit not in ["kg", "tons", "lbs"]:
                flags.append("Invalid payload unit")
                score -= 10

        # 2. Confirm payload <= GVW
        if "payload" in product_data and "gvw" in product_data:
            try:
                payload_val = float(product_data["payload"].get("value", 0))
                gvw_val = float(product_data["gvw"].get("value", 0))
                if payload_val > gvw_val:
                    flags.append("Payload exceeds GVW")
                    score -= 30
            except ValueError:
                pass

        # 3. Check source-product mapping
        # 4. Verify category consistency
        # 5. Detect impossible values (e.g., negative weights)
        # 6. Flag conflicting data
        # (Add comprehensive logic as needed)

        is_valid = score >= self.threshold_score

        return {"is_valid": is_valid, "score": score, "flags": flags}

```
