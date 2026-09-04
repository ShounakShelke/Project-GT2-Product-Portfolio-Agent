"""
Metrics module for the GT2 Benchmark Framework.
Collects and aggregates metrics during test execution.
"""

import time
import psutil
import os
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from contextlib import contextmanager
import threading
from collections import defaultdict

from benchmark.config import config
from benchmark.logger import BenchmarkLogger, QueryRecordBuilder


@dataclass
class SystemMetrics:
    """System-level metrics during test execution."""
    cpu_percent: float = 0.0
    memory_percent: float = 0.0
    memory_used_mb: float = 0.0
    disk_io_read_mb: float = 0.0
    disk_io_write_mb: float = 0.0
    network_sent_mb: float = 0.0
    network_recv_mb: float = 0.0


@dataclass
class QueryMetrics:
    """Metrics for a single query execution."""
    query: str = ""
    architecture: str = ""
    intent: str = ""
    query_type: str = ""
    
    # Timing
    start_time: float = 0.0
    end_time: float = 0.0
    response_time_ms: float = 0.0
    
    # Token usage
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    llm_calls: int = 0
    model: str = "gpt-4-turbo"
    
    # Cost
    cost: float = 0.0
    
    # Graph metrics
    graph_nodes: int = 0
    graph_relationships: int = 0
    cypher_queries: int = 0
    graph_traversals: int = 0
    avg_traversal_depth: float = 0.0
    
    # Cache metrics
    cache_hit: bool = False
    knowledge_reused: bool = False
    
    # Retrieval metrics
    documents_retrieved: int = 0
    
    # Quality metrics
    hallucination: bool = False
    confidence: float = 0.0
    retrieval_accuracy: float = 0.0
    context_reuse_pct: float = 0.0
    
    # Portfolio metrics
    products_retrieved: int = 0
    competitors_found: int = 0
    recommendations_generated: int = 0
    product_attributes_used: int = 0
    comparison_depth: int = 0
    graph_relationships_traversed: int = 0
    
    # Error handling
    error: str = ""
    success: bool = True
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_metadata(self, key: str, value: Any):
        """Add metadata to this query."""
        self.metadata[key] = value
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for logging."""
        return {
            "query": self.query,
            "architecture": self.architecture,
            "intent": self.intent,
            "query_type": self.query_type,
            "response_time_ms": self.response_time_ms,
            "total_tokens": self.total_tokens,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "llm_calls": self.llm_calls,
            "model": self.model,
            "cost": self.cost,
            "graph_nodes": self.graph_nodes,
            "graph_relationships": self.graph_relationships,
            "cypher_queries": self.cypher_queries,
            "graph_traversals": self.graph_traversals,
            "avg_traversal_depth": self.avg_traversal_depth,
            "cache_hit": self.cache_hit,
            "knowledge_reused": self.knowledge_reused,
            "documents_retrieved": self.documents_retrieved,
            "hallucination": self.hallucination,
            "confidence": self.confidence,
            "retrieval_accuracy": self.retrieval_accuracy,
            "context_reuse_pct": self.context_reuse_pct,
            "products_retrieved": self.products_retrieved,
            "competitors_found": self.competitors_found,
            "recommendations_generated": self.recommendations_generated,
            "product_attributes_used": self.product_attributes_used,
            "comparison_depth": self.comparison_depth,
            "graph_relationships_traversed": self.graph_relationships_traversed,
            "error": self.error,
            "success": self.success,
            "metadata": self.metadata
        }


class MetricsCollector:
    """
    Collects metrics during test execution.
    Thread-safe and integrates with the logger.
    """
    
    def __init__(self, logger: Optional[BenchmarkLogger] = None):
        self.logger = logger or BenchmarkLogger()
        self._current_query: Optional[QueryMetrics] = None
        self._query_stack: List[QueryMetrics] = []
        self._lock = threading.Lock()
        self._system_metrics_history: List[SystemMetrics] = []
        self._collecting_system = False
        self._system_collection_thread: Optional[threading.Thread] = None
    
    @contextmanager
    def track_query(self, query: str, architecture: str, intent: str = "", query_type: str = ""):
        """
        Context manager to track a query execution.
        
        Usage:
            with collector.track_query("Compare Tata Ace EV vs Mahindra Jeeto", "GT2 Product Portfolio Agent") as metrics:
                # Execute query
                metrics.prompt_tokens = 1000
                metrics.completion_tokens = 500
                # ... set other metrics
        """
        metrics = QueryMetrics(
            query=query,
            architecture=architecture,
            intent=intent,
            query_type=query_type,
            start_time=time.perf_counter()
        )
        
        with self._lock:
            self._query_stack.append(metrics)
            self._current_query = metrics
        
        try:
            yield metrics
        except Exception as e:
            metrics.error = str(e)
            metrics.success = False
            raise
        finally:
            metrics.end_time = time.perf_counter()
            metrics.response_time_ms = (metrics.end_time - metrics.start_time) * 1000
            
            # Calculate total tokens if not set
            if metrics.total_tokens == 0:
                metrics.total_tokens = metrics.prompt_tokens + metrics.completion_tokens
            
            # Calculate cost if not set
            if metrics.cost == 0.0 and metrics.total_tokens > 0:
                from benchmark.config import model_config
                metrics.cost = model_config.get_model_cost(
                    metrics.model, 
                    metrics.prompt_tokens, 
                    metrics.completion_tokens
                )
            
            # Log the query
            self.logger.log_query(metrics.to_dict())
            
            with self._lock:
                if self._query_stack and self._query_stack[-1] is metrics:
                    self._query_stack.pop()
                self._current_query = self._query_stack[-1] if self._query_stack else None
    
    def get_current_metrics(self) -> Optional[QueryMetrics]:
        """Get the currently tracked query metrics."""
        with self._lock:
            return self._current_query
    
    def update_tokens(self, prompt_tokens: int, completion_tokens: int, model: str = "gpt-4-turbo"):
        """Update token counts for current query."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.prompt_tokens = prompt_tokens
            metrics.completion_tokens = completion_tokens
            metrics.total_tokens = prompt_tokens + completion_tokens
            metrics.model = model
            from benchmark.config import model_config
            metrics.cost = model_config.get_model_cost(model, prompt_tokens, completion_tokens)
    
    def update_graph_metrics(self, nodes: int = 0, relationships: int = 0, 
                             cypher_queries: int = 0, traversals: int = 0, 
                             avg_depth: float = 0.0):
        """Update graph metrics for current query."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.graph_nodes = nodes
            metrics.graph_relationships = relationships
            metrics.cypher_queries = cypher_queries
            metrics.graph_traversals = traversals
            metrics.avg_traversal_depth = avg_depth
    
    def update_cache_metrics(self, cache_hit: bool = False, knowledge_reused: bool = False):
        """Update cache metrics for current query."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.cache_hit = cache_hit
            metrics.knowledge_reused = knowledge_reused
    
    def update_retrieval_metrics(self, documents_retrieved: int = 0):
        """Update retrieval metrics for current query."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.documents_retrieved = documents_retrieved
    
    def update_quality_metrics(self, hallucination: bool = False, confidence: float = 0.0,
                               retrieval_accuracy: float = 0.0, context_reuse_pct: float = 0.0):
        """Update quality metrics for current query."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.hallucination = hallucination
            metrics.confidence = confidence
            metrics.retrieval_accuracy = retrieval_accuracy
            metrics.context_reuse_pct = context_reuse_pct
    
    def update_portfolio_metrics(self, products_retrieved: int = 0, competitors_found: int = 0,
                                 recommendations_generated: int = 0, product_attributes_used: int = 0,
                                 comparison_depth: int = 0, graph_relationships_traversed: int = 0):
        """Update portfolio-specific metrics for current query."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.products_retrieved = products_retrieved
            metrics.competitors_found = competitors_found
            metrics.recommendations_generated = recommendations_generated
            metrics.product_attributes_used = product_attributes_used
            metrics.comparison_depth = comparison_depth
            metrics.graph_relationships_traversed = graph_relationships_traversed
    
    def set_error(self, error: str):
        """Set error for current query."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.error = error
            metrics.success = False
    
    def add_metadata(self, key: str, value: Any):
        """Add metadata to current query."""
        metrics = self.get_current_metrics()
        if metrics:
            metrics.metadata[key] = value
    
    # System metrics collection
    def start_system_collection(self, interval: float = 1.0):
        """Start collecting system metrics in background."""
        if self._collecting_system:
            return
        
        self._collecting_system = True
        self._system_metrics_history.clear()
        
        def collect():
            process = psutil.Process(os.getpid())
            last_disk = psutil.disk_io_counters()
            last_net = psutil.net_io_counters()
            
            while self._collecting_system:
                try:
                    cpu = process.cpu_percent(interval=0.1)
                    mem = process.memory_info()
                    mem_percent = process.memory_percent()
                    
                    disk = psutil.disk_io_counters()
                    net = psutil.net_io_counters()
                    
                    disk_read_mb = (disk.read_bytes - last_disk.read_bytes) / (1024 * 1024) if last_disk else 0
                    disk_write_mb = (disk.write_bytes - last_disk.write_bytes) / (1024 * 1024) if last_disk else 0
                    net_sent_mb = (net.bytes_sent - last_net.bytes_sent) / (1024 * 1024) if last_net else 0
                    net_recv_mb = (net.bytes_recv - last_net.bytes_recv) / (1024 * 1024) if last_net else 0
                    
                    last_disk = disk
                    last_net = net
                    
                    sys_metrics = SystemMetrics(
                        cpu_percent=cpu,
                        memory_percent=mem_percent,
                        memory_used_mb=mem.rss / (1024 * 1024),
                        disk_io_read_mb=disk_read_mb,
                        disk_io_write_mb=disk_write_mb,
                        network_sent_mb=net_sent_mb,
                        network_recv_mb=net_recv_mb
                    )
                    
                    with self._lock:
                        self._system_metrics_history.append(sys_metrics)
                    
                    time.sleep(interval)
                except Exception:
                    break
        
        self._system_collection_thread = threading.Thread(target=collect, daemon=True)
        self._system_collection_thread.start()
    
    def stop_system_collection(self) -> List[SystemMetrics]:
        """Stop collecting system metrics and return history."""
        self._collecting_system = False
        if self._system_collection_thread:
            self._system_collection_thread.join(timeout=2.0)
        
        with self._lock:
            return self._system_metrics_history.copy()
    
    def get_system_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of system metrics."""
        metrics = self._system_metrics_history
        if not metrics:
            return {}
        
        return {
            "avg_cpu_percent": statistics.mean([m.cpu_percent for m in metrics]),
            "max_cpu_percent": max([m.cpu_percent for m in metrics]),
            "avg_memory_percent": statistics.mean([m.memory_percent for m in metrics]),
            "max_memory_percent": max([m.memory_percent for m in metrics]),
            "avg_memory_mb": statistics.mean([m.memory_used_mb for m in metrics]),
            "max_memory_mb": max([m.memory_used_mb for m in metrics]),
            "total_disk_read_mb": sum([m.disk_io_read_mb for m in metrics]),
            "total_disk_write_mb": sum([m.disk_io_write_mb for m in metrics]),
            "total_network_sent_mb": sum([m.network_sent_mb for m in metrics]),
            "total_network_recv_mb": sum([m.network_recv_mb for m in metrics]),
            "sample_count": len(metrics)
        }
    
    def get_query_count(self) -> int:
        """Get total number of queries logged."""
        return len(self.logger.get_logs())
    
    def get_logs(self) -> List[Dict]:
        """Get all logged queries."""
        return self.logger.get_logs()


# Global collector instance
_collector: Optional[MetricsCollector] = None


def get_collector() -> MetricsCollector:
    """Get or create the global metrics collector."""
    global _collector
    if _collector is None:
        _collector = MetricsCollector()
    return _collector


def set_collector(collector: MetricsCollector):
    """Set the global metrics collector."""
    global _collector
    _collector = collector


# Convenience functions
@contextmanager
def track_query(query: str, architecture: str, intent: str = "", query_type: str = ""):
    """Convenience function to track a query using global collector."""
    collector = get_collector()
    with collector.track_query(query, architecture, intent, query_type) as metrics:
        yield metrics


def log_query_direct(query: str, architecture: str, response_time_ms: float,
                     total_tokens: int, prompt_tokens: int, completion_tokens: int,
                     llm_calls: int, cost: float, **kwargs):
    """Direct logging without context manager."""
    collector = get_collector()
    record = QueryRecordBuilder.create_record(
        query=query,
        architecture=architecture,
        response_time_ms=response_time_ms,
        total_tokens=total_tokens,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        llm_calls=llm_calls,
        cost=cost,
        **kwargs
    )
    collector.logger.log_query(record)


# Import statistics for system metrics
import statistics