#!/usr/bin/env python3
"""R130 target under Amendment 1 (r130/audit/AMENDMENT_1.md, section 3). Runs the frozen r130/run_target130.py
unchanged except for its prerequisites check, which here requires the Amendment 1 gate (r130/holdout/A1/) instead of
the original gate, whose path the frozen script fixes. The K4 cells, the 10,000 shuffles (seed 1300400), the reference
re-check of the first 100 and the output are the frozen code.
Usage: python3 -I r130/run_target130_a1.py --out-dir r130/k4"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_target130 as T  # noqa: E402

ROOT = T.ROOT
GATE = "r130/holdout/A1/GATE.json"
GATE_LOG = "r130/holdout/A1/GATE_RESOURCE_LOG.json"
GATE_FREEZE = "r130/holdout/A1/GATE_FROZEN.sha256"
MANIFESTS = ("r130/PROTOCOL.sha256", "r130/AMENDMENT_1.sha256", "r130/SOURCE.sha256", "r130/SOURCE_A1.sha256")


def prerequisites():
    need = T.need
    qa = json.loads((HERE / "QA_MANIFEST.json").read_text())
    need(qa.get("gate_verdict") == "GO" and qa.get("mode") == "crib_assisted", "QA manifest does not say GO")
    need(qa.get("synthetic_gate_path") == GATE, "QA manifest does not point at the Amendment 1 gate")
    need(qa.get("preregistration_sha256") == T.sha_file(HERE / "PREREGISTRATION.md"), "preregistration hash mismatch")
    source = {}
    for m in MANIFESTS:
        entries = T.verify_manifest(m)
        if "SOURCE" in m:
            source.update(entries)
    gate = json.loads((ROOT / GATE).read_text())
    need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    need(gate.get("amendment") == "r130/audit/AMENDMENT_1.md" and gate.get("seed") == 1300902, "not the A1 gate")
    need(all(source.get(f"r130/{f}") == h for f, h in gate["source_sha256"].items()), "gate covers other source")
    need(json.loads((ROOT / GATE_LOG).read_text())["status"] == "COMPLETE", "gate run was not COMPLETE")
    frozen = T.verify_manifest(GATE_FREEZE)
    need({GATE, GATE_LOG, *MANIFESTS} <= set(frozen), "incomplete gate freeze")
    for rel in (GATE, GATE_LOG, GATE_FREEZE, *MANIFESTS, "r130/QA_MANIFEST.json"):
        T.committed(rel)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


if __name__ == "__main__":
    T.GATE, T.GATE_LOG, T.GATE_FREEZE = GATE, GATE_LOG, GATE_FREEZE
    T.prerequisites = prerequisites
    T.main()
