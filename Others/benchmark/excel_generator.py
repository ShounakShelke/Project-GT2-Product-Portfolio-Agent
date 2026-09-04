"""
Excel Generator module for the GT2 Benchmark Framework.
Generates comprehensive Excel workbooks with all benchmark sheets.
"""

import os
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
from openpyxl.utils import get_column_letter
from openpyxl.chart import LineChart, BarChart, PieChart, Reference, ScatterChart
from openpyxl.chart.axis import DateAxis
from openpyxl.drawing.image import Image as XLImage

from benchmark.config import config
from benchmark.statistics import (
    calculate_statistics, LatencyStats, TokenStats, GraphStats,
    AIQualityStats, CostStats, PortfolioStats, RetrievalStats
)


class ExcelGenerator:
    """
    Generates the GT2 Benchmark Excel workbook with all required sheets.
    """
    
    def __init__(self, stats: Dict[str, Any], output_path: Optional[str] = None):
        self.stats = stats
        self.output_path = output_path or os.path.join(config.output_dir, config.excel_filename)
        self.wb = Workbook()
        
        # Style definitions
        self.header_font = Font(name='Calibri', bold=True, size=11, color='FFFFFF')
        self.header_fill = PatternFill(start_color='2F5496', end_color='2F5496', fill_type='solid')
        self.subheader_font = Font(name='Calibri', bold=True, size=11, color='2F5496')
        self.subheader_fill = PatternFill(start_color='D6E4F0', end_color='D6E4F0', fill_type='solid')
        self.title_font = Font(name='Calibri', bold=True, size=14, color='2F5496')
        self.normal_font = Font(name='Calibri', size=11)
        self.bold_font = Font(name='Calibri', bold=True, size=11)
        self.percent_format = '0.00%'
        self.currency_format = '$#,##0.0000'
        self.number_format = '#,##0'
        self.decimal_format = '#,##0.00'
        
        self.thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        self.green_fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
        self.red_fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
        self.yellow_fill = PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid')
    
    def generate(self) -> str:
        """Generate the complete Excel workbook."""
        # Create all sheets
        self._create_summary_sheet()
        self._create_architecture_metrics_sheet()
        self._create_query_performance_sheet()
        self._create_knowledge_graph_stats_sheet()
        self._create_retrieval_metrics_sheet()
        self._create_llm_metrics_sheet()
        self._create_cost_analysis_sheet()
        self._create_cache_statistics_sheet()
        self._create_repeated_queries_sheet()
        self._create_graph_growth_sheet()
        self._create_failure_cases_sheet()
        self._create_raw_results_sheet()
        self._create_charts_sheet()
        
        # Save
        self.wb.save(self.output_path)
        return self.output_path
    
    def _apply_header_style(self, ws, row: int, max_col: int):
        """Apply header style to a row."""
        for col in range(1, max_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = self.thin_border
    
    def _apply_subheader_style(self, ws, row: int, max_col: int):
        """Apply subheader style to a row."""
        for col in range(1, max_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = self.subheader_font
            cell.fill = self.subheader_fill
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = self.thin_border
    
    def _apply_data_style(self, ws, row: int, max_col: int, formats: Dict[int, str] = None):
        """Apply data style to a row."""
        formats = formats or {}
        for col in range(1, max_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = self.normal_font
            cell.border = self.thin_border
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            if col in formats:
                cell.number_format = formats[col]
    
    def _auto_width(self, ws, min_width: int = 12, max_width: int = 50):
        """Auto-adjust column widths."""
        for col in ws.columns:
            max_length = 0
            column_letter = get_column_letter(col[0].column)
            for cell in col:
                try:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                except:
                    pass
            adjusted_width = min(max(max_length + 2, min_width), max_width)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    # ==================== SHEET 1: SUMMARY ====================
    def _create_summary_sheet(self):
        """Create the Summary sheet."""
        ws = self.wb.active
        ws.title = "Summary"
        
        overall = self.stats.get("overall", {})
        by_arch = self.stats.get("by_architecture", {})
        
        row = 1
        
        # Title
        ws.merge_cells('A1:H1')
        cell = ws['A1']
        cell.value = "GT2 Product Portfolio Agent - Benchmark Summary"
        cell.font = self.title_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 30
        
        row = 3
        
        # Test Info
        ws.cell(row=row, column=1, value="Test Suite").font = self.bold_font
        ws.cell(row=row, column=2, value=config.test_suite_name)
        row += 1
        ws.cell(row=row, column=1, value="Generated").font = self.bold_font
        ws.cell(row=row, column=2, value=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        row += 1
        ws.cell(row=row, column=1, value="Total Queries").font = self.bold_font
        ws.cell(row=row, column=2, value=overall.get("total_queries", 0))
        row += 1
        ws.cell(row=row, column=1, value="Architectures Tested").font = self.bold_font
        ws.cell(row=row, column=2, value=", ".join(by_arch.keys()))
        
        row += 2
        
        # Key Metrics Table
        ws.cell(row=row, column=1, value="KEY METRICS").font = Font(name='Calibri', bold=True, size=12, color='2F5496')
        row += 1
        
        headers = ["Metric", "Value", "Threshold", "Status"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, 4)
        row += 1
        
        # Latency
        lat = overall.get("latency", {})
        self._add_summary_row(ws, row, "Avg Response Time (ms)", lat.get("mean", 0), config.latency_thresholds["mean_ms"], "ms")
        row += 1
        self._add_summary_row(ws, row, "P95 Response Time (ms)", lat.get("p95", 0), config.latency_thresholds["p95_ms"], "ms")
        row += 1
        self._add_summary_row(ws, row, "Max Response Time (ms)", lat.get("max", 0), config.latency_thresholds["max_ms"], "ms")
        row += 1
        
        # Tokens
        tok = overall.get("tokens", {})
        self._add_summary_row(ws, row, "Avg Total Tokens/Query", tok.get("avg_total_tokens", 0), config.token_thresholds["max_total_tokens"], "tokens")
        row += 1
        
        # Cost
        cost = overall.get("cost", {})
        self._add_summary_row(ws, row, "Avg Cost/Query ($)", cost.get("avg_cost_per_query", 0), config.cost_thresholds["max_cost_per_query"], "$")
        row += 1
        self._add_summary_row(ws, row, "Cost/1000 Queries ($)", cost.get("cost_per_1000_queries", 0), config.cost_thresholds["max_cost_per_1000_queries"], "$")
        row += 1
        
        # Quality
        qual = overall.get("quality", {})
        graph = overall.get("graph", {})
        self._add_summary_row(ws, row, "Hallucination Rate (%)", qual.get("hallucination_rate", 0) * 100, config.quality_thresholds["max_hallucination_rate"] * 100, "%", reverse=True)
        row += 1
        self._add_summary_row(ws, row, "Avg Confidence", qual.get("avg_confidence", 0), config.quality_thresholds["min_confidence"], "")
        row += 1
        self._add_summary_row(ws, row, "Cache Hit Rate (%)", graph.get("cache_hit_rate", 0) * 100, config.quality_thresholds["min_cache_hit_rate"] * 100, "%")
        row += 1
        self._add_summary_row(ws, row, "Knowledge Reuse Rate (%)", graph.get("knowledge_reuse_rate", 0) * 100, config.quality_thresholds["min_knowledge_reuse_rate"] * 100, "%")
        row += 1
        
        # Portfolio
        port = overall.get("portfolio", {})
        self._add_summary_row(ws, row, "Avg Products Retrieved", port.get("avg_products_retrieved", 0), config.portfolio_thresholds["min_products_retrieved"], "")
        row += 1
        self._add_summary_row(ws, row, "Avg Competitors Found", port.get("avg_competitors_found", 0), config.portfolio_thresholds["min_competitors_found"], "")
        row += 1
        self._add_summary_row(ws, row, "Avg Recommendations", port.get("avg_recommendations", 0), config.portfolio_thresholds["min_recommendations"], "")
        row += 1
        self._add_summary_row(ws, row, "Avg Comparison Depth", port.get("avg_comparison_depth", 0), config.portfolio_thresholds["min_comparison_depth"], "")
        row += 1
        
        row += 1
        
        # Architecture Comparison Table
        ws.cell(row=row, column=1, value="ARCHITECTURE COMPARISON").font = Font(name='Calibri', bold=True, size=12, color='2F5496')
        row += 1
        
        arch_headers = ["Architecture", "Queries", "Avg Latency (ms)", "Avg Cost/Query ($)", 
                       "Hallucination %", "Avg Confidence", "Cache Hit %", "Products/Query"]
        for col, h in enumerate(arch_headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(arch_headers))
        row += 1
        
        for arch, arch_stats in by_arch.items():
            lat = arch_stats.get("latency", {})
            c = arch_stats.get("cost", {})
            q = arch_stats.get("quality", {})
            g = arch_stats.get("graph", {})
            p = arch_stats.get("portfolio", {})
            
            values = [
                arch,
                arch_stats.get("total_queries", 0),
                lat.get("mean", 0),
                c.get("avg_cost_per_query", 0),
                q.get("hallucination_rate", 0) * 100,
                q.get("avg_confidence", 0),
                g.get("cache_hit_rate", 0) * 100,
                p.get("avg_products_retrieved", 0)
            ]
            
            formats = {3: self.decimal_format, 4: self.currency_format, 5: '0.00', 6: '0.00', 7: '0.00', 8: '0.00'}
            
            for col, val in enumerate(values, 1):
                ws.cell(row=row, column=col, value=val)
            self._apply_data_style(ws, row, len(arch_headers), formats)
            row += 1
        
        self._auto_width(ws)
    
    def _add_summary_row(self, ws, row: int, metric: str, value: float, threshold: float, unit: str, reverse: bool = False):
        """Add a row to the summary table with threshold comparison."""
        ws.cell(row=row, column=1, value=metric).font = self.normal_font
        ws.cell(row=row, column=1).border = self.thin_border
        
        cell_val = ws.cell(row=row, column=2, value=value)
        cell_val.border = self.thin_border
        if unit == "%":
            cell_val.number_format = '0.00'
        elif unit == "$":
            cell_val.number_format = self.currency_format
        elif unit == "ms":
            cell_val.number_format = self.decimal_format
        else:
            cell_val.number_format = self.decimal_format
        
        ws.cell(row=row, column=3, value=threshold).border = self.thin_border
        ws.cell(row=row, column=3).number_format = cell_val.number_format
        
        # Status
        if reverse:
            passed = value <= threshold
        else:
            passed = value <= threshold if threshold > 0 else True
        
        status_cell = ws.cell(row=row, column=4, value="PASS" if passed else "FAIL")
        status_cell.border = self.thin_border
        status_cell.font = Font(bold=True, color='006100' if passed else '9C0006')
        status_cell.fill = self.green_fill if passed else self.red_fill
        status_cell.alignment = Alignment(horizontal='center')
    
    # ==================== SHEET 2: ARCHITECTURE METRICS ====================
    def _create_architecture_metrics_sheet(self):
        """Create the Architecture Metrics sheet."""
        ws = self.wb.create_sheet("Architecture Metrics")
        
        by_arch = self.stats.get("by_architecture", {})
        
        row = 1
        ws.merge_cells('A1:J1')
        ws['A1'].value = "Architecture Metrics Comparison"
        ws['A1'].font = self.title_font
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        
        headers = [
            "Architecture", "Total Queries", 
            "Avg Latency (ms)", "Median Latency (ms)", "P95 Latency (ms)", "Max Latency (ms)",
            "Avg Prompt Tokens", "Avg Completion Tokens", "Avg Total Tokens",
            "Total Cost ($)", "Avg Cost/Query ($)"
        ]
        
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        row += 1
        
        for arch, arch_stats in by_arch.items():
            lat = arch_stats.get("latency", {})
            tok = arch_stats.get("tokens", {})
            cost = arch_stats.get("cost", {})
            
            values = [
                arch,
                arch_stats.get("total_queries", 0),
                lat.get("mean", 0), lat.get("median", 0), lat.get("p95", 0), lat.get("max", 0),
                tok.get("avg_prompt_tokens", 0), tok.get("avg_completion_tokens", 0), tok.get("avg_total_tokens", 0),
                cost.get("total_cost", 0), cost.get("avg_cost_per_query", 0)
            ]
            
            formats = {3: self.decimal_format, 4: self.decimal_format, 5: self.decimal_format, 6: self.decimal_format,
                      7: self.number_format, 8: self.number_format, 9: self.number_format,
                      10: self.currency_format, 11: self.currency_format}
            
            for col, val in enumerate(values, 1):
                ws.cell(row=row, column=col, value=val)
            self._apply_data_style(ws, row, len(headers), formats)
            row += 1
        
        self._auto_width(ws)
    
    # ==================== SHEET 3: QUERY PERFORMANCE ====================
    def _create_query_performance_sheet(self):
        """Create the Query Performance sheet."""
        ws = self.wb.create_sheet("Query Performance")
        
        by_arch = self.stats.get("by_architecture", {})
        
        row = 1
        ws.merge_cells('A1:H1')
        ws['A1'].value = "Query Performance Details"
        ws['A1'].font = self.title_font
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        
        headers = [
            "Architecture", "Query", "Response Time (ms)", "Total Tokens",
            "Prompt Tokens", "Completion Tokens", "LLM Calls", "Cost ($)"
        ]
        
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        row += 1
        
        # Get raw logs from stats if available, otherwise note
        ws.cell(row=row, column=1, value="Note: Individual query details available in Raw Results sheet").font = Font(italic=True, color='666666')
        
        # Add summary stats per architecture
        row += 2
        ws.cell(row=row, column=1, value="PERFORMANCE SUMMARY BY ARCHITECTURE").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        perf_headers = [
            "Architecture", "Count", "Mean (ms)", "Median (ms)", "Std Dev (ms)",
            "Min (ms)", "Max (ms)", "P95 (ms)", "P99 (ms)"
        ]
        for col, h in enumerate(perf_headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(perf_headers))
        row += 1
        
        for arch, arch_stats in by_arch.items():
            lat = arch_stats.get("latency", {})
            values = [
                arch, lat.get("count", 0), lat.get("mean", 0), lat.get("median", 0),
                lat.get("std", 0), lat.get("min", 0), lat.get("max", 0),
                lat.get("p95", 0), lat.get("p99", 0)
            ]
            formats = {3: self.decimal_format, 4: self.decimal_format, 5: self.decimal_format,
                      6: self.decimal_format, 7: self.decimal_format, 8: self.decimal_format, 9: self.decimal_format}
            for col, val in enumerate(values, 1):
                ws.cell(row=row, column=col, value=val)
            self._apply_data_style(ws, row, len(perf_headers), formats)
            row += 1
        
        self._auto_width(ws)
    
    # ==================== SHEET 4: KNOWLEDGE GRAPH STATS ====================
    def _create_knowledge_graph_stats_sheet(self):
        """Create the Knowledge Graph Stats sheet."""
        ws = self.wb.create_sheet("Knowledge Graph Stats")
        
        overall = self.stats.get("overall", {})
        by_arch = self.stats.get("by_architecture", {})
        
        row = 1
        ws.merge_cells('A1:H1')
        ws['A1'].value = "Knowledge Graph Statistics"
        ws['A1'].font = self.title_font
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        ws.cell(row=row, column=1, value="OVERALL GRAPH METRICS").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        graph = overall.get("graph", {})
        metrics = [
            ("Total Nodes in Graph", graph.get("total_nodes", 0)),
            ("Total Relationships in Graph", graph.get("total_relationships", 0)),
            ("Total Cypher Queries Executed", graph.get("total_cypher_queries", 0)),
            ("Total Graph Traversals", graph.get("total_traversals", 0)),
            ("Avg Traversals per Query", graph.get("avg_traversals_per_query", 0)),
            ("Avg Traversal Depth", graph.get("avg_traversal_depth", 0)),
            ("Max Traversal Depth", graph.get("max_traversal_depth", 0)),
            ("Cache Hits", graph.get("cache_hits", 0)),
            ("Cache Hit Rate", f"{graph.get('cache_hit_rate', 0)*100:.2f}%"),
            ("Knowledge Reused Count", graph.get("knowledge_reused_count", 0)),
            ("Knowledge Reuse Rate", f"{graph.get('knowledge_reuse_rate', 0)*100:.2f}%")
        ]
        
        for metric, value in metrics:
            ws.cell(row=row, column=1, value=metric).font = self.normal_font
            ws.cell(row=row, column=1).border = self.thin_border
            ws.cell(row=row, column=2, value=value).font = self.normal_font
            ws.cell(row=row, column=2).border = self.thin_border
            row += 1
        
        row += 1
        ws.cell(row=row, column=1, value="BY ARCHITECTURE").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        headers = ["Architecture", "Total Cypher Queries", "Total Traversals", 
                   "Avg Traversals/Query", "Avg Traversal Depth", "Max Traversal Depth",
                   "Cache Hits", "Cache Hit Rate", "Knowledge Reused", "Knowledge Reuse Rate"]
        
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        row += 1
        
        for arch, arch_stats in by_arch.items():
            g = arch_stats.get("graph", {})
            values = [
                arch, g.get("total_cypher_queries", 0), g.get("total_traversals", 0),
                g.get("avg_traversals_per_query", 0), g.get("avg_traversal_depth", 0),
                g.get("max_traversal_depth", 0), g.get("cache_hits", 0),
                f"{g.get('cache_hit_rate', 0)*100:.2f}%", g.get("knowledge_reused_count", 0),
                f"{g.get('knowledge_reuse_rate', 0)*100:.2f}%"
            ]
            formats = {4: self.decimal_format, 5: self.decimal_format, 6: self.decimal_format}
            for col, val in enumerate(values, 1):
                ws.cell(row=row, column=col, value=val)
            self._apply_data_style(ws, row, len(headers), formats)
            row += 1
        
        self._auto_width(ws)
    
    # ==================== SHEET 5: RETRIEVAL METRICS ====================
    def _create_retrieval_metrics_sheet(self):
        """Create the Retrieval Metrics sheet."""
        ws = self.wb.create_sheet("Retrieval Metrics")
        
        overall = self.stats.get("overall", {})
        by_arch = self.stats.get("by_architecture", {})
        
        row = 1
        ws.merge_cells('A1:F1')
        ws['A1'].value = "Retrieval Metrics"
        ws['A1'].font = self.title_font
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        
        headers = ["Architecture", "Total Queries", "Total Documents Retrieved",
                   "Avg Documents/Query", "Max Documents", "Min Documents",
                   "Avg Retrieval Accuracy", "Avg Context Reuse %"]
        
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        row += 1
        
        for arch, arch_stats in by_arch.items():
            ret = arch_stats.get("retrieval", {})
            qual = arch_stats.get("quality", {})
            values = [
                arch, arch_stats.get("total_queries", 0),
                ret.get("total_documents_retrieved", 0), ret.get("avg_documents_retrieved", 0),
                ret.get("max_documents_retrieved", 0), ret.get("min_documents_retrieved", 0),
                qual.get("avg_retrieval_accuracy", 0), qual.get("avg_context_reuse_pct", 0)
            ]
            formats = {4: self.decimal_format, 7: '0.00%', 8: '0.00%'}
            for col, val in enumerate(values, 1):
                ws.cell(row=row, column=col, value=val)
            self._apply_data_style(ws, row, len(headers), formats)
            row += 1
        
        self._auto_width(ws)
    
    # ==================== SHEET 6: LLM METRICS ====================
    def _create_llm_metrics_sheet(self):
        """Create the LLM Metrics sheet."""
        ws = self.wb.create_sheet("LLM Metrics")
        
        overall = self.stats.get("overall", {})
        by_arch = self.stats.get("by_architecture", {})
        
        row = 1
        ws.merge_cells('A1:H1')
        ws['A1'].value = "LLM Metrics"
        ws['A1'].font = self.title_font
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        ws.cell(row=row, column=1, value="OVERALL LLM METRICS").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        tok = overall.get("tokens", {})
        qual = overall.get("quality", {})
        
        metrics = [
            ("Total Prompt Tokens", tok.get("total_prompt_tokens", 0)),
            ("Total Completion Tokens", tok.get("total_completion_tokens", 0)),
            ("Total Tokens", tok.get("total_tokens", 0)),
            ("Avg Prompt Tokens/Query", tok.get("avg_prompt_tokens", 0)),
            ("Avg Completion Tokens/Query", tok.get("avg_completion_tokens", 0)),
            ("Avg Total Tokens/Query", tok.get("avg_total_tokens", 0)),
            ("Max Prompt Tokens", tok.get("max_prompt_tokens", 0)),
            ("Max Completion Tokens", tok.get("max_completion_tokens", 0)),
            ("Max Total Tokens", tok.get("max_total_tokens", 0)),
            ("Total LLM Calls", sum([a.get("llm_calls", 1) for a in by_arch.values()])),  # placeholder
            ("Hallucination Count", qual.get("hallucination_count", 0)),
            ("Hallucination Rate", f"{qual.get('hallucination_rate', 0)*100:.2f}%"),
            ("Avg Confidence", qual.get("avg_confidence", 0)),
            ("Min Confidence", qual.get("min_confidence", 0)),
            ("Max Confidence", qual.get("max_confidence", 0)),
            ("High Confidence Rate (≥80%)", f"{qual.get('high_confidence_rate', 0)*100:.2f}%")
        ]
        
        for metric, value in metrics:
            ws.cell(row=row, column=1, value=metric).font = self.normal_font
            ws.cell(row=row, column=1).border = self.thin_border
            ws.cell(row=row, column=2, value=value).font = self.normal_font
            ws.cell(row=row, column=2).border = self.thin_border
            row += 1
        
        row += 1
        ws.cell(row=row, column=1, value="BY ARCHITECTURE").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        headers = ["Architecture", "Total Queries", "Total Tokens", "Avg Tokens/Query",
                   "Total Prompt Tokens", "Total Completion Tokens",
                   "Hallucination Count", "Hallucination Rate", "Avg Confidence", "High Confidence Rate"]
        
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        row += 1
        
        for arch, arch_stats in by_arch.items():
            tok = arch_stats.get("tokens", {})
            qual = arch_stats.get("quality", {})
            values = [
                arch, arch_stats.get("total_queries", 0),
                tok.get("total_tokens", 0), tok.get("avg_total_tokens", 0),
                tok.get("total_prompt_tokens", 0), tok.get("total_completion_tokens", 0),
                qual.get("hallucination_count", 0), f"{qual.get('hallucination_rate', 0)*100:.2f}%",
                qual.get("avg_confidence", 0), f"{qual.get('high_confidence_rate', 0)*100:.2f}%"
            ]
            formats = {4: self.decimal_format, 9: '0.00'}
            for col, val in enumerate(values, 1):
                ws.cell(row=row, column=col, value=val)
            self._apply_data_style(ws, row, len(headers), formats)
            row += 1
        
        # Cost by model
        row += 1
        ws.cell(row=row, column=1, value="COST BY MODEL").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        # We'd need to track this separately, placeholder
        ws.cell(row=row, column=1, value="Model tracking requires model-specific logging").font = Font(italic=True)
        
        self._auto_width(ws)
    
    # ==================== SHEET 7: COST ANALYSIS ====================
    def _create_cost_analysis_sheet(self):
        """Create the Cost Analysis sheet."""
        ws = self.wb.create_sheet("Cost Analysis")
        
        overall = self.stats.get("overall", {})
        by_arch = self.stats.get("by_architecture", {})
        
        row = 1
        ws.merge_cells('A1:H1')
        ws['A1'].value = "Cost Analysis"
        ws['A1'].font = self.title_font
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        ws.cell(row=row, column=1, value="OVERALL COST METRICS").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        cost = overall.get("cost", {})
        metrics = [
            ("Total Cost ($)", cost.get("total_cost", 0), self.currency_format),
            ("Avg Cost per Query ($)", cost.get("avg_cost_per_query", 0), self.currency_format),
            ("Cost per 100 Queries ($)", cost.get("cost_per_100_queries", 0), self.currency_format),
            ("Cost per 1000 Queries ($)", cost.get("cost_per_1000_queries", 0), self.currency_format),
            ("Max Cost per Query ($)", cost.get("max_cost", 0), self.currency_format),
            ("Min Cost per Query ($)", cost.get("min_cost", 0), self.currency_format),
        ]
        
        for metric, value, fmt in metrics:
            ws.cell(row=row, column=1, value=metric).font = self.normal_font
            ws.cell(row=row, column=1).border = self.thin_border
            cell = ws.cell(row=row, column=2, value=value)
            cell.font = self.normal_font
            cell.border = self.thin_border
            cell.number_format = fmt
            row += 1
        
        row += 1
        ws.cell(row=row, column=1, value="COST BY ARCHITECTURE").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        headers = ["Architecture", "Total Cost ($)", "Avg Cost/Query ($)", "Cost/100 Queries ($)",
                   "Cost/1000 Queries ($)", "Max Cost ($)", "Min Cost ($)"]
        
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        row += 1
        
        for arch, arch_stats in by_arch.items():
            c = arch_stats.get("cost", {})
            values = [
                arch, c.get("total_cost", 0), c.get("avg_cost_per_query", 0),
                c.get("cost_per_100_queries", 0), c.get("cost_per_1000_queries", 0),
                c.get("max_cost", 0), c.get("min_cost", 0)
            ]
            formats = {2: self.currency_format, 3: self.currency_format, 4: self.currency_format,
                      5: self.currency_format, 6: self.currency_format, 7: self.currency_format}
            for col, val in enumerate(values, 1):
                ws.cell(row=row, column=col, value=val)
            self._apply_data_style(ws, row, len(headers), formats)
            row += 1
        
        # Cost thresholds
        row += 1
        ws.cell(row=row, column=1, value="COST THRESHOLDS").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        for name, threshold in config.cost_thresholds.items():
            ws.cell(row=row, column=1, value=name).font = self.normal_font
            ws.cell(row=row, column=1).border = self.thin_border
            cell = ws.cell(row=row, column=2, value=threshold)
            cell.font = self.normal_font
            cell.border = self.thin_border
            cell.number_format = self.currency_format
            row += 1
        
        self._auto_width(ws)
    
    # ==================== SHEET 8: CACHE STATISTICS ====================
    def _create_cache_statistics_sheet(self):
        """Create the Cache Statistics sheet."""
        ws = self.wb.create_sheet("Cache Statistics")
        
        overall = self.stats.get("overall", {})
        by_arch = self.stats.get("by_architecture", {})
        
        row = 1
        ws.merge_cells('A1:F1')
        ws['A1'].value = "Cache Statistics"
        ws['A1'].font = self.title_font
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        ws.cell(row=row, column=1, value="OVERALL CACHE METRICS").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        graph = overall.get("graph", {})
        metrics = [
            ("Total Cache Hits", graph.get("cache_hits", 0)),
            ("Total Queries", overall.get("total_queries", 0)),
            ("Cache Hit Rate", f"{graph.get('cache_hit_rate', 0)*100:.2f}%"),
            ("Knowledge Reused Count", graph.get("knowledge_reused_count", 0)),
            ("Knowledge Reuse Rate", f"{graph.get('knowledge_reuse_rate', 0)*100:.2f}%"),
        ]
        
        for metric, value in metrics:
            ws.cell(row=row, column=1, value=metric).font = self.normal_font
            ws.cell(row=row, column=1).border = self.thin_border
            ws.cell(row=row, column=2, value=value).font = self.normal_font
            ws.cell(row=row, column=2).border = self.thin_border
            row += 1
        
        row += 1
        ws.cell(row=row, column=1, value="BY ARCHITECTURE").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        headers = ["Architecture", "Total Queries", "Cache Hits", "Cache Hit Rate",
                   "Knowledge Reused", "Knowledge Reuse Rate"]
        
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        row += 1
        
        for arch, arch_stats in by_arch.items():
            g = arch_stats.get("graph", {})
            values = [
                arch, arch_stats.get("total_queries", 0),
                g.get("cache_hits", 0), f"{g.get('cache_hit_rate', 0)*100:.2f}%",
                g.get("knowledge_reused_count", 0), f"{g.get('knowledge_reuse_rate', 0)*100:.2f}%"
            ]
            for col, val in enumerate(values, 1):
                ws.cell(row=row, column=col, value=val)
            self._apply_data_style(ws, row, len(headers))
            row += 1
        
        self._auto_width(ws)
    
    # ==================== SHEET 9: REPEATED QUERIES ====================
    def _create_repeated_queries_sheet(self):
        """Create the Repeated Queries sheet."""
        ws = self.wb.create_sheet("Repeated Queries")
        
        row = 1
        ws.merge_cells('A1:F1')
        ws['A1'].value = "Repeated Queries Analysis"
        ws['A1'].font = self.title_font
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        ws.cell(row=row, column=1, value="This sheet analyzes repeated/similar queries for cache effectiveness.").font = Font(italic=True)
        
        row += 2
        ws.cell(row=row, column=1, value="Note: Requires query fingerprinting/hashing to detect repeated queries.").font = Font(italic=True)
        row += 1
        ws.cell(row=row, column=1, value="Implementation would track query embeddings or normalized query strings.").font = Font(italic=True)
        
        # Placeholder for future implementation
        row += 2
        headers = ["Query Pattern", "Count", "Architecture", "Avg First Response (ms)",
                   "Avg Cached Response (ms)", "Speedup Factor"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        
        self._auto_width(ws)
    
    # ==================== SHEET 10: GRAPH GROWTH ====================
    def _create_graph_growth_sheet(self):
        """Create the Graph Growth sheet."""
        ws = self.wb.create_sheet("Graph Growth")
        
        overall = self.stats.get("overall", {})
        by_arch = self.stats.get("by_architecture", {})
        trends = self.stats.get("trends", {})
        
        row = 1
        ws.merge_cells('A1:F1')
        ws['A1'].value = "Graph Growth & Trends"
        ws['A1'].font = self.title_font
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        ws.cell(row=row, column=1, value="CURRENT GRAPH STATE").font = Font(bold=True, size=12, color='2F5496')
        row += 1
        
        graph = overall.get("graph", {})
        metrics = [
            ("Total Nodes", graph.get("total_nodes", 0)),
            ("Total Relationships", graph.get("total_relationships", 0)),
            ("Avg Nodes per Query", graph.get("avg_nodes_per_query", 0)),
            ("Avg Relationships per Query", graph.get("avg_relationships_per_query", 0)),
        ]
        
        for metric, value in metrics:
            ws.cell(row=row, column=1, value=metric).font = self.normal_font
            ws.cell(row=row, column=1).border = self.thin_border
            ws.cell(row=row, column=2, value=value).font = self.normal_font
            ws.cell(row=row, column=2).border = self.thin_border
            row += 1
        
        # Query volume over time
        if trends.get("query_volume_over_time"):
            row += 1
            ws.cell(row=row, column=1, value="QUERY VOLUME OVER TIME").font = Font(bold=True, size=12, color='2F5496')
            row += 1
            
            headers = ["Hour", "Query Count"]
            for col, h in enumerate(headers, 1):
                ws.cell(row=row, column=col, value=h)
            self._apply_header_style(ws, row, len(headers))
            row += 1
            
            for hour, count in sorted(trends["query_volume_over_time"].items()):
                ws.cell(row=row, column=1, value=hour).font = self.normal_font
                ws.cell(row=row, column=1).border = self.thin_border
                ws.cell(row=row, column=2, value=count).font = self.normal_font
                ws.cell(row=row, column=2).border = self.thin_border
                row += 1
        
        # Rolling trends
        for trend_name in ["response_time_trend", "cost_trend", "token_trend"]:
            if trends.get(trend_name):
                row += 1
                ws.cell(row=row, column=1, value=trend_name.replace("_", " ").title()).font = Font(bold=True, size=12, color='2F5496')
                row += 1
                
                headers = ["Window Index", "Value"]
                for col, h in enumerate(headers, 1):
                    ws.cell(row=row, column=col, value=h)
                self._apply_header_style(ws, row, len(headers))
                row += 1
                
                for i, val in enumerate(trends[trend_name]):
                    ws.cell(row=row, column=1, value=i).font = self.normal_font
                    ws.cell(row=row, column=1).border = self.thin_border
                    ws.cell(row=row, column=2, value=val).font = self.normal_font
                    ws.cell(row=row, column=2).border = self.thin_border
                    row += 1
        
        self._auto_width(ws)
    
    # ==================== SHEET 11: FAILURE CASES ====================
    def _create_failure_cases_sheet(self):
        """Create the Failure Cases sheet."""
        ws = self.wb.create_sheet("Failure Cases")
        
        # Get failed queries from logs
        logs = []
        # This would need access to the logger - placeholder
        ws.cell(row=1, column=1, value="Failure Cases").font = self.title_font
        ws.merge_cells('A1:H1')
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        ws.cell(row=row, column=1, value="Failed queries would be listed here with error details.").font = Font(italic=True)
        
        row += 2
        headers = ["Timestamp", "Query", "Architecture", "Error", "Response Time (ms)", "Tokens Used"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        
        self._auto_width(ws)
    
    # ==================== SHEET 12: RAW RESULTS ====================
    def _create_raw_results_sheet(self):
        """Create the Raw Results sheet with all query data."""
        ws = self.wb.create_sheet("Raw Results")
        
        # We'd need the raw logs - placeholder
        ws.cell(row=1, column=1, value="Raw Query Results").font = self.title_font
        ws.merge_cells('A1:Z1')
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        ws.cell(row=row, column=1, value="Raw query logs are stored in JSONL format in the benchmark/output/raw_logs directory.").font = Font(italic=True)
        row += 1
        ws.cell(row=row, column=1, value="This sheet can be populated by importing the merged JSONL file.").font = Font(italic=True)
        
        # Add headers for reference
        row += 2
        headers = [
            "Timestamp", "Query", "Architecture", "Intent", "Query Type",
            "Response Time (ms)", "Total Tokens", "Prompt Tokens", "Completion Tokens",
            "LLM Calls", "Model", "Cost ($)",
            "Graph Nodes", "Graph Relationships", "Cypher Queries", "Graph Traversals",
            "Avg Traversal Depth", "Cache Hit", "Knowledge Reused",
            "Documents Retrieved", "Hallucination", "Confidence",
            "Retrieval Accuracy", "Context Reuse %",
            "Products Retrieved", "Competitors Found", "Recommendations",
            "Attributes Used", "Comparison Depth", "Graph Relationships Traversed",
            "Error", "Success"
        ]
        
        for col, h in enumerate(headers, 1):
            ws.cell(row=row, column=col, value=h)
        self._apply_header_style(ws, row, len(headers))
        
        self._auto_width(ws)
    
    # ==================== SHEET 13: CHARTS ====================
    def _create_charts_sheet(self):
        """Create the Charts sheet with embedded charts."""
        ws = self.wb.create_sheet("Charts")
        
        ws.cell(row=1, column=1, value="Benchmark Charts").font = self.title_font
        ws.merge_cells('A1:H1')
        ws['A1'].alignment = Alignment(horizontal='center')
        
        row = 3
        ws.cell(row=row, column=1, value="Charts are generated as separate image files in the charts directory.").font = Font(italic=True)
        row += 1
        ws.cell(row=row, column=1, value="They can be inserted here or viewed directly from the output/charts folder.").font = Font(italic=True)
        
        # List generated charts
        charts_dir = Path(config.charts_dir)
        if charts_dir.exists():
            row += 2
            ws.cell(row=row, column=1, value="Generated Charts:").font = Font(bold=True)
            row += 1
            for chart_file in sorted(charts_dir.glob("*.png")):
                ws.cell(row=row, column=1, value=chart_file.name).font = self.normal_font
                ws.cell(row=row, column=1).border = self.thin_border
                row += 1


def generate_excel_report(stats: Dict[str, Any], output_path: Optional[str] = None) -> str:
    """
    Generate the complete benchmark Excel report.
    
    Args:
        stats: Statistics dictionary from calculate_statistics()
        output_path: Optional custom output path
        
    Returns:
        Path to generated Excel file
    """
    generator = ExcelGenerator(stats, output_path)
    return generator.generate()


def create_summary_dataframe(stats: Dict[str, Any]) -> pd.DataFrame:
    """Create a summary DataFrame for quick analysis."""
    overall = stats.get("overall", {})
    by_arch = stats.get("by_architecture", {})
    
    rows = []
    # Overall
    lat = overall.get("latency", {})
    tok = overall.get("tokens", {})
    cost = overall.get("cost", {})
    qual = overall.get("quality", {})
    graph = overall.get("graph", {})
    port = overall.get("portfolio", {})
    
    rows.append({
        "Architecture": "OVERALL",
        "Queries": overall.get("total_queries", 0),
        "Avg_Latency_ms": lat.get("mean", 0),
        "P95_Latency_ms": lat.get("p95", 0),
        "Avg_Tokens": tok.get("avg_total_tokens", 0),
        "Total_Cost": cost.get("total_cost", 0),
        "Avg_Cost": cost.get("avg_cost_per_query", 0),
        "Hallucination_Rate": qual.get("hallucination_rate", 0),
        "Avg_Confidence": qual.get("avg_confidence", 0),
        "Cache_Hit_Rate": graph.get("cache_hit_rate", 0),
        "Knowledge_Reuse_Rate": graph.get("knowledge_reuse_rate", 0),
        "Products_per_Query": port.get("avg_products_retrieved", 0),
        "Competitors_per_Query": port.get("avg_competitors_found", 0)
    })
    
    # By architecture
    for arch, arch_stats in by_arch.items():
        lat = arch_stats.get("latency", {})
        tok = arch_stats.get("tokens", {})
        cost = arch_stats.get("cost", {})
        qual = arch_stats.get("quality", {})
        graph = arch_stats.get("graph", {})
        port = arch_stats.get("portfolio", {})
        
        rows.append({
            "Architecture": arch,
            "Queries": arch_stats.get("total_queries", 0),
            "Avg_Latency_ms": lat.get("mean", 0),
            "P95_Latency_ms": lat.get("p95", 0),
            "Avg_Tokens": tok.get("avg_total_tokens", 0),
            "Total_Cost": cost.get("total_cost", 0),
            "Avg_Cost": cost.get("avg_cost_per_query", 0),
            "Hallucination_Rate": qual.get("hallucination_rate", 0),
            "Avg_Confidence": qual.get("avg_confidence", 0),
            "Cache_Hit_Rate": graph.get("cache_hit_rate", 0),
            "Knowledge_Reuse_Rate": graph.get("knowledge_reuse_rate", 0),
            "Products_per_Query": port.get("avg_products_retrieved", 0),
            "Competitors_per_Query": port.get("avg_competitors_found", 0)
        })
    
    return pd.DataFrame(rows)