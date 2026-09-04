"""
Configuration module for the GT2 Benchmark Framework.
Contains all configuration settings, thresholds, and constants.
"""

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from pathlib import Path


@dataclass
class BenchmarkConfig:
    """Main configuration for the benchmark framework."""
    
    # Output settings
    output_dir: str = "benchmark/output"
    excel_filename: str = "GT2_Benchmark.xlsx"
    charts_dir: str = "benchmark/output/charts"
    raw_logs_dir: str = "benchmark/output/raw_logs"
    
    # Test settings
    test_suite_name: str = "GT2 Product Portfolio Agent"
    architectures: List[str] = field(default_factory=lambda: [
        "Deep Research",
        "Agentic RAG", 
        "GraphRAG",
        "GT2 Product Portfolio Agent"
    ])
    
    # Metric thresholds
    latency_thresholds: Dict[str, float] = field(default_factory=lambda: {
        "p95_ms": 5000,
        "mean_ms": 3000,
        "max_ms": 10000
    })
    
    token_thresholds: Dict[str, int] = field(default_factory=lambda: {
        "max_prompt_tokens": 4000,
        "max_completion_tokens": 2000,
        "max_total_tokens": 6000
    })
    
    cost_thresholds: Dict[str, float] = field(default_factory=lambda: {
        "max_cost_per_query": 0.10,
        "max_cost_per_100_queries": 10.0,
        "max_cost_per_1000_queries": 50.0
    })
    
    quality_thresholds: Dict[str, float] = field(default_factory=lambda: {
        "min_confidence": 0.80,
        "max_hallucination_rate": 0.05,
        "min_cache_hit_rate": 0.30,
        "min_knowledge_reuse_rate": 0.50
    })
    
    # Graph thresholds
    graph_thresholds: Dict[str, int] = field(default_factory=lambda: {
        "min_nodes": 1000,
        "min_relationships": 2000,
        "max_traversal_depth": 10,
        "min_traversals_per_query": 1
    })
    
    # Portfolio-specific thresholds
    portfolio_thresholds: Dict[str, int] = field(default_factory=lambda: {
        "min_products_retrieved": 1,
        "min_competitors_found": 1,
        "min_recommendations": 1,
        "min_attributes_used": 3,
        "min_comparison_depth": 2
    })
    
    # Chart settings
    chart_style: str = "seaborn-v0_8"
    chart_dpi: int = 300
    chart_format: str = "png"
    chart_width: int = 12
    chart_height: int = 8
    
    # Excel settings
    excel_engine: str = "openpyxl"
    sheet_names: List[str] = field(default_factory=lambda: [
        "Summary",
        "Architecture Metrics",
        "Query Performance",
        "Knowledge Graph Stats",
        "Retrieval Metrics",
        "LLM Metrics",
        "Cost Analysis",
        "Cache Statistics",
        "Repeated Queries",
        "Graph Growth",
        "Failure Cases",
        "Raw Results",
        "Charts"
    ])
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Data retention
    max_raw_logs: int = 10000
    max_excel_rows: int = 100000
    
    def __post_init__(self):
        """Create directories if they don't exist."""
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        Path(self.charts_dir).mkdir(parents=True, exist_ok=True)
        Path(self.raw_logs_dir).mkdir(parents=True, exist_ok=True)


@dataclass
class ModelConfig:
    """Configuration for different LLM models and their costs."""
    
    models: Dict[str, Dict] = field(default_factory=lambda: {
        "gpt-4": {
            "provider": "openai",
            "input_cost_per_1k": 0.03,
            "output_cost_per_1k": 0.06,
            "max_tokens": 8192
        },
        "gpt-4-turbo": {
            "provider": "openai",
            "input_cost_per_1k": 0.01,
            "output_cost_per_1k": 0.03,
            "max_tokens": 128000
        },
        "gpt-3.5-turbo": {
            "provider": "openai",
            "input_cost_per_1k": 0.0005,
            "output_cost_per_1k": 0.0015,
            "max_tokens": 16385
        },
        "claude-3-opus": {
            "provider": "anthropic",
            "input_cost_per_1k": 0.015,
            "output_cost_per_1k": 0.075,
            "max_tokens": 200000
        },
        "claude-3-sonnet": {
            "provider": "anthropic",
            "input_cost_per_1k": 0.003,
            "output_cost_per_1k": 0.015,
            "max_tokens": 200000
        },
        "gemini-pro": {
            "provider": "google",
            "input_cost_per_1k": 0.00025,
            "output_cost_per_1k": 0.0005,
            "max_tokens": 32768
        }
    })
    
    def get_model_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        """Calculate cost for a model call."""
        if model not in self.models:
            model = "gpt-4-turbo"  # default
        
        model_info = self.models[model]
        input_cost = (prompt_tokens / 1000) * model_info["input_cost_per_1k"]
        output_cost = (completion_tokens / 1000) * model_info["output_cost_per_1k"]
        return input_cost + output_cost


# Global config instances
config = BenchmarkConfig()
model_config = ModelConfig()


# Environment-based overrides
def load_from_env():
    """Load configuration from environment variables."""
    if os.getenv("BENCHMARK_OUTPUT_DIR"):
        config.output_dir = os.getenv("BENCHMARK_OUTPUT_DIR")
    
    if os.getenv("BENCHMARK_EXCEL_FILENAME"):
        config.excel_filename = os.getenv("BENCHMARK_EXCEL_FILENAME")
    
    if os.getenv("BENCHMARK_LOG_LEVEL"):
        config.log_level = os.getenv("BENCHMARK_LOG_LEVEL")


# Load on import
load_from_env()