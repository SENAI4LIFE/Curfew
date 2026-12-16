"""Curfew - schedule or cancel the shutdown of this computer after a chosen delay.

The public surface is intentionally small; import the submodules directly for anything lower
level.
"""

from __future__ import annotations

__version__ = "0.1.0"

from .errors import CurfewError

__all__ = ["__version__", "CurfewError"]
