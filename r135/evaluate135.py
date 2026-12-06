#!/usr/bin/env python3
"""R135 evaluation (PREREGISTRATION section 7). Reads only the frozen target output and the frozen gate; writes a
deterministic EVALUATION.json. Decides nothing beyond the registered rules; deciphers nothing.
  * decided arms: PA EXACT, PA DROP, CA EXACT (CA EXACT becomes undecided if its expectation conditional on K4's
    ciphertext letter groups at the 24 positions exceeds 0.01);
  * EXCLUDED if every decided arm has 0 hits and the reference agrees; stop condition 3 on a decided-arm hit;
    stop condition 1 on any disagreement;
  * CA DROP, min V and min V1: descriptive, against the 20 shuffles and R40's and R42's min V of 6 and 5.
Usage: python3 -I r135/evaluate135.py r135/eval/EVALUATION.json"""
import hashlib
import json
import statistics
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import power135 as PW  # noqa: E402  (the registered chance formulas)

AGG = "r135/k4/AGGREGATES.json"
FREEZE = "r135/k4/FROZEN.sha256"
GATE = "r135/holdout/GATE.json"
GATE_FREEZE = "r135/holdout/GATE_FROZEN.sha256"
DECIDED_MAX = 0.01
SETTINGS_PER_MODE = 1_890_025_592
ARMS = (("PA", "EXACT"), ("PA", "DROP"), ("CA", "EXACT"), ("CA", "DROP"))


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


def verify(rel):
    listed = {}
    for line in (ROOT / rel).read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        need(sha_file(ROOT / name) == digest, f"freeze mismatch for {name}")
        listed[name] = digest
    return listed


def registered_per_setting():
    """The per-setting chance probabilities of PREREGISTRATION section 3 (r135/power135.py's formulas)."""
    words = PW.WORDS
    cnt = {w: words.count(w) for w in set(words)}
    g, n = len(cnt), len(words)
    return {"PA_EXACT": Fraction(PW.falling(26, g), 26 ** n),
            "PA_DROP": sum(Fraction(PW.falling(26, g - (cnt[w] == 1)), 26 ** (n - 1)) for w in words),
            "CA_EXACT": PW.both_uniform(n), "CA_DROP": n * PW.both_uniform(n - 1)}


def conditional_ca(groups):
    """Mode-CA chance per setting for the observed ciphertext letter groups (values uniform), section 7."""
    g, n = len(groups), sum(groups)
    exact = Fraction(PW.falling(26, g), 26 ** n)
    drop = sum(size * Fraction(PW.falling(26, g - (size == 1)), 26 ** (n - 1)) for size in groups)
    return {"CA_EXACT": exact, "CA_DROP": drop}


