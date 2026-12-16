"""Exceptions raised by Curfew.

Every error the package raises on purpose derives from ``CurfewError``, so callers can
catch the whole family with one clause and let programming errors propagate.
"""

from __future__ import annotations


class CurfewError(Exception):
    """Base class for every error Curfew raises on purpose."""


class UsageError(CurfewError):
    """The command line or an argument is invalid."""


class UnsupportedPlatformError(CurfewError):
    """The operating system is not one Curfew knows how to shut down."""


class CommandError(CurfewError):
    """The operating system's shutdown command is missing, failed or timed out."""
