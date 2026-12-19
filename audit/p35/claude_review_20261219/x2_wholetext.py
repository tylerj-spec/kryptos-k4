#!/usr/bin/env python3
"""Apply the already-committed rule W (T_BLOCK in evaluate35.py) to every confident O3 answer in P38-ext x2's merged
answers.json. Reads no truth file (x2's truth is unrevealed) and no K4 data.
  python3 -I audit/p35/claude_review_20261219/x2_wholetext.py LM6.bin
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit/p33/solver"))
import evaluate35 as E  # noqa: E402
import lm33 as L  # noqa: E402
import wholetext as W  # noqa: E402

lm = L.LM6(sys.argv[1])
d = ROOT / "audit/p38/external/x2"
ct = {x["id"]: x["ciphertext"] for x in json.loads((d / "challenges.json").read_text())["challenges"]}
for a in json.loads((d / "answers.json").read_text())["answers"]:
    if a["family"] == "O3" and a["confidence"] >= E.C_STAR:
        c = a["claim"]
        ok = E.forward_o3(a["plaintext"], c["alphabet"], c["mode"], c["lag"], c["primer"]) == ct[a["id"]]
        print(json.dumps({"id": a["id"], "confidence": a["confidence"], "lag": c["lag"], "witness_97": ok,
                          **W.verdict(lm, a["plaintext"], c["lag"], E.T_BLOCK, E.T_TEXT)}))
