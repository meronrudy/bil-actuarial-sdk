from __future__ import annotations


class BilActuarialError(Exception):
    """Base exception for domain and CLI failures."""


class ConfigError(BilActuarialError):
    """Raised when a config file cannot be parsed or is semantically invalid."""


class ValidationError(BilActuarialError):
    """Raised when an artifact or repository invariant is violated."""
