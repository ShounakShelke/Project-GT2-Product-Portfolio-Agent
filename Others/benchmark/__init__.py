"""
GT2 Benchmark Framework
=======================

A comprehensive benchmarking framework for the GT2 Product Portfolio Agent
that automatically generates Excel workbooks with detailed metrics and charts
after every testing run.

Usage:
    from benchmark import BenchmarkRunner, run_benchmark
    
    # Quick start
    result = run_benchmark(
        queries=["Compare Tata Ace EV vs Mahindra Jeeto", ...],
        test_functions={"GT2 Product Portfolio Agent": my_test_func}
    )
    
    # Or use the runner directly for more control
    runner = BenchmarkRunner()
    runner.register_test_function("GT2 Product Portfolio Agent", my_test_func)
    result = runner.run_benchmark(queries)
"""

from benchmark.benchmark_runner import BenchmarkRunner, run_benchmark, BenchmarkResult
from benchmark.metrics import MetricsCollector, get_collector, track_query
from benchmark.logger import BenchmarkLogger, QueryRecordBuilder
from benchmark.statistics import calculate_statistics, print_statistics_summary
from benchmark.excel_generator import generate_excel_report, create_summary_dataframe
from benchmark.chart_generator import generate_charts, ChartGenerator
from benchmark.config import config

__version__ = "1.0.0"
__author__ = "GT2 Team"

__all__ = [
    # Main runner
    "BenchmarkRunner",
    "run_benchmark",
    "BenchmarkResult",
    
    # Metrics collection
    "MetricsCollector",
    "get_collector",
    "track_query",
    
    # Logging
    "BenchmarkLogger",
    "QueryRecordBuilder",
    
    # Statistics
    "calculate_statistics",
    "print_statistics_summary",
    
    # Excel generation
    "generate_excel_report",
    "create_summary_dataframe",
    
    # Chart generation
    "generate_charts",
    "ChartGenerator",
    
    # Configuration
    "config",
]