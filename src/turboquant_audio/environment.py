"""Software environment metadata for reproducible benchmark manifests."""

from __future__ import annotations

import platform
import sys
from typing import Any

import numpy as np


def collect_environment() -> dict[str, Any]:
    """Return stable software metadata relevant to benchmark reproducibility."""
    return {
        "python": {
            "version": platform.python_version(),
            "implementation": sys.implementation.name,
        },
        "numpy": {
            "version": np.__version__,
        },
        "platform": {
            "platform": platform.platform(),
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        },
    }
