# passenger_agent.py

**Path:** `apps\backend\app\services\recovery\agents\passenger_agent.py`

## Imports
- `typing`
- `app.services.recovery.agents.base`

## Classes
- `PassengerRecoveryAgent`

## Functions

## Source Code
```python
from typing import List
from app.services.recovery.agents.base import BaseRecoveryAgent, RecoveryResult


class PassengerRecoveryAgent(BaseRecoveryAgent):
    """
    Recovers Passenger Capacity.
    Keywords: seating capacity, driver + co-driver, cabin layout, crew cab, sleeper cab.
    Fallback guidance: Single/Day Cab -> 2, Crew Cab -> documented, Bus -> official seating.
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
