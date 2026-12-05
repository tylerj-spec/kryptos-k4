#!/usr/bin/env python3
"""R130 evaluation under Amendment 1 (r130/audit/AMENDMENT_1.md, section 3). Runs the frozen r130/evaluate130.py
unchanged except that its gate path points at the Amendment 1 gate (r130/holdout/A1/GATE.json).
Usage: python3 -I r130/evaluate130_a1.py r130/eval/EVALUATION.json"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate130 as E  # noqa: E402

if __name__ == "__main__":
    E.GATE = "r130/holdout/A1/GATE.json"
    E.main()