def main():
    out = Path(sys.argv[1])
    listed = verify(FREEZE)
    need(AGG in listed and GATE_FREEZE in listed, "aggregates or gate freeze not frozen")
    gfrozen = verify(GATE_FREEZE)
    need(GATE in gfrozen, "gate output not frozen")
    agg = json.loads((ROOT / AGG).read_text())
    gate = json.loads((ROOT / GATE).read_text())
    need(gate["gate_verdict"] == "GO" and gate["status"] == "COMPLETE", "gate was not a complete GO")
    need(agg["corpus"]["corpus_sha256"] == gate["G0_corpus"]["corpus_sha256"], "target corpus differs from the gate's")
    groups = agg["ct_group_sizes"]
    need(sum(groups) == 24 and agg["checked_positions"] == 24, "unexpected checked positions")

    k4 = agg["k4"]
    hits, counts, problems = {}, {}, []
    for mode, kind in ARMS:
        h = [x for x in k4[mode]["hits"] if x[0] == kind]
        hits[f"{mode}_{kind}"] = h
        counts[f"{mode}_{kind}"] = len(h)
    for mode in ("PA", "CA"):
        k = k4[mode]
        if k["settings"] != SETTINGS_PER_MODE:
            problems.append(f"{mode}: settings {k['settings']} != {SETTINGS_PER_MODE}")
        if k["hits_truncated"] or k["exact"] != counts[f"{mode}_EXACT"] or k["drop"] != counts[f"{mode}_DROP"]:
            problems.append(f"{mode}: hit list inconsistent with the kernel's counts")
        if k["selfchecks"] <= 0:
            problems.append(f"{mode}: no kernel self-checks")
        if agg["reference_recheck"][mode]["disagreements"]:
            problems.append(f"{mode}: reference disagrees on {agg['reference_recheck'][mode]['disagreements']}")

    reg = registered_per_setting()
    cond = conditional_ca(groups)
    expected = {"registered": {k: float(v * SETTINGS_PER_MODE) for k, v in reg.items()},
                "conditional_CA": {k: float(v * SETTINGS_PER_MODE) for k, v in cond.items()}}
    decided = {"PA_EXACT": expected["registered"]["PA_EXACT"] <= DECIDED_MAX,
               "PA_DROP": expected["registered"]["PA_DROP"] <= DECIDED_MAX,
               "CA_EXACT": (expected["registered"]["CA_EXACT"] <= DECIDED_MAX
                            and expected["conditional_CA"]["CA_EXACT"] <= DECIDED_MAX),
               "CA_DROP": False}
    decided_hits = {k: counts[k] for k, v in decided.items() if v}

    scans = agg["null"]["scans"]
    null = {}
    for mode, kind in ARMS:
        vals = [s[mode]["exact" if kind == "EXACT" else "drop"] for s in scans]
        null[f"{mode}_{kind}"] = {"values": vals, "mean": statistics.mean(vals),
                                  "shuffles_at_or_above_k4": sum(v >= counts[f"{mode}_{kind}"] for v in vals)}
    for mode in ("PA", "CA"):
        for m in ("min_V", "min_V1"):
            vals = [s[mode][m] for s in scans]
            null[f"{mode}_{m}"] = {"k4": k4[mode][m], "values": vals, "median": statistics.median(vals),
                                   "shuffles_at_or_below_k4": sum(v <= k4[mode][m] for v in vals)}

    stop1 = bool(problems)
    stop3 = any(v > 0 for v in decided_hits.values())
    res = {"round": "R135", "corpus_sha256": agg["corpus"]["corpus_sha256"], "documents": agg["corpus"]["documents"],
           "letters": agg["corpus"]["letters"], "settings_per_mode": SETTINGS_PER_MODE,
           "ct_group_sizes": groups, "expected_chance_hits": expected, "decided": decided,
           "k4_hit_counts": counts, "k4_hits_by_setting": hits,
           "k4_min": {m: {"min_V": k4[m]["min_V"], "n_min_V": k4[m]["n_min_V"], "min_V1": k4[m]["min_V1"],
                          "n_min_V1": k4[m]["n_min_V1"]} for m in ("PA", "CA")},
           "earlier_min_V": {"R40_L134": 6, "R42_L136": 5},
           "null": null, "problems": problems,
           "stop_condition_1_disagreement": stop1, "stop_condition_3_possible_plaintext": stop3}
    if stop1:
        res["verdict"] = "NO_VERDICT: implementations disagree or the K4 scan is incomplete (stop condition 1)"
    elif stop3:
        res["verdict"] = ("POSSIBLE: a decided arm has a hit on K4 (stop condition 3); hits are listed by setting only; "
                          "report to Tyler; decipher, decode and submit nothing")
    else:
        res["verdict"] = ("EXCLUDED: no window of the 690 pinned documents, forward or backward, numbered AZ or KRY, "
                          "fits K4's 24 published letters with a free plaintext alphabet and any of the 7 cipher "
                          "alphabets (even with one position dropped), or with a free cipher alphabet and any of the 7 "
                          "plaintext alphabets" + ("" if decided["CA_EXACT"] else
                                                   " [CA EXACT undecided under the conditional check]"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(res["verdict"])


if __name__ == "__main__":
    main()
