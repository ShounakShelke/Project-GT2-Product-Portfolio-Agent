"""
Benchmark Runner module for the GT2 Benchmark Framework.
Main orchestrator that runs the complete benchmark pipeline.
"""

import os
import json
import time
import uuid
from typing import Dict, Any, List, Optional, Callable
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from contextlib import contextmanager

import pandas as pd

from benchmark.config import config
from benchmark.logger import BenchmarkLogger, QueryRecordBuilder
from benchmark.metrics import MetricsCollector, get_collector, track_query
from benchmark.statistics import calculate_statistics, print_statistics_summary
from benchmark.excel_generator import generate_excel_report, create_summary_dataframe
from benchmark.chart_generator import generate_charts


@dataclass
class BenchmarkResult:
    """Result of a benchmark run."""
    session_id: str
    start_time: datetime
    end_time: datetime
    total_queries: int
    stats: Dict[str, Any]
    excel_path: str
    chart_paths: List[str]
    log_file: str


class BenchmarkRunner:
    """
    Main benchmark runner that orchestrates the entire pipeline:
    1. Run test suite
    2. Collect metrics
    3. Store raw JSON logs
    4. Aggregate results
    5. Generate Excel workbook
    6. Generate charts
    7. Output presentation-ready results
    """
    
    def __init__(self, 
                 test_suite_name: str = None,
                 output_dir: str = None,
                 architectures: List[str] = None):
        self.test_suite_name = test_suite_name or config.test_suite_name
        self.output_dir = Path(output_dir or config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.architectures = architectures or config.architectures
        
        # Initialize components
        self.logger = BenchmarkLogger(str(self.output_dir / "raw_logs"))
        self.collector = MetricsCollector(self.logger)
        self.session_id = str(uuid.uuid4())[:8]
        self.start_time = None
        self.end_time = None
        
        # Test functions for each architecture
        self._test_functions: Dict[str, Callable] = {}
        
        # Results storage
        self.results: Optional[BenchmarkResult] = None
    
    def register_test_function(self, architecture: str, test_func: Callable):
        """
        Register a test function for an architecture.
        
        Args:
            architecture: Name of the architecture
            test_func: Function that takes (query: str) -> Dict with results
                      Expected return keys: response_time_ms, prompt_tokens, 
                      completion_tokens, total_tokens, llm_calls, model, cost,
                      plus optional graph/cache/quality/portfolio metrics
        """
        self._test_functions[architecture] = test_func
    
    def run_benchmark(self, 
                      queries: List[str],
                      query_metadata: Optional[List[Dict]] = None) -> BenchmarkResult:
        """
        Run the complete benchmark pipeline.
        
        Args:
            queries: List of test queries
            query_metadata: Optional list of metadata dicts for each query
                          (intent, query_type, expected_architecture, etc.)
        
        Returns:
            BenchmarkResult with all outputs
        """
        self.start_time = datetime.now()
        print(f"Starting benchmark: {self.test_suite_name}")
        print(f"Session ID: {self.session_id}")
        print(f"Queries: {len(queries)}")
        print(f"Architectures: {self.architectures}")
        print("-" * 60)
        
        # Start system metrics collection
        self.collector.start_system_collection(interval=0.5)
        
        # Run queries for each architecture
        query_metadata = query_metadata or [{}] * len(queries)
        
        for arch in self.architectures:
            if arch not in self._test_functions:
                print(f"Warning: No test function registered for {arch}, skipping")
                continue
            
            test_func = self._test_functions[arch]
            print(f"\nTesting architecture: {arch}")
            
            for i, query in enumerate(queries):
                meta = query_metadata[i] if i < len(query_metadata) else {}
                
                try:
                    with track_query(
                        query=query,
                        architecture=arch,
                        intent=meta.get("intent", ""),
                        query_type=meta.get("query_type", "")
                    ) as metrics:
                        # Execute the test function
                        result = test_func(query)
                        
                        # Update metrics from result
                        self._update_metrics_from_result(metrics, result, meta)
                        
                except Exception as e:
                    print(f"  Error on query '{query[:50]}...': {e}")
                    # Log the error
                    self.logger.log_query(QueryRecordBuilder.create_record(
                        query=query,
                        architecture=arch,
                        response_time_ms=0,
                        total_tokens=0,
                        prompt_tokens=0,
                        completion_tokens=0,
                        llm_calls=0,
                        cost=0,
                        error=str(e),
                        intent=meta.get("intent", ""),
                        query_type=meta.get("query_type", "")
                    ))
        
        # Stop system metrics collection
        system_metrics = self.collector.stop_system_collection()
        
        self.end_time = datetime.now()
        
        print("\n" + "-" * 60)
        print("Benchmark execution complete. Generating reports...")
        
        # Calculate statistics
        logs = self.collector.get_logs()
        stats = calculate_statistics(logs)
        
        # Add system metrics to stats
        stats["system"] = self.collector.get_system_metrics_summary()
        
        # Print summary
        print_statistics_summary(stats)
        
        # Generate Excel report
        excel_path = generate_excel_report(stats)
        print(f"Excel report: {excel_path}")
        
        # Generate charts
        chart_paths = generate_charts(stats)
        print(f"Charts generated: {len(chart_paths)}")
        for chart in chart_paths:
            print(f"  - {chart}")
        
        # Create result object
        self.results = BenchmarkResult(
            session_id=self.session_id,
            start_time=self.start_time,
            end_time=self.end_time,
            total_queries=len(logs),
            stats=stats,
            excel_path=excel_path,
            chart_paths=chart_paths,
            log_file=self.logger.current_log_file
        )
        
        # Save summary JSON
        summary_path = self._save_summary_json(stats)
        print(f"Summary JSON: {summary_path}")
        
        print("\n" + "=" * 60)
        print("BENCHMARK COMPLETE")
        print("=" * 60)
        
        return self.results
    
    def _update_metrics_from_result(self, metrics, result: Dict, meta: Dict):
        """Update metrics object from test function result."""
        # Required metrics
        metrics.prompt_tokens = result.get("prompt_tokens", 0)
        metrics.completion_tokens = result.get("completion_tokens", 0)
        metrics.total_tokens = result.get("total_tokens", 
                                         metrics.prompt_tokens + metrics.completion_tokens)
        metrics.llm_calls = result.get("llm_calls", 1)
        metrics.model = result.get("model", "gpt-4-turbo")
        metrics.cost = result.get("cost", 0)
        
        # Graph metrics
        metrics.graph_nodes = result.get("graph_nodes", 0)
        metrics.graph_relationships = result.get("graph_relationships", 0)
        metrics.cypher_queries = result.get("cypher_queries", 0)
        metrics.graph_traversals = result.get("graph_traversals", 0)
        metrics.avg_traversal_depth = result.get("avg_traversal_depth", 0)
        
        # Cache metrics
        metrics.cache_hit = result.get("cache_hit", False)
        metrics.knowledge_reused = result.get("knowledge_reused", False)
        
        # Retrieval metrics
        metrics.documents_retrieved = result.get("documents_retrieved", 0)
        
        # Quality metrics
        metrics.hallucination = result.get("hallucination", False)
        metrics.confidence = result.get("confidence", 0)
        metrics.retrieval_accuracy = result.get("retrieval_accuracy", 0)
        metrics.context_reuse_pct = result.get("context_reuse_pct", 0)
        
        # Portfolio metrics
        metrics.products_retrieved = result.get("products_retrieved", 0)
        metrics.competitors_found = result.get("competitors_found", 0)
        metrics.recommendations_generated = result.get("recommendations_generated", 0)
        metrics.product_attributes_used = result.get("product_attributes_used", 0)
        metrics.comparison_depth = result.get("comparison_depth", 0)
        metrics.graph_relationships_traversed = result.get("graph_relationships_traversed", 0)
        
        # Metadata
        for key, value in meta.items():
            metrics.add_metadata(key, value)
        for key, value in result.items():
            if key not in [
                "prompt_tokens", "completion_tokens", "total_tokens", "llm_calls",
                "model", "cost", "graph_nodes", "graph_relationships", "cypher_queries",
                "graph_traversals", "avg_traversal_depth", "cache_hit", "knowledge_reused",
                "documents_retrieved", "hallucination", "confidence", "retrieval_accuracy",
                "context_reuse_pct", "products_retrieved", "competitors_found",
                "recommendations_generated", "product_attributes_used", "comparison_depth",
                "graph_relationships_traversed"
            ]:
                metrics.add_metadata(key, value)
    
    def _save_summary_json(self, stats: Dict[str, Any]) -> str:
        """Save a summary JSON file."""
        summary = {
            "session_id": self.session_id,
            "test_suite": self.test_suite_name,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": (self.end_time - self.start_time).total_seconds() if self.start_time and self.end_time else 0,
            "total_queries": self.results.total_queries if self.results else 0,
            "architectures_tested": self.architectures,
            "excel_report": self.results.excel_path if self.results else None,
            "charts": self.results.chart_paths if self.results else [],
            "log_file": self.results.log_file if self.results else None,
            "overall_stats": stats.get("overall", {}),
            "by_architecture": {k: v.get("total_queries", 0) for k, v in stats.get("by_architecture", {}).items()}
        }
        
        summary_path = self.output_dir / f"benchmark_summary_{self.session_id}.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        return str(summary_path)
    
    def load_previous_logs(self, log_file: str) -> List[Dict]:
        """Load logs from a previous benchmark run."""
        return self.logger.get_logs_from_file(log_file)
    
    def run_from_logs(self, log_file: str) -> BenchmarkResult:
        """Generate reports from existing logs without re-running queries."""
        self.start_time = datetime.now()
        print(f"Generating reports from existing logs: {log_file}")
        
        logs = self.load_previous_logs(log_file)
        stats = calculate_statistics(logs)
        
        print_statistics_summary(stats)
        
        excel_path = generate_excel_report(stats)
        chart_paths = generate_charts(stats)
        
        self.end_time = datetime.now()
        
        self.results = BenchmarkResult(
            session_id=self.session_id,
            start_time=self.start_time,
            end_time=self.end_time,
            total_queries=len(logs),
            stats=stats,
            excel_path=excel_path,
            chart_paths=chart_paths,
            log_file=log_file
        )
        
        self._save_summary_json(stats)
        
        return self.results
    
    def compare_architectures(self, stats: Dict[str, Any] = None) -> pd.DataFrame:
        """Create a comparison DataFrame."""
        if stats is None:
            stats = self.results.stats if self.results else {}
        return create_summary_dataframe(stats)


def run_benchmark(queries: List[str],
                  test_functions: Dict[str, Callable],
                  query_metadata: Optional[List[Dict]] = None,
                  output_dir: str = None,
                  test_suite_name: str = None) -> BenchmarkResult:
    """
    Convenience function to run a complete benchmark.
    
    Args:
        queries: List of test queries
        test_functions: Dict mapping architecture name to test function
        query_metadata: Optional metadata for each query
        output_dir: Output directory
        test_suite_name: Name of test suite
        
    Returns:
        BenchmarkResult
    """
    runner = BenchmarkRunner(
        test_suite_name=test_suite_name,
        output_dir=output_dir,
        architectures=list(test_functions.keys())
    )
    
    for arch, func in test_functions.items():
        runner.register_test_function(arch, func)
    
    return runner.run_benchmark(queries, query_metadata)


# Example test functions for demonstration
def create_mock_test_function(architecture: str, 
                              base_latency: float = 1000,
                              base_tokens: int = 1500,
                              base_cost: float = 0.001) -> Callable:
    """Create a mock test function for demonstration."""
    import random
    
    def test_func(query: str) -> Dict[str, Any]:
        # Simulate variable latency
        latency = base_latency * random.uniform(0.5, 2.0)
        time.sleep(min(latency / 10000, 0.1))  # Small delay for demo
        
        # Simulate tokens
        prompt = int(base_tokens * 0.6 * random.uniform(0.8, 1.2))
        completion = int(base_tokens * 0.4 * random.uniform(0.8, 1.2))
        
        # Simulate graph metrics (GT2 specific)
        if architecture == "GT2 Product Portfolio Agent":
            graph_nodes = 27481
            graph_relationships = 46812
            cypher_queries = random.randint(3, 6)
            traversals = random.randint(5, 10)
            cache_hit = random.random() > 0.3
            knowledge_reused = random.random() > 0.4
            products = random.randint(1, 4)
            competitors = random.randint(1, 3)
            recommendations = random.randint(1, 3)
            attributes = random.randint(3, 8)
            depth = random.randint(2, 5)
            traversed = random.randint(5, 15)
        else:
            graph_nodes = random.randint(10000, 30000)
            graph_relationships = random.randint(20000, 50000)
            cypher_queries = random.randint(1, 4)
            traversals = random.randint(1, 5)
            cache_hit = random.random() > 0.5
            knowledge_reused = random.random() > 0.6
            products = random.randint(0, 2)
            competitors = random.randint(0, 2)
            recommendations = random.randint(0, 2)
            attributes = random.randint(1, 5)
            depth = random.randint(1, 3)
            traversed = random.randint(1, 8)
        
        # Quality metrics
        hallucination = random.random() < 0.02
        confidence = random.uniform(0.75, 0.98)
        retrieval_accuracy = random.uniform(0.8, 0.95)
        context_reuse = random.uniform(0.3, 0.8)
        
        return {
            "response_time_ms": latency,
            "prompt_tokens": prompt,
            "completion_tokens": completion,
            "total_tokens": prompt + completion,
            "llm_calls": 1,
            "model": "gpt-4-turbo",
            "cost": base_cost * random.uniform(0.8, 1.5),
            "graph_nodes": graph_nodes,
            "graph_relationships": graph_relationships,
            "cypher_queries": cypher_queries,
            "graph_traversals": traversals,
            "avg_traversal_depth": random.uniform(1.5, 3.5),
            "cache_hit": cache_hit,
            "knowledge_reused": knowledge_reused,
            "documents_retrieved": random.randint(1, 5),
            "hallucination": hallucination,
            "confidence": confidence,
            "retrieval_accuracy": retrieval_accuracy,
            "context_reuse_pct": context_reuse,
            "products_retrieved": products,
            "competitors_found": competitors,
            "recommendations_generated": recommendations,
            "product_attributes_used": attributes,
            "comparison_depth": depth,
            "graph_relationships_traversed": traversed
        }
    
    return test_func


if __name__ == "__main__":
    # Demo run
    print("GT2 Benchmark Framework - Demo Run")
    print("=" * 60)
    
    # Test queries
    queries = [
        "Compare Tata Ace EV vs Mahindra Jeeto",
        "What are the specifications of Tata Ultra T.7?",
        "Find electric trucks under 5 ton payload",
        "Compare Ashok Leyland Dost+ vs Tata Ace",
        "Best vehicle for last mile delivery",
        "Tata Motors electric vehicle portfolio",
        "Mahindra vs Tata commercial vehicles",
        "Procurement recommendation for 50 vehicle fleet",
        "Specifications for BharatBenz 1923R",
        "Compare Eicher Pro 2110XP vs Tata LPT 1921"
    ]
    
    # Query metadata
    query_metadata = [
        {"intent": "comparison", "query_type": "product_comparison"},
        {"intent": "lookup", "query_type": "product_specs"},
        {"intent": "procurement", "query_type": "product_search"},
        {"intent": "comparison", "query_type": "product_comparison"},
        {"intent": "recommendation", "query_type": "use_case"},
        {"intent": "portfolio", "query_type": "brand_portfolio"},
        {"intent": "comparison", "query_type": "brand_comparison"},
        {"intent": "procurement", "query_type": "fleet_recommendation"},
        {"intent": "lookup", "query_type": "product_specs"},
        {"intent": "comparison", "query_type": "product_comparison"}
    ]
    
    # Create test functions for each architecture
    test_functions = {
        "Deep Research": create_mock_test_function("Deep Research", 3000, 3000, 0.01),
        "Agentic RAG": create_mock_test_function("Agentic RAG", 2000, 2000, 0.005),
        "GraphRAG": create_mock_test_function("GraphRAG", 1500, 1800, 0.003),
        "GT2 Product Portfolio Agent": create_mock_test_function("GT2 Product Portfolio Agent", 1000, 1200, 0.001)
    }
    
    # Run benchmark
    runner = BenchmarkRunner(test_suite_name="GT2 Demo Benchmark")
    for arch, func in test_functions.items():
        runner.register_test_function(arch, func)
    
    result = runner.run_benchmark(queries, query_metadata)
    
    print(f"\nResults saved to:")
    print(f"  Excel: {result.excel_path}")
    print(f"  Charts: {result.chart_paths}")
    print(f"  Logs: {result.log_file}")