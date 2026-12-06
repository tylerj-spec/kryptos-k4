#!/usr/bin/env python3
"""R134 evaluation (PREREGISTRATION section 7). Reads only the frozen target output and the frozen gate; writes a
deterministic EVALUATION.json. Usage: python3 -I r134/evaluate134.py r134/eval/EVALUATION.json"""
import hashlib
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AGG = "r134/k4/AGGREGATES.json"
FREEZE = "r134/k4/FROZEN.sha256"
GATE = "r134/holdout/GATE.json"


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


def hit_kind(w):
    return "EXACT" if w["count"] == 24 else "DROP"


def main():
    out = Path(sys.argv[1])
    listed = {}
    for line in (ROOT / FREEZE).read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        need(sha_file(ROOT / name) == digest, f"freeze mismatch for {name}")
        listed[name] = digest
    need(AGG in listed, "aggregates not frozen")
    agg = json.loads((ROOT / AGG).read_text())
    gate = json.loads((ROOT / GATE).read_text())
    need(gate["gate_verdict"] == "GO" and gate["status"] == "COMPLETE", "gate was not a complete GO")

    k4 = agg["k4"]
    hits = {"EXACT": [w for w in k4["windows"] if hit_kind(w) == "EXACT"],
            "DROP": [w for w in k4["windows"] if hit_kind(w) == "DROP"],
            "RUN1": [h for h in k4["run_hits"] if h["run"] == "run1"],
            "RUN2": [h for h in k4["run_hits"] if h["run"] == "run2"]}
    rc = agg["reference_recheck"]
    n_dis = len(rc["list_disagreements"]) + rc["n_count_disagreements"]
    stop1 = n_dis > 0
    stop3 = any(hits.values())
    scans = agg["null"]["scans"]
    null_max = [s["max_window"] for s in scans]
    res = {"round": "R134", "corpus_sha256": agg["corpus_sha256"], "documents": agg["documents"],
           "letters": agg["letters"], "k4_patterns": len(agg["k4_patterns"]),
           "k4_hit_counts": {k: len(v) for k, v in hits.items()},
           "k4_hits": hits,
           "k4_max_window": k4["max_window"], "k4_window_histogram": k4["hist"],
           "null": {"n": agg["null"]["n"], "max_window_median": statistics.median(null_max),
                    "max_window_max": max(null_max), "max_window_values": null_max,
                    "shuffles_with_window_hits": sum(s["n_windows"] > 0 for s in scans),
                    "shuffles_with_run_hits": sum(s["n_run_hits"] > 0 for s in scans),
                    "total_run_hits": sum(s["n_run_hits"] for s in scans)},
           "reference_recheck": {"list_disagreements": rc["list_disagreements"],
                                 "sampled_window_counts": rc["sampled_window_counts"],
                                 "count_disagreements": rc["n_count_disagreements"]},
           "stop_condition_1_disagreement": stop1, "stop_condition_3_possible_plaintext": stop3}
    if stop1:
        res["verdict"] = "NO_VERDICT: implementations disagree on K4 (stop condition 1)"
    elif stop3:
        res["verdict"] = ("SURVIVORS: K4 has an EXACT, DROP, RUN1 or RUN2 hit in the pinned corpus (stop condition 3); "
                          "report the hit records to Tyler and the independent reviewer; decrypt and submit nothing")
    else:
        res["verdict"] = ("EXCLUDED: no 97-letter window of the 24 pinned named documents, forward or backward, "
                          "under any of the 24 conventions, supplies 23 or more of the 24 implied key letters; no 13-letter "
                          "span supplies 12 or more of run 1's and no 11-letter span supplies 10 or more of run 2's")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(res["verdict"])


if __name__ == "__main__":
    main()
