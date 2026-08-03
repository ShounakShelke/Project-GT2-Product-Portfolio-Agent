import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from app.core.database import Base

class LLMUsageRecord(Base):
    __tablename__ = "llm_usage"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    session_id = Column(String, index=True, default="default")
    model_name = Column(String, index=True)
    provider = Column(String, index=True)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    estimated_cost = Column(Float, default=0.0)
    response_latency_ms = Column(Float, default=0.0)
    cache_hit = Column(Boolean, default=False)
    
class WebSearchUsageRecord(Base):
    __tablename__ = "websearch_usage"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    session_id = Column(String, index=True, default="default")
    search_provider = Column(String, index=True)
    number_of_searches = Column(Integer, default=0)
    pages_scraped = Column(Integer, default=0)
    websites_visited = Column(Integer, default=0)
    api_requests_used = Column(Integer, default=0)
    estimated_cost = Column(Float, default=0.0)
    
class ApiUsageLimit(Base):
    __tablename__ = "api_usage_limits"
    
    id = Column(Integer, primary_key=True, index=True)
    # LLM Limits
    max_tokens_per_request = Column(Integer, default=4000)
    max_daily_tokens = Column(Integer, default=100000)
    max_session_tokens = Column(Integer, default=50000)
    max_monthly_budget = Column(Float, default=50.0)
    # Web Search Limits
    max_searches = Column(Integer, default=100)
    max_pages = Column(Integer, default=500)
    max_api_calls = Column(Integer, default=1000)
    daily_search_budget = Column(Float, default=10.0)
