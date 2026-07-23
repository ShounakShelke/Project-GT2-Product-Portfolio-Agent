from enum import Enum

class PortfolioMode(Enum):
    V1 = "Portfolio_V1"
    V1_MAX = "Portfolio_V1_MAX"
    V2 = "Portfolio_V2"
    V2_MAX = "Portfolio_V2_MAX"

class ModeConfig:
    def __init__(self, token_limit: int, use_tables: bool, use_charts: bool, reasoning_depth: str):
        self.token_limit = token_limit
        self.use_tables = use_tables
        self.use_charts = use_charts
        self.reasoning_depth = reasoning_depth

MODES = {
    PortfolioMode.V1: ModeConfig(
        token_limit=1000, 
        use_tables=False, 
        use_charts=False, 
        reasoning_depth="low"
    ),
    PortfolioMode.V1_MAX: ModeConfig(
        token_limit=3000, 
        use_tables=True, 
        use_charts=False, 
        reasoning_depth="medium"
    ),
    PortfolioMode.V2: ModeConfig(
        token_limit=2000, 
        use_tables=True, 
        use_charts=False, 
        reasoning_depth="high"
    ),
    PortfolioMode.V2_MAX: ModeConfig(
        token_limit=8000, 
        use_tables=True, 
        use_charts=True, 
        reasoning_depth="maximum"
    )
}
