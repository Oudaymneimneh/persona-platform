"""
Token Usage and Cost Tracking System

Monitors token usage and estimates costs across the extraction pipeline
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)

# Cost per 1M tokens (as of October 2024)
COST_PER_MILLION = {
    # Claude models
    "claude-3-5-sonnet-20241022": {
        "input": 3.00,   # $3 per 1M input tokens
        "output": 15.00  # $15 per 1M output tokens
    },
    "claude-3-opus": {
        "input": 15.00,
        "output": 75.00
    },
    "claude-3-haiku": {
        "input": 0.25,
        "output": 1.25
    },
    
    # Embedding models (sentence-transformers - FREE locally!)
    "all-mpnet-base-v2": {
        "input": 0.00,   # FREE - runs locally
        "output": 0.00
    },
    
    # spaCy NER (FREE - runs locally!)
    "en_core_web_trf": {
        "input": 0.00,   # FREE - runs locally
        "output": 0.00
    }
}

@dataclass
class TokenUsage:
    """Track token usage for a single operation."""
    operation: str              # "ner_extraction", "semantic_search", "llm_validation"
    model: str                  # "claude-3-5-sonnet-20241022"
    input_tokens: int           # Tokens sent to model
    output_tokens: int          # Tokens received from model
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def total_tokens(self) -> int:
        """Total tokens used."""
        return self.input_tokens + self.output_tokens
    
    @property
    def cost(self) -> float:
        """Calculate cost in USD."""
        if self.model not in COST_PER_MILLION:
            logger.warning(f"Unknown model: {self.model}, cost estimate unavailable")
            return 0.0
        
        pricing = COST_PER_MILLION[self.model]
        input_cost = (self.input_tokens / 1_000_000) * pricing["input"]
        output_cost = (self.output_tokens / 1_000_000) * pricing["output"]
        return input_cost + output_cost
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "operation": self.operation,
            "model": self.model,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "cost_usd": self.cost,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }

class TokenTracker:
    """
    Track token usage and costs across the extraction pipeline.
    
    Usage:
        tracker = TokenTracker()
        
        # Track an operation
        tracker.track(
            operation="llm_validation",
            model="claude-3-5-sonnet-20241022",
            input_tokens=1500,
            output_tokens=200
        )
        
        # Get statistics
        stats = tracker.get_statistics()
        print(f"Total cost: ${stats['total_cost']:.4f}")
        
        # Save report
        tracker.save_report("output/token_usage.json")
    """
    
    def __init__(self):
        self.usages: list[TokenUsage] = []
        self.session_start = datetime.now()
        logger.info("TokenTracker initialized")
    
    def track(
        self,
        operation: str,
        model: str,
        input_tokens: int,
        output_tokens: int = 0,
        metadata: Optional[Dict[str, Any]] = None
    ) -> TokenUsage:
        """
        Track token usage for an operation.
        
        Args:
            operation: Name of operation (e.g., "llm_validation")
            model: Model name (e.g., "claude-3-5-sonnet-20241022")
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            metadata: Additional metadata
            
        Returns:
            TokenUsage object
        """
        usage = TokenUsage(
            operation=operation,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            metadata=metadata or {}
        )
        
        self.usages.append(usage)
        
        logger.info(
            f"Tracked: {operation} | {model} | "
            f"{input_tokens:,} in + {output_tokens:,} out = "
            f"{usage.total_tokens:,} total | ${usage.cost:.6f}"
        )
        
        return usage
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive statistics on token usage.
        
        Returns:
            Dictionary with statistics
        """
        if not self.usages:
            return {
                "total_operations": 0,
                "total_tokens": 0,
                "total_cost": 0.0
            }
        
        total_input = sum(u.input_tokens for u in self.usages)
        total_output = sum(u.output_tokens for u in self.usages)
        total_cost = sum(u.cost for u in self.usages)
        
        # Group by operation
        by_operation = {}
        for usage in self.usages:
            if usage.operation not in by_operation:
                by_operation[usage.operation] = {
                    "count": 0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "cost": 0.0
                }
            by_operation[usage.operation]["count"] += 1
            by_operation[usage.operation]["input_tokens"] += usage.input_tokens
            by_operation[usage.operation]["output_tokens"] += usage.output_tokens
            by_operation[usage.operation]["cost"] += usage.cost
        
        # Group by model
        by_model = {}
        for usage in self.usages:
            if usage.model not in by_model:
                by_model[usage.model] = {
                    "count": 0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "cost": 0.0
                }
            by_model[usage.model]["count"] += 1
            by_model[usage.model]["input_tokens"] += usage.input_tokens
            by_model[usage.model]["output_tokens"] += usage.output_tokens
            by_model[usage.model]["cost"] += usage.cost
        
        return {
            "session_start": self.session_start.isoformat(),
            "total_operations": len(self.usages),
            "total_input_tokens": total_input,
            "total_output_tokens": total_output,
            "total_tokens": total_input + total_output,
            "total_cost_usd": total_cost,
            "by_operation": by_operation,
            "by_model": by_model,
            "average_cost_per_operation": total_cost / len(self.usages) if self.usages else 0
        }
    
    def print_report(self):
        """Print a formatted report of token usage."""
        stats = self.get_statistics()
        
        print("\n" + "="*70)
        print("                    TOKEN USAGE REPORT")
        print("="*70)
        print(f"Session start: {stats['session_start']}")
        print(f"Total operations: {stats['total_operations']:,}")
        print(f"\nToken Usage:")
        print(f"  Input tokens:  {stats['total_input_tokens']:,}")
        print(f"  Output tokens: {stats['total_output_tokens']:,}")
        print(f"  Total tokens:  {stats['total_tokens']:,}")
        print(f"\nCost:")
        print(f"  Total: ${stats['total_cost_usd']:.4f}")
        print(f"  Avg per operation: ${stats['average_cost_per_operation']:.6f}")
        
        print(f"\nBy Operation:")
        for op, data in stats['by_operation'].items():
            print(f"  {op}:")
            print(f"    Count: {data['count']:,}")
            print(f"    Tokens: {data['input_tokens'] + data['output_tokens']:,}")
            print(f"    Cost: ${data['cost']:.4f}")
        
        print(f"\nBy Model:")
        for model, data in stats['by_model'].items():
            print(f"  {model}:")
            print(f"    Count: {data['count']:,}")
            print(f"    Tokens: {data['input_tokens'] + data['output_tokens']:,}")
            print(f"    Cost: ${data['cost']:.4f}")
        
        print("="*70 + "\n")
    
    def save_report(self, filepath: Path):
        """
        Save detailed report to JSON file.
        
        Args:
            filepath: Path to save report
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        report = {
            "statistics": self.get_statistics(),
            "detailed_usage": [u.to_dict() for u in self.usages]
        }
        
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Token usage report saved to {filepath}")
        print(f"✅ Report saved: {filepath}")

# Global tracker instance
_global_tracker = None

def get_tracker() -> TokenTracker:
    """Get or create global token tracker."""
    global _global_tracker
    if _global_tracker is None:
        _global_tracker = TokenTracker()
    return _global_tracker

def track_tokens(
    operation: str,
    model: str,
    input_tokens: int,
    output_tokens: int = 0,
    metadata: Optional[Dict[str, Any]] = None
) -> TokenUsage:
    """Convenience function to track tokens using global tracker."""
    return get_tracker().track(operation, model, input_tokens, output_tokens, metadata)





