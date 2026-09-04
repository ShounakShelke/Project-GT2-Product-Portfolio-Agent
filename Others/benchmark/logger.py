"""
Logger module for the GT2 Benchmark Framework.
Handles raw JSON logging of all query execution data.
"""

import json
import os
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import threading

from benchmark.config import config


class BenchmarkLogger:
    """
    Thread-safe logger for benchmark data.
    Stores raw JSON logs for each query execution.
    """
    
    def __init__(self, log_dir: Optional[str] = None):
        self.log_dir = Path(log_dir or config.raw_logs_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._session_id = str(uuid.uuid4())[:8]
        self._log_file = self.log_dir / f"benchmark_{self._session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
        self._current_logs: List[Dict] = []
        self._max_logs = config.max_raw_logs
    
    def log_query(self, query_data: Dict[str, Any]) -> str:
        """
        Log a single query execution.
        
        Args:
            query_data: Dictionary containing all query metrics
            
        Returns:
            Log entry ID
        """
        # Add metadata
        log_entry = {
            "log_id": str(uuid.uuid4()),
            "session_id": self._session_id,
            "timestamp": datetime.now().isoformat(),
            **query_data
        }
        
        # Validate required fields
        required_fields = [
            "query", "architecture", "response_time_ms",
            "total_tokens", "prompt_tokens", "completion_tokens",
            "llm_calls", "cost"
        ]
        for field in required_fields:
            if field not in log_entry:
                log_entry[field] = None
        
        # Thread-safe append
        with self._lock:
            self._current_logs.append(log_entry)
            
            # Write to file immediately (JSONL format)
            with open(self._log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
            
            # Rotate if too many logs
            if len(self._current_logs) >= self._max_logs:
                self._rotate_logs()
        
        return log_entry["log_id"]
    
    def log_batch(self, queries: List[Dict[str, Any]]) -> List[str]:
        """Log multiple queries at once."""
        log_ids = []
        for query in queries:
            log_ids.append(self.log_query(query))
        return log_ids
    
    def get_logs(self, limit: Optional[int] = None) -> List[Dict]:
        """Get logs from current session."""
        with self._lock:
            if limit:
                return self._current_logs[-limit:]
            return self._current_logs.copy()
    
    def get_logs_from_file(self, filepath: str, limit: Optional[int] = None) -> List[Dict]:
        """Load logs from a JSONL file."""
        logs = []
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    logs.append(json.loads(line))
                    if limit and len(logs) >= limit:
                        break
        return logs
    
    def get_all_log_files(self) -> List[Path]:
        """Get all log files in the log directory."""
        return sorted(self.log_dir.glob("benchmark_*.jsonl"))
    
    def merge_logs(self, output_file: Optional[str] = None) -> str:
        """Merge all log files into a single file."""
        all_logs = []
        for log_file in self.get_all_log_files():
            all_logs.extend(self.get_logs_from_file(str(log_file)))
        
        if output_file is None:
            output_file = self.log_dir / f"merged_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            for log in all_logs:
                f.write(json.dumps(log, ensure_ascii=False) + '\n')
        
        return str(output_file)
    
    def _rotate_logs(self):
        """Rotate logs when max is reached."""
        # Keep only recent logs in memory
        self._current_logs = self._current_logs[-self._max_logs // 2:]
    
    def clear_session_logs(self):
        """Clear current session logs from memory."""
        with self._lock:
            self._current_logs.clear()
    
    @property
    def session_id(self) -> str:
        return self._session_id
    
    @property
    def current_log_file(self) -> str:
        return str(self._log_file)


class QueryRecordBuilder:
    """
    Helper class to build query records with all required fields.
    Ensures consistent data structure across the framework.
    """
    
    @staticmethod
    def create_record(
        query: str,
        architecture: str,
        response_time_ms: float,
        total_tokens: int,
        prompt_tokens: int,
        completion_tokens: int,
        llm_calls: int,
        cost: float,
        model: str = "gpt-4-turbo",
        
        # Graph metrics
        graph_nodes: int = 0,
        graph_relationships: int = 0,
        cypher_queries: int = 0,
        graph_traversals: int = 0,
        avg_traversal_depth: float = 0.0,
        
        # Cache metrics
        cache_hit: bool = False,
        knowledge_reused: bool = False,
        
        # Retrieval metrics
        documents_retrieved: int = 0,
        
        # Quality metrics
        hallucination: bool = False,
        confidence: float = 0.0,
        retrieval_accuracy: float = 0.0,
        context_reuse_pct: float = 0.0,
        
        # Portfolio metrics
        products_retrieved: int = 0,
        competitors_found: int = 0,
        recommendations_generated: int = 0,
        product_attributes_used: int = 0,
        comparison_depth: int = 0,
        graph_relationships_traversed: int = 0,
        
        # Additional metadata
        intent: str = "",
        query_type: str = "",
        error: str = "",
        metadata: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Create a standardized query record."""
        
        record = {
            "query": query,
            "architecture": architecture,
            "response_time_ms": response_time_ms,
            "total_tokens": total_tokens,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "llm_calls": llm_calls,
            "model": model,
            "cost": cost,
            
            # Graph metrics
            "graph_nodes": graph_nodes,
            "graph_relationships": graph_relationships,
            "cypher_queries": cypher_queries,
            "graph_traversals": graph_traversals,
            "avg_traversal_depth": avg_traversal_depth,
            
            # Cache metrics
            "cache_hit": cache_hit,
            "knowledge_reused": knowledge_reused,
            
            # Retrieval metrics
            "documents_retrieved": documents_retrieved,
            
            # Quality metrics
            "hallucination": hallucination,
            "confidence": confidence,
            "retrieval_accuracy": retrieval_accuracy,
            "context_reuse_pct": context_reuse_pct,
            
            # Portfolio metrics
            "products_retrieved": products_retrieved,
            "competitors_found": competitors_found,
            "recommendations_generated": recommendations_generated,
            "product_attributes_used": product_attributes_used,
            "comparison_depth": comparison_depth,
            "graph_relationships_traversed": graph_relationships_traversed,
            
            # Additional
            "intent": intent,
            "query_type": query_type,
            "error": error,
            "metadata": metadata or {}
        }
        
        return record


# Convenience function for quick logging
def quick_log(query: str, architecture: str, response_time_ms: float,
              total_tokens: int, prompt_tokens: int, completion_tokens: int,
              llm_calls: int, cost: float, **kwargs) -> str:
    """Quick logging function for simple use cases."""
    logger = BenchmarkLogger()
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
    return logger.log_query(record)