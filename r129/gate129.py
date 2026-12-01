#!/usr/bin/env python3
"""R129 gate (PREREGISTRATION section 3): re-solve R127's frozen null item 1 with R127's seeds and require T, the top
cell and every cell's picked plaintext and score to equal the frozen r127/k4/CANDIDATES.json. Reads R127's frozen null
input only. Usage: python3 -I r129/gate129.py OUT.json"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r124")]
import common129 as K  # noqa: E402
import s123 as X  # noqa: E402


def main():
    out = Path(sys.argv[1])
    K.need(not out.exists(), "output exists; no overwrite or retry")
    K.verify_manifest("r129/PROTOCOL.sha256")
    src = K.verify_manifest("r129/SOURCE.sha256")
    ct = K.r127_shuffles()[1]
    frozen = json.loads((ROOT / "r127/k4/CANDIDATES.json").read_text())["items"][1]
    K.need(frozen["item"] == 1 and frozen["ct"] == ct, "R127 item 1 does not match its INPUTS row")
    X.load()
    t0 = time.time()
    o = X.full_search(ct, 1270402 * 1000 + 1, 1270403 * 1000 + 1)
    def same(a, b):
        if a["pick"] != b["pick"] or a["score"] != b["score"]:
            return False
        return a["pick"] is None or a["srch" + a["pick"]]["plaintext"] == b["srch" + b["pick"]]["plaintext"]

    cells_equal = all(same(a, b) for a, b in zip(o["cells"], frozen["cells"]))
    checks = {"T_equal": o["T"] == frozen["T"], "top_cell_equal": o["top_cell"] == frozen["top_cell"],
              "all_cells_equal": cells_equal and len(o["cells"]) == len(frozen["cells"]) == 20}
    rep = {"round": "R129", "status": "COMPLETE", "checks": checks, "T": o["T"], "T_frozen": frozen["T"],
           "gate_verdict": "GO" if all(checks.values()) else "NO-GO", "wall_s": round(time.time() - t0, 2),
           "source_sha256": {k.split("/")[-1]: v for k, v in src.items()}}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: v for k, v in rep.items() if k != "source_sha256"}))


if __name__ == "__main__":
    main()
