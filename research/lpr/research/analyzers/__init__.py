"""Pluggable research analyzers — M2 framework, M3 answers."""

from lpr.research.analyzers.bounce_rate_analyzer import BounceRateAnalyzer
from lpr.research.analyzers.registry import AnalyzerRegistry

__all__ = ["AnalyzerRegistry", "BounceRateAnalyzer"]
