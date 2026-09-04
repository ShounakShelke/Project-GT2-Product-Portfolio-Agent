"""
Chart Generator module for the GT2 Benchmark Framework.
Generates all required charts for the benchmark report.
"""

import os
from typing import Dict, Any, List, Optional
from pathlib import Path
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

from benchmark.config import config


class ChartGenerator:
    """
    Generates all benchmark charts as image files.
    """
    
    def __init__(self, stats: Dict[str, Any], output_dir: Optional[str] = None):
        self.stats = stats
        self.output_dir = Path(output_dir or config.charts_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Set style
        plt.style.use(config.chart_style)
        self.colors = {
            'primary': '#2F5496',
            'secondary': '#548235',
            'accent': '#BF8F00',
            'danger': '#C00000',
            'light': '#D6E4F0',
            'architectures': {
                'Deep Research': '#2F5496',
                'Agentic RAG': '#548235',
                'GraphRAG': '#BF8F00',
                'GT2 Product Portfolio Agent': '#C00000'
            }
        }
    
    def generate_all_charts(self) -> List[str]:
        """Generate all benchmark charts and return list of file paths."""
        chart_files = []
        
        # 1. Response Time Chart
        chart_files.append(self._generate_response_time_chart())
        
        # 2. Token Usage Chart
        chart_files.append(self._generate_token_usage_chart())
        
        # 3. Cost Chart
        chart_files.append(self._generate_cost_chart())
        
        # 4. Graph Growth Chart
        chart_files.append(self._generate_graph_growth_chart())
        
        # 5. Cache Hit % Chart
        chart_files.append(self._generate_cache_hit_chart())
        
        # 6. Knowledge Reuse Chart
        chart_files.append(self._generate_knowledge_reuse_chart())
        
        # 7. Hallucination Rate Chart
        chart_files.append(self._generate_hallucination_chart())
        
        # 8. Recommendation Accuracy Chart
        chart_files.append(self._generate_recommendation_accuracy_chart())
        
        # 9. Competitor Coverage Chart
        chart_files.append(self._generate_competitor_coverage_chart())
        
        # 10. Portfolio Completeness Chart
        chart_files.append(self._generate_portfolio_completeness_chart())
        
        # 11. Architecture Comparison Radar
        chart_files.append(self._generate_architecture_radar_chart())
        
        # 12. Latency Distribution
        chart_files.append(self._generate_latency_distribution_chart())
        
        return chart_files
    
    def _save_figure(self, filename: str) -> str:
        """Save figure and return path."""
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=config.chart_dpi, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        plt.close()
        return str(filepath)
    
    # ==================== CHART 1: Response Time ====================
    def _generate_response_time_chart(self) -> str:
        """Generate response time comparison chart."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(config.chart_width, config.chart_height / 2))
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        # Bar chart - Mean, Median, P95, Max
        metrics = ['mean', 'median', 'p95', 'max']
        metric_labels = ['Mean', 'Median', 'P95', 'Max']
        x = np.arange(len(architectures))
        width = 0.18
        
        for i, (metric, label) in enumerate(zip(metrics, metric_labels)):
            values = [by_arch[arch].get("latency", {}).get(metric, 0) for arch in architectures]
            bars = ax1.bar(x + i * width, values, width, label=label, 
                          color=plt.cm.Set2(i), edgecolor='white', linewidth=0.5)
        
        ax1.set_xlabel('Architecture')
        ax1.set_ylabel('Response Time (ms)')
        ax1.set_title('Response Time by Architecture')
        ax1.set_xticks(x + width * 1.5)
        ax1.set_xticklabels(architectures, rotation=15, ha='right')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for i, (metric, label) in enumerate(zip(metrics, metric_labels)):
            values = [by_arch[arch].get("latency", {}).get(metric, 0) for arch in architectures]
            for j, v in enumerate(values):
                if v > 0:
                    ax1.text(x[j] + i * width, v + max(values) * 0.01, f'{v:.0f}', 
                            ha='center', va='bottom', fontsize=7)
        
        # Box plot style - latency distribution
        for i, arch in enumerate(architectures):
            lat = by_arch[arch].get("latency", {})
            mean = lat.get('mean', 0)
            std = lat.get('std', 0)
            p95 = lat.get('p95', 0)
            min_v = lat.get('min', 0)
            max_v = lat.get('max', 0)
            
            # Draw box
            box_bottom = mean - std
            box_top = mean + std
            ax2.bar(i, box_top - box_bottom, bottom=box_bottom, width=0.5, 
                   color=self.colors['architectures'].get(arch, '#888888'), alpha=0.5, edgecolor='black')
            # Mean line
            ax2.hlines(mean, i - 0.25, i + 0.25, colors='black', linewidth=2)
            # Whiskers
            ax2.vlines(i, min_v, max_v, colors='black', linewidth=1)
            ax2.hlines(min_v, i - 0.1, i + 0.1, colors='black', linewidth=1)
            ax2.hlines(max_v, i - 0.1, i + 0.1, colors='black', linewidth=1)
            # P95
            ax2.plot(i, p95, 'r^', markersize=8)
        
        ax2.set_xlabel('Architecture')
        ax2.set_ylabel('Response Time (ms)')
        ax2.set_title('Latency Distribution (Box: ±1σ, ^: P95)')
        ax2.set_xticks(range(len(architectures)))
        ax2.set_xticklabels(architectures, rotation=15, ha='right')
        ax2.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        return self._save_figure('01_response_time.png')
    
    # ==================== CHART 2: Token Usage ====================
    def _generate_token_usage_chart(self) -> str:
        """Generate token usage chart."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(config.chart_width, config.chart_height / 2))
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        # Stacked bar - Prompt vs Completion tokens
        prompt_tokens = [by_arch[arch].get("tokens", {}).get("avg_prompt_tokens", 0) for arch in architectures]
        completion_tokens = [by_arch[arch].get("tokens", {}).get("avg_completion_tokens", 0) for arch in architectures]
        
        x = np.arange(len(architectures))
        ax1.bar(x, prompt_tokens, label='Prompt Tokens', color=self.colors['primary'], alpha=0.8)
        ax1.bar(x, completion_tokens, bottom=prompt_tokens, label='Completion Tokens', 
               color=self.colors['secondary'], alpha=0.8)
        
        ax1.set_xlabel('Architecture')
        ax1.set_ylabel('Average Tokens per Query')
        ax1.set_title('Token Usage by Architecture')
        ax1.set_xticks(x)
        ax1.set_xticklabels(architectures, rotation=15, ha='right')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        # Add total labels
        for i, (p, c) in enumerate(zip(prompt_tokens, completion_tokens)):
            ax1.text(i, p + c + max(prompt_tokens) * 0.02, f'{p+c:.0f}', 
                    ha='center', va='bottom', fontsize=9, fontweight='bold')
        
        # Pie chart - Overall token distribution
        overall = self.stats.get("overall", {})
        tok = overall.get("tokens", {})
        total_prompt = tok.get("total_prompt_tokens", 0)
        total_completion = tok.get("total_completion_tokens", 0)
        
        if total_prompt + total_completion > 0:
            ax2.pie([total_prompt, total_completion], 
                   labels=['Prompt Tokens', 'Completion Tokens'],
                   colors=[self.colors['primary'], self.colors['secondary']],
                   autopct='%1.1f%%', startangle=90)
            ax2.set_title('Overall Token Distribution')
        
        plt.tight_layout()
        return self._save_figure('02_token_usage.png')
    
    # ==================== CHART 3: Cost ====================
    def _generate_cost_chart(self) -> str:
        """Generate cost analysis chart."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(config.chart_width, config.chart_height / 2))
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        # Bar chart - Cost per query
        avg_costs = [by_arch[arch].get("cost", {}).get("avg_cost_per_query", 0) for arch in architectures]
        total_costs = [by_arch[arch].get("cost", {}).get("total_cost", 0) for arch in architectures]
        
        x = np.arange(len(architectures))
        width = 0.35
        
        bars1 = ax1.bar(x - width/2, avg_costs, width, label='Avg Cost/Query ($)', 
                       color=self.colors['primary'], alpha=0.8)
        bars2 = ax1.bar(x + width/2, total_costs, width, label='Total Cost ($)', 
                       color=self.colors['secondary'], alpha=0.8)
        
        ax1.set_xlabel('Architecture')
        ax1.set_ylabel('Cost ($)')
        ax1.set_title('Cost Analysis by Architecture')
        ax1.set_xticks(x)
        ax1.set_xticklabels(architectures, rotation=15, ha='right')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        # Format y-axis as currency
        ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter('$%.4f'))
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax1.text(bar.get_x() + bar.get_width()/2., height + max(avg_costs) * 0.01,
                            f'${height:.4f}', ha='center', va='bottom', fontsize=8)
        
        # Cost per 100/1000 queries
        cost_100 = [by_arch[arch].get("cost", {}).get("cost_per_100_queries", 0) for arch in architectures]
        cost_1000 = [by_arch[arch].get("cost", {}).get("cost_per_1000_queries", 0) for arch in architectures]
        
        bars3 = ax2.bar(x - width/2, cost_100, width, label='Cost/100 Queries ($)', 
                       color=self.colors['primary'], alpha=0.8)
        bars4 = ax2.bar(x + width/2, cost_1000, width, label='Cost/1000 Queries ($)', 
                       color=self.colors['secondary'], alpha=0.8)
        
        ax2.set_xlabel('Architecture')
        ax2.set_ylabel('Cost ($)')
        ax2.set_title('Projected Cost at Scale')
        ax2.set_xticks(x)
        ax2.set_xticklabels(architectures, rotation=15, ha='right')
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)
        ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter('$%.2f'))
        
        # Add value labels
        for bars in [bars3, bars4]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax2.text(bar.get_x() + bar.get_width()/2., height + max(cost_100) * 0.01,
                            f'${height:.2f}', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        return self._save_figure('03_cost_analysis.png')
    
    # ==================== CHART 4: Graph Growth ====================
    def _generate_graph_growth_chart(self) -> str:
        """Generate graph growth chart."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(config.chart_width, config.chart_height / 2))
        
        overall = self.stats.get("overall", {})
        by_arch = self.stats.get("by_architecture", {})
        trends = self.stats.get("trends", {})
        
        # Current graph state
        graph = overall.get("graph", {})
        nodes = graph.get("total_nodes", 0)
        relationships = graph.get("total_relationships", 0)
        
        categories = ['Nodes', 'Relationships']
        values = [nodes, relationships]
        colors = [self.colors['primary'], self.colors['secondary']]
        
        bars = ax1.bar(categories, values, color=colors, alpha=0.8, edgecolor='white', linewidth=1)
        ax1.set_ylabel('Count')
        ax1.set_title('Knowledge Graph Size')
        ax1.grid(axis='y', alpha=0.3)
        
        for bar, val in zip(bars, values):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(values) * 0.01,
                    f'{val:,}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # Query volume over time
        volume = trends.get("query_volume_over_time", {})
        if volume:
            hours = sorted(volume.keys())
            counts = [volume[h] for h in hours]
            
            ax2.plot(range(len(hours)), counts, marker='o', color=self.colors['primary'], linewidth=2)
            ax2.set_xlabel('Time (Hours)')
            ax2.set_ylabel('Query Count')
            ax2.set_title('Query Volume Over Time')
            ax2.set_xticks(range(0, len(hours), max(1, len(hours)//10)))
            ax2.set_xticklabels([hours[i] for i in range(0, len(hours), max(1, len(hours)//10))], rotation=45)
            ax2.grid(axis='y', alpha=0.3)
        else:
            # Show by architecture
            arches = list(by_arch.keys())
            query_counts = [by_arch[arch].get("total_queries", 0) for arch in arches]
            
            bars = ax2.bar(arches, query_counts, 
                          color=[self.colors['architectures'].get(a, '#888888') for a in arches],
                          alpha=0.8, edgecolor='white', linewidth=1)
            ax2.set_ylabel('Total Queries')
            ax2.set_title('Queries per Architecture')
            ax2.set_xticklabels(arches, rotation=15, ha='right')
            ax2.grid(axis='y', alpha=0.3)
            
            for bar, val in zip(bars, query_counts):
                ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(query_counts) * 0.01,
                        f'{val}', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        return self._save_figure('04_graph_growth.png')
    
    # ==================== CHART 5: Cache Hit % ====================
    def _generate_cache_hit_chart(self) -> str:
        """Generate cache hit rate chart."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(config.chart_width, config.chart_height / 2))
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        # Cache hit rate by architecture
        cache_hits = [by_arch[arch].get("graph", {}).get("cache_hits", 0) for arch in architectures]
        cache_rates = [by_arch[arch].get("graph", {}).get("cache_hit_rate", 0) * 100 for arch in architectures]
        knowledge_reuse = [by_arch[arch].get("graph", {}).get("knowledge_reuse_rate", 0) * 100 for arch in architectures]
        
        x = np.arange(len(architectures))
        width = 0.35
        
        bars1 = ax1.bar(x - width/2, cache_rates, width, label='Cache Hit Rate (%)', 
                       color=self.colors['primary'], alpha=0.8)
        bars2 = ax1.bar(x + width/2, knowledge_reuse, width, label='Knowledge Reuse Rate (%)', 
                       color=self.colors['secondary'], alpha=0.8)
        
        ax1.set_xlabel('Architecture')
        ax1.set_ylabel('Rate (%)')
        ax1.set_title('Cache & Knowledge Reuse Rates')
        ax1.set_xticks(x)
        ax1.set_xticklabels(architectures, rotation=15, ha='right')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        ax1.set_ylim(0, 100)
        
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax1.text(bar.get_x() + bar.get_width()/2., height + 1,
                            f'{height:.1f}%', ha='center', va='bottom', fontsize=9)
        
        # Overall cache stats
        overall = self.stats.get("overall", {})
        graph = overall.get("graph", {})
        total_hits = graph.get("cache_hits", 0)
        total_queries = overall.get("total_queries", 0)
        total_misses = max(0, total_queries - total_hits)
        
        if total_queries > 0:
            ax2.pie([total_hits, total_misses], 
                   labels=['Cache Hits', 'Cache Misses'],
                   colors=[self.colors['secondary'], self.colors['danger']],
                   autopct='%1.1f%%', startangle=90)
            ax2.set_title(f'Overall Cache Performance\n({total_hits}/{total_queries} hits)')
        
        plt.tight_layout()
        return self._save_figure('05_cache_hit.png')
    
    # ==================== CHART 6: Knowledge Reuse ====================
    def _generate_knowledge_reuse_chart(self) -> str:
        """Generate knowledge reuse chart."""
        fig, ax = plt.subplots(1, 1, figsize=(config.chart_width / 1.5, config.chart_height / 2))
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        knowledge_reused = [by_arch[arch].get("graph", {}).get("knowledge_reused_count", 0) for arch in architectures]
        knowledge_reuse_rate = [by_arch[arch].get("graph", {}).get("knowledge_reuse_rate", 0) * 100 for arch in architectures]
        cache_hits = [by_arch[arch].get("graph", {}).get("cache_hits", 0) for arch in architectures]
        
        x = np.arange(len(architectures))
        width = 0.25
        
        bars1 = ax.bar(x - width, knowledge_reused, width, label='Knowledge Reused (Count)', 
                      color=self.colors['primary'], alpha=0.8)
        bars2 = ax.bar(x, cache_hits, width, label='Cache Hits (Count)', 
                      color=self.colors['secondary'], alpha=0.8)
        
        # Rate on secondary axis
        ax2 = ax.twinx()
        ax2.plot(x, knowledge_reuse_rate, 'ro-', label='Knowledge Reuse Rate (%)', linewidth=2, markersize=8)
        ax2.set_ylabel('Rate (%)', color='red')
        ax2.tick_params(axis='y', labelcolor='red')
        ax2.set_ylim(0, 100)
        
        ax.set_xlabel('Architecture')
        ax.set_ylabel('Count')
        ax.set_title('Knowledge Reuse & Cache Effectiveness')
        ax.set_xticks(x)
        ax.set_xticklabels(architectures, rotation=15, ha='right')
        ax.grid(axis='y', alpha=0.3)
        
        # Combine legends
        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        plt.tight_layout()
        return self._save_figure('06_knowledge_reuse.png')
    
    # ==================== CHART 7: Hallucination Rate ====================
    def _generate_hallucination_chart(self) -> str:
        """Generate hallucination rate chart."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(config.chart_width, config.chart_height / 2))
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        # Hallucination rate by architecture
        hallucination_rates = [by_arch[arch].get("quality", {}).get("hallucination_rate", 0) * 100 for arch in architectures]
        hallucination_counts = [by_arch[arch].get("quality", {}).get("hallucination_count", 0) for arch in architectures]
        confidences = [by_arch[arch].get("quality", {}).get("avg_confidence", 0) for arch in architectures]
        
        colors = [self.colors['danger'] if r > 5 else self.colors['accent'] if r > 1 else self.colors['secondary'] 
                 for r in hallucination_rates]
        
        bars = ax1.bar(architectures, hallucination_rates, color=colors, alpha=0.8, edgecolor='white', linewidth=1)
        ax1.set_ylabel('Hallucination Rate (%)')
        ax1.set_title('Hallucination Rate by Architecture')
        ax1.set_xticklabels(architectures, rotation=15, ha='right')
        ax1.grid(axis='y', alpha=0.3)
        ax1.set_ylim(0, max(hallucination_rates) * 1.3 if max(hallucination_rates) > 0 else 10)
        
        # Add threshold line
        ax1.axhline(y=5, color='red', linestyle='--', alpha=0.5, label='Threshold (5%)')
        ax1.legend()
        
        for bar, rate, count in zip(bars, hallucination_rates, hallucination_counts):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.1,
                    f'{rate:.2f}%\n({count})', ha='center', va='bottom', fontsize=9)
        
        # Confidence vs Hallucination scatter
        for i, arch in enumerate(architectures):
            color = self.colors['architectures'].get(arch, '#888888')
            ax2.scatter(hallucination_rates[i], confidences[i], s=200, color=color, alpha=0.7, label=arch)
            ax2.annotate(arch, (hallucination_rates[i], confidences[i]), 
                        textcoords="offset points", xytext=(5,5), fontsize=9)
        
        ax2.set_xlabel('Hallucination Rate (%)')
        ax2.set_ylabel('Average Confidence')
        ax2.set_title('Confidence vs Hallucination')
        ax2.grid(alpha=0.3)
        ax2.axvline(x=5, color='red', linestyle='--', alpha=0.5)
        
        plt.tight_layout()
        return self._save_figure('07_hallucination_rate.png')
    
    # ==================== CHART 8: Recommendation Accuracy ====================
    def _generate_recommendation_accuracy_chart(self) -> str:
        """Generate recommendation accuracy chart."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(config.chart_width, config.chart_height / 2))
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        # Recommendations generated
        recommendations = [by_arch[arch].get("portfolio", {}).get("avg_recommendations", 0) for arch in architectures]
        products = [by_arch[arch].get("portfolio", {}).get("avg_products_retrieved", 0) for arch in architectures]
        competitors = [by_arch[arch].get("portfolio", {}).get("avg_competitors_found", 0) for arch in architectures]
        
        x = np.arange(len(architectures))
        width = 0.25
        
        bars1 = ax1.bar(x - width, recommendations, width, label='Recommendations/Query', 
                       color=self.colors['primary'], alpha=0.8)
        bars2 = ax1.bar(x, products, width, label='Products Retrieved/Query', 
                       color=self.colors['secondary'], alpha=0.8)
        bars3 = ax1.bar(x + width, competitors, width, label='Competitors Found/Query', 
                       color=self.colors['accent'], alpha=0.8)
        
        ax1.set_xlabel('Architecture')
        ax1.set_ylabel('Average per Query')
        ax1.set_title('Portfolio Output Metrics')
        ax1.set_xticks(x)
        ax1.set_xticklabels(architectures, rotation=15, ha='right')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        for bars in [bars1, bars2, bars3]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                            f'{height:.2f}', ha='center', va='bottom', fontsize=8)
        
        # Comparison depth
        depth = [by_arch[arch].get("portfolio", {}).get("avg_comparison_depth", 0) for arch in architectures]
        attrs = [by_arch[arch].get("portfolio", {}).get("avg_attributes_used", 0) for arch in architectures]
        traversed = [by_arch[arch].get("portfolio", {}).get("avg_graph_relationships_traversed", 0) for arch in architectures]
        
        bars4 = ax2.bar(x - width, depth, width, label='Comparison Depth', 
                       color=self.colors['primary'], alpha=0.8)
        bars5 = ax2.bar(x, attrs, width, label='Attributes Used', 
                       color=self.colors['secondary'], alpha=0.8)
        bars6 = ax2.bar(x + width, traversed, width, label='Graph Relationships Traversed', 
                       color=self.colors['accent'], alpha=0.8)
        
        ax2.set_xlabel('Architecture')
        ax2.set_ylabel('Average per Query')
        ax2.set_title('Analysis Depth Metrics')
        ax2.set_xticks(x)
        ax2.set_xticklabels(architectures, rotation=15, ha='right')
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)
        
        for bars in [bars4, bars5, bars6]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax2.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                            f'{height:.2f}', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        return self._save_figure('08_recommendation_accuracy.png')
    
    # ==================== CHART 9: Competitor Coverage ====================
    def _generate_competitor_coverage_chart(self) -> str:
        """Generate competitor coverage chart."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(config.chart_width, config.chart_height / 2))
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        competitors = [by_arch[arch].get("portfolio", {}).get("avg_competitors_found", 0) for arch in architectures]
        products = [by_arch[arch].get("portfolio", {}).get("avg_products_retrieved", 0) for arch in architectures]
        
        # Competitor to product ratio
        ratios = [c/p if p > 0 else 0 for c, p in zip(competitors, products)]
        
        colors = [self.colors['secondary'] if r >= 1 else self.colors['accent'] if r >= 0.5 else self.colors['danger'] 
                 for r in ratios]
        
        bars = ax1.bar(architectures, ratios, color=colors, alpha=0.8, edgecolor='white', linewidth=1)
        ax1.set_ylabel('Competitors per Product')
        ax1.set_title('Competitor Coverage Ratio')
        ax1.set_xticklabels(architectures, rotation=15, ha='right')
        ax1.grid(axis='y', alpha=0.3)
        ax1.axhline(y=1, color='green', linestyle='--', alpha=0.5, label='1:1 Ratio')
        ax1.legend()
        
        for bar, ratio in zip(bars, ratios):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.02,
                    f'{ratio:.2f}', ha='center', va='bottom', fontsize=9)
        
        # Products vs Competitors scatter
        for i, arch in enumerate(architectures):
            color = self.colors['architectures'].get(arch, '#888888')
            ax2.scatter(products[i], competitors[i], s=300, color=color, alpha=0.7, label=arch)
            ax2.annotate(arch, (products[i], competitors[i]), 
                        textcoords="offset points", xytext=(5,5), fontsize=9)
        
        ax2.set_xlabel('Products Retrieved')
        ax2.set_ylabel('Competitors Found')
        ax2.set_title('Products vs Competitors Coverage')
        ax2.grid(alpha=0.3)
        # Add diagonal line for 1:1
        max_val = max(max(products) if products else 1, max(competitors) if competitors else 1)
        ax2.plot([0, max_val], [0, max_val], 'g--', alpha=0.5, label='1:1 Line')
        ax2.legend()
        
        plt.tight_layout()
        return self._save_figure('09_competitor_coverage.png')
    
    # ==================== CHART 10: Portfolio Completeness ====================
    def _generate_portfolio_completeness_chart(self) -> str:
        """Generate portfolio completeness radar chart."""
        fig = plt.figure(figsize=(config.chart_width / 1.5, config.chart_height / 1.5))
        ax = fig.add_subplot(111, projection='polar')
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        # Metrics for radar chart (normalized 0-1)
        metrics = [
            'avg_products_retrieved',
            'avg_competitors_found', 
            'avg_recommendations',
            'avg_attributes_used',
            'avg_comparison_depth',
            'avg_graph_relationships_traversed'
        ]
        
        metric_labels = [
            'Products\nRetrieved',
            'Competitors\nFound',
            'Recommendations\nGenerated',
            'Attributes\nUsed',
            'Comparison\nDepth',
            'Graph\nTraversed'
        ]
        
        # Get max values for normalization
        max_values = {}
        for m in metrics:
            max_values[m] = max([by_arch[arch].get("portfolio", {}).get(m, 0) for arch in architectures] + [1])
        
        angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
        angles += angles[:1]  # Complete the circle
        
        for arch in architectures:
            portfolio = by_arch[arch].get("portfolio", {})
            values = [portfolio.get(m, 0) / max_values[m] for m in metrics]
            values += values[:1]  # Complete the circle
            
            color = self.colors['architectures'].get(arch, '#888888')
            ax.plot(angles, values, 'o-', linewidth=2, label=arch, color=color)
            ax.fill(angles, values, alpha=0.15, color=color)
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metric_labels, fontsize=9)
        ax.set_ylim(0, 1)
        ax.set_title('Portfolio Completeness Radar', size=14, pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
        ax.grid(True)
        
        plt.tight_layout()
        return self._save_figure('10_portfolio_completeness.png')
    
    # ==================== CHART 11: Architecture Comparison Radar ====================
    def _generate_architecture_radar_chart(self) -> str:
        """Generate overall architecture comparison radar chart."""
        fig = plt.figure(figsize=(config.chart_width / 1.5, config.chart_height / 1.5))
        ax = fig.add_subplot(111, projection='polar')
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        # Key metrics for comparison (lower is better for some)
        metrics = [
            ('latency', 'mean', 'Latency (ms)', True),  # lower better
            ('cost', 'avg_cost_per_query', 'Cost/Query ($)', True),  # lower better
            ('quality', 'hallucination_rate', 'Hallucination Rate', True),  # lower better
            ('quality', 'avg_confidence', 'Confidence', False),  # higher better
            ('graph', 'cache_hit_rate', 'Cache Hit Rate', False),  # higher better
            ('graph', 'knowledge_reuse_rate', 'Knowledge Reuse', False),  # higher better
            ('portfolio', 'avg_products_retrieved', 'Products/Query', False),  # higher better
            ('portfolio', 'avg_recommendations', 'Recommendations', False),  # higher better
        ]
        
        # Get raw values
        raw_data = {}
        for arch in architectures:
            raw_data[arch] = {}
            for cat, key, label, lower_better in metrics:
                raw_data[arch][key] = by_arch[arch].get(cat, {}).get(key, 0)
        
        # Normalize (0-1, where 1 is best)
        normalized = {}
        for arch in architectures:
            normalized[arch] = {}
            for cat, key, label, lower_better in metrics:
                values = [raw_data[a][key] for a in architectures]
                min_v, max_v = min(values), max(values)
                if max_v == min_v:
                    normalized[arch][key] = 0.5
                elif lower_better:
                    normalized[arch][key] = 1 - (raw_data[arch][key] - min_v) / (max_v - min_v)
                else:
                    normalized[arch][key] = (raw_data[arch][key] - min_v) / (max_v - min_v)
        
        # Plot
        metric_keys = [m[1] for m in metrics]
        metric_labels = [m[2] for m in metrics]
        
        angles = np.linspace(0, 2 * np.pi, len(metric_keys), endpoint=False).tolist()
        angles += angles[:1]
        
        for arch in architectures:
            values = [normalized[arch][k] for k in metric_keys]
            values += values[:1]
            
            color = self.colors['architectures'].get(arch, '#888888')
            ax.plot(angles, values, 'o-', linewidth=2, label=arch, color=color)
            ax.fill(angles, values, alpha=0.15, color=color)
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metric_labels, fontsize=9)
        ax.set_ylim(0, 1)
        ax.set_title('Architecture Comparison Radar\n(1.0 = Best)', size=14, pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
        ax.grid(True)
        
        plt.tight_layout()
        return self._save_figure('11_architecture_radar.png')
    
    # ==================== CHART 12: Latency Distribution ====================
    def _generate_latency_distribution_chart(self) -> str:
        """Generate latency distribution histogram."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(config.chart_width, config.chart_height / 2))
        
        by_arch = self.stats.get("by_architecture", {})
        architectures = list(by_arch.keys())
        
        # Since we don't have raw latency data, create a theoretical distribution
        # based on mean and std for each architecture
        for arch in architectures:
            lat = by_arch[arch].get("latency", {})
            mean = lat.get('mean', 0)
            std = lat.get('std', 0)
            count = lat.get('count', 0)
            
            if count > 0 and std > 0:
                color = self.colors['architectures'].get(arch, '#888888')
                x = np.linspace(max(0, mean - 3*std), mean + 3*std, 100)
                y = count * (1/(std * np.sqrt(2*np.pi))) * np.exp(-0.5 * ((x - mean)/std)**2)
                ax1.plot(x, y, label=arch, color=color, linewidth=2)
                ax1.fill_between(x, y, alpha=0.15, color=color)
        
        ax1.set_xlabel('Response Time (ms)')
        ax1.set_ylabel('Density')
        ax1.set_title('Theoretical Latency Distribution (Normal)')
        ax1.legend()
        ax1.grid(alpha=0.3)
        
        # Bar chart of percentiles
        metrics = ['min', 'mean', 'median', 'p95', 'p99', 'max']
        metric_labels = ['Min', 'Mean', 'Median', 'P95', 'P99', 'Max']
        
        x = np.arange(len(architectures))
        width = 0.13
        
        for i, (metric, label) in enumerate(zip(metrics, metric_labels)):
            values = [by_arch[arch].get("latency", {}).get(metric, 0) for arch in architectures]
            bars = ax2.bar(x + i * width, values, width, label=label, 
                          color=plt.cm.viridis(i / len(metrics)), alpha=0.8)
        
        ax2.set_xlabel('Architecture')
        ax2.set_ylabel('Response Time (ms)')
        ax2.set_title('Latency Percentiles')
        ax2.set_xticks(x + width * 2.5)
        ax2.set_xticklabels(architectures, rotation=15, ha='right')
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        return self._save_figure('12_latency_distribution.png')


def generate_charts(stats: Dict[str, Any], output_dir: Optional[str] = None) -> List[str]:
    """
    Generate all benchmark charts.
    
    Args:
        stats: Statistics dictionary from calculate_statistics()
        output_dir: Optional custom output directory
        
    Returns:
        List of generated chart file paths
    """
    generator = ChartGenerator(stats, output_dir)
    return generator.generate_all_charts()