from typing import List
from app.services.recovery.agents.base import BaseRecoveryAgent, RecoveryResult


class ApplicationRecoveryAgent(BaseRecoveryAgent):
    """
    Recovers application and use cases.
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
