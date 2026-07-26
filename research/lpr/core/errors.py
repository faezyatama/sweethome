"""Stable error codes for configuration and infrastructure (M0)."""

from enum import StrEnum


class ErrorCode(StrEnum):
    """Machine-readable error codes surfaced to CLI and logs."""

    CONFIG_INVALID_YAML = "CONFIG_INVALID_YAML"
    CONFIG_VALIDATION_ERROR = "CONFIG_VALIDATION_ERROR"
    CONFIG_MISSING_FIELD = "CONFIG_MISSING_FIELD"
    CONFIG_FILE_NOT_FOUND = "CONFIG_FILE_NOT_FOUND"
