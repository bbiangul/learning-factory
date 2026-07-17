"""Hardware-aware bootstrap: detect the box, pick a model that fits, configure it.

Public surface used by `scripts/setup.py` and the test suite.
"""
from __future__ import annotations

from .detect import SUPPORTED_OS, detect_platform, format_report
from .registry import (
    MODELS,
    compatible_models,
    format_model_table,
    get_model,
    recommended_model,
)

__all__ = [
    "SUPPORTED_OS",
    "detect_platform",
    "format_report",
    "MODELS",
    "compatible_models",
    "format_model_table",
    "get_model",
    "recommended_model",
]
