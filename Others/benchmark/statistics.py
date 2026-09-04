"""
Statistics module for the GT2 Benchmark Framework.
Calculates all required metrics from raw query logs.
"""

import statistics
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
import numpy as np


@dataclass
class LatencyStats:
    """Latency statistics."""
    mean: float = 0.0
    median: float = 0.0
    p95: float = 0.0
    p99: float = 0.0
    max: float = 0.0
    min: float = 0.0
    std: float = 0.0
    count: int = 0


@dataclass
class TokenStats:
    """Token usage statistics."""
    total_prompt_tokens: int = 0
    total_completion_tokens: int = 0
    total_tokens: int = 0
    avg_prompt_tokens: float = 0.0
    avg_completion_tokens: float = 0.0
    avg_total_tokens: float = 0.0
    max_prompt_tokens: int = 0
    max_completion_tokens: int = 0
    max_total_tokens: int = 0
    min_prompt_tokens: int = 0
    min_completion_tokens: int = 0
    min_total_tokens: int = 0


@dataclass
class GraphStats:
    """Knowledge Graph statistics."""
    total_nodes: int = 0
    total_relationships: int = 0
    avg_nodes_per_query: float = 0.0
    avg_relationships_per_query: float = 0.0
    total_cypher_queries: int = 0
    total_traversals: int = 0
    avg_traversals_per_query: float = 0.0
    avg_traversal_depth: float = 0.0
    max_traversal_depth: float = 0.0
    cache_hits: int = 0
    cache_hit_rate: float = 0.0
    knowledge_reused_count: int = 0
    knowledge_reuse_rate: float = 0.0


@dataclass
class AIQualityStats:
    """AI quality statistics."""
    total_queries: int = 0
    hallucination_count: int = 0
    hallucination_rate: float = 0.0
    avg_confidence: float = 0.0
    min_confidence: float = 0.0
    max_confidence: float = 0.0
    avg_retrieval_accuracy: float = 0.0
    avg_context_reuse_pct: float = 0.0
    high_confidence_count: int = 0
    high_confidence_rate: float = 0.0


@dataclass
class CostStats:
    """Cost statistics."""
    total_cost: float = 0.0
    avg_cost_per_query: float = 0.0
    cost_per_100_queries: float = 0.0
    cost_per_1000_queries: float = 0.0
    max_cost: float = 0.0
    min_cost: float = 0.0
    cost_by_model: Dict[str, float] = field(default_factory=dict)
    cost_by_architecture: Dict[str, float] = field(default_factory=dict)


@dataclass
class PortfolioStats:
    """Portfolio-specific statistics."""
    total_products_retrieved: int = 0
    avg_products_retrieved: float = 0.0
    total_competitors_found: int = 0
    avg_competitors_found: float = 0.0
    total_recommendations: int = 0
    avg_recommendations: float = 0.0
    total_attributes_used: int = 0
    avg_attributes_used: float = 0.0
    total_comparison_depth: int = 0
    avg_comparison_depth: float = 0.0
    total_graph_relationships_traversed: int = 0
    avg_graph_relationships_traversed: float = 0.0


@dataclass
class RetrievalStats:
    """Retrieval statistics."""
    total_documents_retrieved: int = 0
    avg_documents_retrieved: float = 0.0
    max_documents_retrieved: int = 0
    min_documents_retrieved: int = 0


@dataclass
class ArchitectureComparison:
    """Comparison statistics across architectures."""
    architecture: str
    query_count: int
    latency: LatencyStats
    tokens: TokenStats
    graph: GraphStats
    quality: AIQualityStats
    cost: CostStats
    portfolio: PortfolioStats
    retrieval: RetrievalStats


