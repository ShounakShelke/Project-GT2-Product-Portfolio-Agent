from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class TokenUsage(BaseModel):
    input_tokens: int = Field(0, description="Number of input/prompt tokens")
    output_tokens: int = Field(0, description="Number of output/completion tokens")
    total_tokens: int = Field(0, description="Total tokens used")
    
class TokenEvent(BaseModel):
    event_id: str = Field(..., description="Unique ID for this token event")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Time of the event")
    user_id: Optional[str] = Field(None, description="User ID if applicable")
    session_id: Optional[str] = Field(None, description="Session ID for grouping")
    agent_name: str = Field(..., description="Name of the agent making the call")
    model_name: str = Field(..., description="Name of the model used (e.g. gemini-1.5-pro)")
    provider: str = Field(..., description="Provider name (e.g. google, groq)")
    usage: TokenUsage
    cost: float = Field(0.0, description="Estimated cost in USD")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional context")
