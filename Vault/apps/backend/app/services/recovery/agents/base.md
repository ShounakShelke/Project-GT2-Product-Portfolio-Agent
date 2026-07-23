# base.py

**Path:** `apps\backend\app\services\recovery\agents\base.py`

## Imports
- `abc`
- `dataclasses`
- `typing`

## Classes
- `RecoveryResult`
- `BaseRecoveryAgent`

## Functions
- `__init__`
- `_select_best_candidate`

## Source Code
```python
import abc
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class RecoveryResult:
    value: str
    source_url: str
    source_tier: int
    source_title: str
    recovery_method: str
    confidence: int
    evidence: str = ""


class BaseRecoveryAgent(abc.ABC):
    """
    Base class for specific field recovery agents.
    It defines the standard 5-tier multi-source strategy.
    Tier 1: OEM Sources
    Tier 2: Government Sources
    Tier 3: Commercial Portals
    Tier 4: Dealer/Distributor Catalogs
    Tier 5: LLM-Assisted Extraction
    """

    def __init__(self, oem_name: str, product_name: str):
        self.oem_name = oem_name
        self.product_name = product_name
        self.candidates: List[RecoveryResult] = []

    @abc.abstractmethod
    async def extract_from_tier_1(self) -> List[RecoveryResult]:
        """Extract from OEM official sources."""
        pass

    @abc.abstractmethod
    async def extract_from_tier_2(self) -> List[RecoveryResult]:
        """Extract from Government sources."""
        pass

    @abc.abstractmethod
    async def extract_from_tier_3(self) -> List[RecoveryResult]:
        """Extract from Commercial Portals."""
        pass

    @abc.abstractmethod
    async def extract_from_tier_4(self) -> List[RecoveryResult]:
        """Extract from Dealer catalogs."""
        pass

    @abc.abstractmethod
    async def extract_from_tier_5(self) -> List[RecoveryResult]:
        """LLM fallback extraction."""
        pass

    async def recover(self) -> Optional[RecoveryResult]:
        """
        Orchestrates the 5 tiers of recovery.
        """
        tiers = [
            self.extract_from_tier_1,
            self.extract_from_tier_2,
            self.extract_from_tier_3,
            self.extract_from_tier_4,
            self.extract_from_tier_5,
        ]

        for idx, tier_func in enumerate(tiers, start=1):
            try:
                results = await tier_func()
                if results:
                    # Append candidates
                    for res in results:
                        res.source_tier = idx
                        self.candidates.append(res)
            except Exception as e:
                # Log error and continue
                print(f"Error in tier {idx} for {self.__class__.__name__}: {e}")

        return self._select_best_candidate()

    def _select_best_candidate(self) -> Optional[RecoveryResult]:
        if not self.candidates:
            return None

        # Sort candidates by tier (lowest is best) and then confidence (highest is best)
        sorted_candidates = sorted(self.candidates, key=lambda c: (c.source_tier, -c.confidence))
        return sorted_candidates[0]

```