class StatisticsCalculator:
    """
    Calculates comprehensive statistics from query logs.
    """
    
    def __init__(self, logs: List[Dict[str, Any]]):
        self.logs = logs
        self._by_architecture: Dict[str, List[Dict]] = defaultdict(list)
        self._group_by_architecture()
    
    def _group_by_architecture(self):
        """Group logs by architecture."""
        for log in self.logs:
            arch = log.get("architecture", "Unknown")
            self._by_architecture[arch].append(log)
    
    def calculate_all(self) -> Dict[str, Any]:
        """Calculate all statistics."""
        return {
            "overall": self._calculate_overall(),
            "by_architecture": self._calculate_by_architecture(),
            "comparison": self._calculate_comparison(),
            "trends": self._calculate_trends()
        }
    
    def _calculate_overall(self) -> Dict[str, Any]:
        """Calculate overall statistics across all logs."""
        if not self.logs:
            return {}
        
        return {
            "latency": self._calc_latency([l["response_time_ms"] for l in self.logs if l.get("response_time_ms") is not None]),
            "tokens": self._calc_tokens(),
            "graph": self._calc_graph(),
            "quality": self._calc_quality(),
            "cost": self._calc_cost(),
            "portfolio": self._calc_portfolio(),
            "retrieval": self._calc_retrieval(),
            "total_queries": len(self.logs)
        }
    
    def _calculate_by_architecture(self) -> Dict[str, Any]:
        """Calculate statistics per architecture."""
        result = {}
        for arch, logs in self._by_architecture.items():
            result[arch] = self._calculate_for_logs(logs)
        return result
    
    def _calculate_for_logs(self, logs: List[Dict]) -> Dict[str, Any]:
        """Calculate statistics for a specific list of logs."""
        if not logs:
            return {}
        
        return {
            "latency": self._calc_latency([l["response_time_ms"] for l in logs if l.get("response_time_ms") is not None]),
            "tokens": self._calc_tokens(logs),
            "graph": self._calc_graph(logs),
            "quality": self._calc_quality(logs),
            "cost": self._calc_cost(logs),
            "portfolio": self._calc_portfolio(logs),
            "retrieval": self._calc_retrieval(logs),
            "total_queries": len(logs)
        }
    
    def _calculate_comparison(self) -> Dict[str, Any]:
        """Calculate architecture comparison."""
        comparison = {}
        for arch, logs in self._by_architecture.items():
            if logs:
                stats = self._calculate_for_logs(logs)
                comparison[arch] = ArchitectureComparison(
                    architecture=arch,
                    query_count=len(logs),
                    latency=LatencyStats(**stats["latency"]),
                    tokens=TokenStats(**stats["tokens"]),
                    graph=GraphStats(**stats["graph"]),
                    quality=AIQualityStats(**stats["quality"]),
                    cost=CostStats(**stats["cost"]),
                    portfolio=PortfolioStats(**stats["portfolio"]),
                    retrieval=RetrievalStats(**stats["retrieval"])
                )
        return comparison
    
    def _calculate_trends(self) -> Dict[str, Any]:
        """Calculate trends over time."""
        if len(self.logs) < 2:
            return {}
        
        # Sort by timestamp
        sorted_logs = sorted(self.logs, key=lambda x: x.get("timestamp", ""))
        
        # Calculate rolling averages (window of 10)
        window = min(10, len(sorted_logs))
        response_times = [l.get("response_time_ms", 0) for l in sorted_logs if l.get("response_time_ms") is not None]
        costs = [l.get("cost", 0) for l in sorted_logs if l.get("cost") is not None]
        tokens = [l.get("total_tokens", 0) for l in sorted_logs if l.get("total_tokens") is not None]
        
        trends = {
            "response_time_trend": self._rolling_average(response_times, window),
            "cost_trend": self._rolling_average(costs, window),
            "token_trend": self._rolling_average(tokens, window),
            "query_volume_over_time": self._query_volume_by_hour(sorted_logs)
        }
        
        return trends
    
    def _rolling_average(self, values: List[float], window: int) -> List[float]:
        """Calculate rolling average."""
        if len(values) < window:
            return values
        return [statistics.mean(values[i:i+window]) for i in range(len(values) - window + 1)]
    
    def _query_volume_by_hour(self, logs: List[Dict]) -> Dict[str, int]:
        """Count queries per hour."""
        volume = defaultdict(int)
        for log in logs:
            ts = log.get("timestamp", "")
            if ts:
                try:
                    hour = ts[:13]  # YYYY-MM-DDTHH
                    volume[hour] += 1
                except:
                    pass
        return dict(volume)
    
    # Latency calculations
    def _calc_latency(self, response_times: List[float]) -> Dict[str, float]:
        """Calculate latency statistics."""
        if not response_times:
            return {k: 0.0 for k in ["mean", "median", "p95", "p99", "max", "min", "std", "count"]}
        
        sorted_times = sorted(response_times)
        n = len(sorted_times)
        
        return {
            "mean": statistics.mean(sorted_times),
            "median": statistics.median(sorted_times),
            "p95": sorted_times[int(n * 0.95)] if n > 0 else 0,
            "p99": sorted_times[int(n * 0.99)] if n > 0 else 0,
            "max": max(sorted_times),
            "min": min(sorted_times),
            "std": statistics.stdev(sorted_times) if n > 1 else 0,
            "count": n
        }
    
    # Token calculations
    def _calc_tokens(self, logs: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Calculate token statistics."""
        logs = logs or self.logs
        
        prompt_tokens = [l.get("prompt_tokens", 0) for l in logs if l.get("prompt_tokens") is not None]
        completion_tokens = [l.get("completion_tokens", 0) for l in logs if l.get("completion_tokens") is not None]
        total_tokens = [l.get("total_tokens", 0) for l in logs if l.get("total_tokens") is not None]
        
        if not total_tokens:
            return {k: 0 for k in [
                "total_prompt_tokens", "total_completion_tokens", "total_tokens",
                "avg_prompt_tokens", "avg_completion_tokens", "avg_total_tokens",
                "max_prompt_tokens", "max_completion_tokens", "max_total_tokens",
                "min_prompt_tokens", "min_completion_tokens", "min_total_tokens"
            ]}
        
        return {
            "total_prompt_tokens": sum(prompt_tokens),
            "total_completion_tokens": sum(completion_tokens),
            "total_tokens": sum(total_tokens),
            "avg_prompt_tokens": statistics.mean(prompt_tokens) if prompt_tokens else 0,
            "avg_completion_tokens": statistics.mean(completion_tokens) if completion_tokens else 0,
            "avg_total_tokens": statistics.mean(total_tokens),
            "max_prompt_tokens": max(prompt_tokens) if prompt_tokens else 0,
            "max_completion_tokens": max(completion_tokens) if completion_tokens else 0,
            "max_total_tokens": max(total_tokens),
            "min_prompt_tokens": min(prompt_tokens) if prompt_tokens else 0,
            "min_completion_tokens": min(completion_tokens) if completion_tokens else 0,
            "min_total_tokens": min(total_tokens)
        }
    
    # Graph calculations
    def _calc_graph(self, logs: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Calculate knowledge graph statistics."""
        logs = logs or self.logs
        
        nodes = [l.get("graph_nodes", 0) for l in logs if l.get("graph_nodes") is not None]
        relationships = [l.get("graph_relationships", 0) for l in logs if l.get("graph_relationships") is not None]
        cypher_queries = [l.get("cypher_queries", 0) for l in logs if l.get("cypher_queries") is not None]
        traversals = [l.get("graph_traversals", 0) for l in logs if l.get("graph_traversals") is not None]
        depths = [l.get("avg_traversal_depth", 0) for l in logs if l.get("avg_traversal_depth") is not None]
        cache_hits = sum(1 for l in logs if l.get("cache_hit", False))
        knowledge_reused = sum(1 for l in logs if l.get("knowledge_reused", False))
        
        total_queries = len(logs)
        
        return {
            "total_nodes": max(nodes) if nodes else 0,  # Graph size is typically constant
            "total_relationships": max(relationships) if relationships else 0,
            "avg_nodes_per_query": statistics.mean(nodes) if nodes else 0,
            "avg_relationships_per_query": statistics.mean(relationships) if relationships else 0,
            "total_cypher_queries": sum(cypher_queries),
            "total_traversals": sum(traversals),
            "avg_traversals_per_query": statistics.mean(traversals) if traversals else 0,
            "avg_traversal_depth": statistics.mean(depths) if depths else 0,
            "max_traversal_depth": max(depths) if depths else 0,
            "cache_hits": cache_hits,
            "cache_hit_rate": cache_hits / total_queries if total_queries > 0 else 0,
            "knowledge_reused_count": knowledge_reused,
            "knowledge_reuse_rate": knowledge_reused / total_queries if total_queries > 0 else 0
        }
    
    # Quality calculations
    def _calc_quality(self, logs: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Calculate AI quality statistics."""
        logs = logs or self.logs
        
        total = len(logs)
        hallucinations = sum(1 for l in logs if l.get("hallucination", False))
        confidences = [l.get("confidence", 0) for l in logs if l.get("confidence") is not None]
        retrieval_acc = [l.get("retrieval_accuracy", 0) for l in logs if l.get("retrieval_accuracy") is not None]
        context_reuse = [l.get("context_reuse_pct", 0) for l in logs if l.get("context_reuse_pct") is not None]
        
        high_confidence = sum(1 for c in confidences if c >= 0.80)
        
        return {
            "total_queries": total,
            "hallucination_count": hallucinations,
            "hallucination_rate": hallucinations / total if total > 0 else 0,
            "avg_confidence": statistics.mean(confidences) if confidences else 0,
            "min_confidence": min(confidences) if confidences else 0,
            "max_confidence": max(confidences) if confidences else 0,
            "avg_retrieval_accuracy": statistics.mean(retrieval_acc) if retrieval_acc else 0,
            "avg_context_reuse_pct": statistics.mean(context_reuse) if context_reuse else 0,
            "high_confidence_count": high_confidence,
            "high_confidence_rate": high_confidence / total if total > 0 else 0
        }
    
    # Cost calculations
    def _calc_cost(self, logs: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Calculate cost statistics."""
        logs = logs or self.logs
        
        costs = [l.get("cost", 0) for l in logs if l.get("cost") is not None]
        models = [l.get("model", "unknown") for l in logs]
        architectures = [l.get("architecture", "unknown") for l in logs]
        
        cost_by_model = defaultdict(float)
        cost_by_arch = defaultdict(float)
        
        for log in logs:
            cost = log.get("cost", 0)
            model = log.get("model", "unknown")
            arch = log.get("architecture", "unknown")
            cost_by_model[model] += cost
            cost_by_arch[arch] += cost
        
        total_queries = len(costs)
        
        return {
            "total_cost": sum(costs),
            "avg_cost_per_query": statistics.mean(costs) if costs else 0,
            "cost_per_100_queries": (statistics.mean(costs) * 100) if costs else 0,
            "cost_per_1000_queries": (statistics.mean(costs) * 1000) if costs else 0,
            "max_cost": max(costs) if costs else 0,
            "min_cost": min(costs) if costs else 0,
            "cost_by_model": dict(cost_by_model),
            "cost_by_architecture": dict(cost_by_arch)
        }
    
    # Portfolio calculations
    def _calc_portfolio(self, logs: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Calculate portfolio-specific statistics."""
        logs = logs or self.logs
        
        products = [l.get("products_retrieved", 0) for l in logs if l.get("products_retrieved") is not None]
        competitors = [l.get("competitors_found", 0) for l in logs if l.get("competitors_found") is not None]
        recommendations = [l.get("recommendations_generated", 0) for l in logs if l.get("recommendations_generated") is not None]
        attributes = [l.get("product_attributes_used", 0) for l in logs if l.get("product_attributes_used") is not None]
        depth = [l.get("comparison_depth", 0) for l in logs if l.get("comparison_depth") is not None]
        graph_traversed = [l.get("graph_relationships_traversed", 0) for l in logs if l.get("graph_relationships_traversed") is not None]
        
        return {
            "total_products_retrieved": sum(products),
            "avg_products_retrieved": statistics.mean(products) if products else 0,
            "total_competitors_found": sum(competitors),
            "avg_competitors_found": statistics.mean(competitors) if competitors else 0,
            "total_recommendations": sum(recommendations),
            "avg_recommendations": statistics.mean(recommendations) if recommendations else 0,
            "total_attributes_used": sum(attributes),
            "avg_attributes_used": statistics.mean(attributes) if attributes else 0,
            "total_comparison_depth": sum(depth),
            "avg_comparison_depth": statistics.mean(depth) if depth else 0,
            "total_graph_relationships_traversed": sum(graph_traversed),
            "avg_graph_relationships_traversed": statistics.mean(graph_traversed) if graph_traversed else 0
        }
    
    # Retrieval calculations
    def _calc_retrieval(self, logs: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Calculate retrieval statistics."""
        logs = logs or self.logs
        
        docs = [l.get("documents_retrieved", 0) for l in logs if l.get("documents_retrieved") is not None]
        
        if not docs:
            return {
                "total_documents_retrieved": 0,
                "avg_documents_retrieved": 0,
                "max_documents_retrieved": 0,
                "min_documents_retrieved": 0
            }
        
        return {
            "total_documents_retrieved": sum(docs),
            "avg_documents_retrieved": statistics.mean(docs),
            "max_documents_retrieved": max(docs),
            "min_documents_retrieved": min(docs)
        }


def calculate_statistics(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Convenience function to calculate all statistics.
    
    Args:
        logs: List of query log dictionaries
        
    Returns:
        Dictionary with all calculated statistics
    """
    calculator = StatisticsCalculator(logs)
    return calculator.calculate_all()


def print_statistics_summary(stats: Dict[str, Any]):
    """Print a human-readable summary of statistics."""
    overall = stats.get("overall", {})
    
    print("=" * 60)
    print("GT2 BENCHMARK STATISTICS SUMMARY")
    print("=" * 60)
    
    print(f"\nTotal Queries: {overall.get('total_queries', 0)}")
    
    print("\n--- LATENCY (ms) ---")
    lat = overall.get("latency", {})
    print(f"  Mean: {lat.get('mean', 0):.2f}")
    print(f"  Median: {lat.get('median', 0):.2f}")
    print(f"  P95: {lat.get('p95', 0):.2f}")
    print(f"  P99: {lat.get('p99', 0):.2f}")
    print(f"  Min: {lat.get('min', 0):.2f}")
    print(f"  Max: {lat.get('max', 0):.2f}")
    
    print("\n--- TOKENS ---")
    tok = overall.get("tokens", {})
    print(f"  Total: {tok.get('total_tokens', 0):,}")
    print(f"  Avg/Query: {tok.get('avg_total_tokens', 0):.0f}")
    print(f"  Prompt: {tok.get('total_prompt_tokens', 0):,}")
    print(f"  Completion: {tok.get('total_completion_tokens', 0):,}")
    
    print("\n--- COST ---")
    cost = overall.get("cost", {})
    print(f"  Total: ${cost.get('total_cost', 0):.4f}")
    print(f"  Avg/Query: ${cost.get('avg_cost_per_query', 0):.6f}")
    print(f"  Per 100: ${cost.get('cost_per_100_queries', 0):.4f}")
    print(f"  Per 1000: ${cost.get('cost_per_1000_queries', 0):.4f}")
    
    print("\n--- QUALITY ---")
    qual = overall.get("quality", {})
    print(f"  Hallucination Rate: {qual.get('hallucination_rate', 0)*100:.2f}%")
    print(f"  Avg Confidence: {qual.get('avg_confidence', 0):.2f}")
    print(f"  Cache Hit Rate: {overall.get('graph', {}).get('cache_hit_rate', 0)*100:.2f}%")
    print(f"  Knowledge Reuse: {overall.get('graph', {}).get('knowledge_reuse_rate', 0)*100:.2f}%")
    
    print("\n--- PORTFOLIO ---")
    port = overall.get("portfolio", {})
    print(f"  Products/Query: {port.get('avg_products_retrieved', 0):.2f}")
    print(f"  Competitors/Query: {port.get('avg_competitors_found', 0):.2f}")
    print(f"  Recommendations/Query: {port.get('avg_recommendations', 0):.2f}")
    print(f"  Attributes/Query: {port.get('avg_attributes_used', 0):.2f}")
    print(f"  Comparison Depth: {port.get('avg_comparison_depth', 0):.2f}")
    
    print("\n--- BY ARCHITECTURE ---")
    for arch, arch_stats in stats.get("by_architecture", {}).items():
        print(f"\n  {arch}:")
        print(f"    Queries: {arch_stats.get('total_queries', 0)}")
        print(f"    Avg Latency: {arch_stats.get('latency', {}).get('mean', 0):.0f}ms")
        print(f"    Avg Cost: ${arch_stats.get('cost', {}).get('avg_cost_per_query', 0):.6f}")
        print(f"    Hallucination: {arch_stats.get('quality', {}).get('hallucination_rate', 0)*100:.1f}%")
    
    print("=" * 60)