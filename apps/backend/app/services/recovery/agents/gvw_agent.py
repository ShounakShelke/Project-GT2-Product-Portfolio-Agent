from typing import List
from app.services.recovery.agents.base import BaseRecoveryAgent, RecoveryResult


class GVWRecoveryAgent(BaseRecoveryAgent):
    """
    Recovers GVW (Gross Vehicle Weight).
    Keywords: GVW, GCW, GTW, Gross Vehicle Weight, Gross Combination Weight.
    Fallback logic: Kerb Weight + Payload.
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
