"""Result type for explicit success/failure without exceptions in domain contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class DomainError:
    """Structured domain or infrastructure error."""

    code: str
    message: str
    details: dict[str, str] | None = None


@dataclass(frozen=True, slots=True)
class Result(Generic[T]):
    """Discriminated success or failure container."""

    value: T | None = None
    error: DomainError | None = None

    @property
    def is_ok(self) -> bool:
        return self.error is None

    @property
    def is_err(self) -> bool:
        return self.error is not None

    @classmethod
    def ok(cls, value: T) -> Result[T]:
        return cls(value=value)

    @classmethod
    def err(cls, error: DomainError) -> Result[T]:
        return cls(error=error)
