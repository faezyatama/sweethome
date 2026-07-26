"""Core primitives shared across all layers (no domain trading logic)."""

from lpr.core.errors import ErrorCode
from lpr.core.result import DomainError, Result

__all__ = ["DomainError", "ErrorCode", "Result"]
