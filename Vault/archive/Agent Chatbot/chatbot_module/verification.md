# verification.py

**Path:** `archive\Agent Chatbot\chatbot_module\verification.py`

## Imports
- `Levenshtein`

## Classes
- `VerificationAgent`

## Functions
- `__init__`
- `calculate_confidence`
- `deduplicate_vehicles`

## Source Code
```python

import Levenshtein

class VerificationAgent:
    """
    Handles confidence scoring, deduplication, and source ranking.
    """
    def __init__(self):
        pass

    def calculate_confidence(self, product: dict, source_rank: int = 1) -> float:
        """
        Calculates a 0-100 confidence score based on data completeness and source authority.
        """
        score = 0.0
        
        # Base points for essential fields
        if product.get("name"): score += 20
        if product.get("payload"): score += 15
        if product.get("GVW"): score += 15
        if product.get("price"): score += 10
        if product.get("application"): score += 10

        # Source rank weighting (e.g. 1 = OEM Site (30pts), 2 = Major Portal (20pts), 3 = Forum (10pts))
        if source_rank == 1:
            score += 30
        elif source_rank == 2:
            score += 20
        else:
            score += 10

        return min(score, 100.0)

    def deduplicate_vehicles(self, vehicles: list[dict]) -> list[dict]:
        """
        Merges or drops duplicate vehicles using Levenshtein distance on product names.
        """
        unique_vehicles = []
        for v in vehicles:
            name = v.get("name", "").strip().lower()
            if not name:
                continue
                
            is_duplicate = False
            for u in unique_vehicles:
                u_name = u.get("name", "").lower()
                distance = Levenshtein.distance(name, u_name)
                # If names are very similar, merge (keep highest confidence)
                if distance <= 2:
                    is_duplicate = True
                    if self.calculate_confidence(v) > self.calculate_confidence(u):
                        # Simple overwrite for now, ideally merge fields
                        u.update(v)
                    break
            
            if not is_duplicate:
                unique_vehicles.append(v)
                
        return unique_vehicles

```
