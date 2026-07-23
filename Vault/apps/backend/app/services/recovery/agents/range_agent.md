# range_agent.py

**Path:** `apps\backend\app\services\recovery\agents\range_agent.py`

## Imports
- `typing`
- `app.services.recovery.agents.base`

## Classes
- `RangeRecoveryAgent`

## Functions

## Source Code
```python
from typing import List
from app.services.recovery.agents.base import BaseRecoveryAgent, RecoveryResult


class RangeRecoveryAgent(BaseRecoveryAgent):
    """
    Recovers Range for EVs or mileage.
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
