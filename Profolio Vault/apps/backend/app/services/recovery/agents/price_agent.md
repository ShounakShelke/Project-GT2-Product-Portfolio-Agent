# price_agent.py

**Path:** `apps\backend\app\services\recovery\agents\price_agent.py`

## Imports
- `typing`
- `app.services.recovery.agents.base`

## Classes
- `PriceRecoveryAgent`

## Functions

## Source Code
```python
from typing import List
from app.services.recovery.agents.base import BaseRecoveryAgent, RecoveryResult


class PriceRecoveryAgent(BaseRecoveryAgent):
    """
    Recovers Price.
    Keywords: Ex-showroom price, Starting price, MSRP, Dealer price, Price range.
    Must store value, currency, source, timestamp, confidence.
    """

    async def extract_from_tier_1(self) -> List[RecoveryResult]:
        return []

    async def extract_from_tier_2(self) -> List[RecoveryResult]:
        return []

    async def extract_from_tier_3(self) -> List[RecoveryResult]:
        return []

    async def extract_from_tier_4(self) -> List[RecoveryResult]:
        return []

    async def extract_from_tier_5(self) -> List[RecoveryResult]:
        return []

```
