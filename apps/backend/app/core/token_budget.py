import logging
from typing import Optional, Dict

logger = logging.getLogger(__name__)

class TokenBudgetException(Exception):
    pass

class TokenBudgetManager:
    def __init__(self, warning_threshold: float = 0.8, hard_limit_threshold: float = 1.0):
        self.warning_threshold = warning_threshold
        self.hard_limit_threshold = hard_limit_threshold
        self.budgets: Dict[str, int] = {}  # user_id or 'global' -> max tokens
        self.usage: Dict[str, int] = {}    # user_id or 'global' -> current tokens

    def set_budget(self, entity_id: str, max_tokens: int):
        self.budgets[entity_id] = max_tokens
        if entity_id not in self.usage:
            self.usage[entity_id] = 0

    def add_usage(self, entity_id: str, tokens: int):
        if entity_id not in self.usage:
            self.usage[entity_id] = 0
        self.usage[entity_id] += tokens

    def check_budget(self, entity_id: str, predicted_tokens: int = 0) -> str:
        """
        Returns 'ok', 'warning', or raises TokenBudgetException if hard limit exceeded.
        """
        if entity_id not in self.budgets:
            return "ok"

        current = self.usage.get(entity_id, 0)
        max_tokens = self.budgets[entity_id]
        projected = current + predicted_tokens

        ratio = projected / max_tokens if max_tokens > 0 else 1.0

        if ratio >= self.hard_limit_threshold:
            raise TokenBudgetException(f"Token budget hard limit exceeded for {entity_id}")
        
        if ratio >= self.warning_threshold:
            logger.warning(f"Token budget warning for {entity_id}: {ratio*100:.1f}% used")
            return "warning"
            
        return "ok"
