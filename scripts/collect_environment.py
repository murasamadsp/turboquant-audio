#!/usr/bin/env python3
"""Print software metadata used for benchmark reproducibility."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from turboquant_audio.environment import collect_environment


def main() -> int:
    print(json.dumps(collect_environment(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
