import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from uuid import uuid4

from app.core.token_schema import TokenEvent, TokenUsage
from app.core.token_budget import TokenBudgetManager

logger = logging.getLogger(__name__)

class TokenTracker:
    def __init__(self, budget_manager: Optional[TokenBudgetManager] = None):
        self.events: List[TokenEvent] = []
        self.budget_manager = budget_manager or TokenBudgetManager()

    def track_event(self, agent_name: str, model_name: str, provider: str, 
                    input_tokens: int, output_tokens: int, cost: float = 0.0,
                    user_id: Optional[str] = None, session_id: Optional[str] = None,
                    metadata: Optional[Dict[str, Any]] = None) -> TokenEvent:
        
        total = input_tokens + output_tokens
        usage = TokenUsage(input_tokens=input_tokens, output_tokens=output_tokens, total_tokens=total)
        
        event = TokenEvent(
            event_id=str(uuid4()),
            user_id=user_id,
            session_id=session_id,
            agent_name=agent_name,
            model_name=model_name,
            provider=provider,
            usage=usage,
            cost=cost,
            metadata=metadata or {}
        )
        self.events.append(event)
        
        if user_id:
            self.budget_manager.add_usage(user_id, total)
            self.budget_manager.check_budget(user_id)
            
        logger.info(f"Token event tracked: {event.json()}")
        return event

    def get_session_totals(self, session_id: str) -> int:
        return sum(e.usage.total_tokens for e in self.events if e.session_id == session_id)

    def export_events(self, file_path: str):
        with open(file_path, "w") as f:
            for event in self.events:
                f.write(event.json() + "\n")
