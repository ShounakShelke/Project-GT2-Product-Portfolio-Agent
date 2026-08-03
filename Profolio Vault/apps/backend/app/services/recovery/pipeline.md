# pipeline.py

**Path:** `apps\backend\app\services\recovery\pipeline.py`

## Imports
- `asyncio`
- `typing`
- `app.services.recovery.agents.payload_agent`
- `app.services.recovery.agents.gvw_agent`
- `app.services.recovery.agents.passenger_agent`
- `app.services.recovery.agents.price_agent`
- `app.services.recovery.agents.application_agent`
- `app.services.recovery.agents.range_agent`
- `app.services.recovery.agents.upcoming_agent`

## Classes
- `MultiTierRecoveryPipeline`

## Functions
- `__init__`

## Source Code
```python
import asyncio
from typing import Dict, Any

from app.services.recovery.agents.payload_agent import PayloadRecoveryAgent
from app.services.recovery.agents.gvw_agent import GVWRecoveryAgent
from app.services.recovery.agents.passenger_agent import PassengerRecoveryAgent
from app.services.recovery.agents.price_agent import PriceRecoveryAgent
from app.services.recovery.agents.application_agent import ApplicationRecoveryAgent
from app.services.recovery.agents.range_agent import RangeRecoveryAgent
from app.services.recovery.agents.upcoming_agent import UpcomingModelRecoveryAgent


class MultiTierRecoveryPipeline:
    def __init__(self, oem_name: str, product_name: str):
        self.oem_name = oem_name
        self.product_name = product_name

        # Instantiate agents
        self.agents = {
            "payload": PayloadRecoveryAgent(oem_name, product_name),
            "gvw": GVWRecoveryAgent(oem_name, product_name),
            "passenger_capacity": PassengerRecoveryAgent(oem_name, product_name),
            "price": PriceRecoveryAgent(oem_name, product_name),
            "application": ApplicationRecoveryAgent(oem_name, product_name),
            "range": RangeRecoveryAgent(oem_name, product_name),
            "upcoming": UpcomingModelRecoveryAgent(oem_name, product_name),
        }

    async def recover_missing_fields(self, missing_fields: list[str]) -> Dict[str, Any]:
        """
        Runs recovery agents in parallel for the specified missing fields.
        """
        tasks = {}
        for field in missing_fields:
            if field in self.agents:
                tasks[field] = self.agents[field].recover()
            else:
                # Field not supported by specialized agents
                tasks[field] = self._generic_recover(field)

        recovered_data = {}
        # Wait for all tasks
        results = await asyncio.gather(*tasks.values(), return_exceptions=True)

        for field, result in zip(tasks.keys(), results):
            if isinstance(result, Exception):
                print(f"Error recovering {field}: {result}")
                recovered_data[field] = None
            else:
                recovered_data[field] = result

        return recovered_data

    async def _generic_recover(self, field: str):
        # Fallback generic recovery or LLM inference
        return None

```
