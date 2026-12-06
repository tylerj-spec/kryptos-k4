#!/usr/bin/env python3
"""R133 target evaluation (PREREGISTRATION section 6). Reads the frozen scores (r133/k4/AGGREGATES.json), the solver
results whose sha256 they pin, and, after the freeze, the published letters. Writes counts only, never texts.

Usage: python3 -I r133/evaluate133.py --results WORKDIR/RESULTS.jsonl --out r133/eval/EVALUATION.json"""
import argparse
import ast
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import sim133 as M  # noqa: E402

AGG, FREEZE = "r133/k4/AGGREGATES.json", "r133/k4/FROZEN.sha256"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
KAPPA_SEED, KAPPA_N, AGREE_BAR = 1330071, 100000, 10


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def published():
    path = ROOT / "r73/sealed/reveal_k4.py"
    need(sha_file(path) == CLUE_SHA, "published observation source changed")
    found = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)]
    need(len(found) == 1, "expected one literal CLUES assignment")
    obs = {s + i: ch for s, text in found[0] for i, ch in enumerate(text)}
    need(sorted(obs) == M.POS, "published positions differ from the protocol positions")
    return obs


def agreement(A, B, obs):
    return max(sum(A[i] == ch for i, ch in obs.items()), sum(B[i] == ch for i, ch in obs.items()))


def kappa(c4, c5):
    k = sum(a == b for a, b in zip(c4, c5))
    rng, lst, ge = random.Random(KAPPA_SEED), list(c5), 0
    for _ in range(KAPPA_N):
        rng.shuffle(lst)
        ge += sum(a == b for a, b in zip(c4, lst)) >= k
    return {"kappa": k, "permutations": KAPPA_N, "p_value": round((1 + ge) / (1 + KAPPA_N), 6)}


def decide(r, agree):
    if r == 0 and agree >= AGREE_BAR:
        return "DEPTH SIGNAL"
    if r == 0:
        return "SCORE ANOMALY, NO LETTER SUPPORT"
    return "NO DEPTH SIGNAL"


def evaluate(agg, res, obs, c4):
    items = {it["id"]: it for it in agg["items"]}
    tgt = items["T000"]
    s = tgt["best_total"]
    nulls = [it for it in agg["items"] if it["kind"] == "null"]
    r = sum(n["best_total"] >= s for n in nulls)

    def top_agree(it):
        b = res[f"{it['id']}__{it['top_label']}"]["best"]
        return agreement(b["plaintext"], b["key"], obs)
    ag = top_agree(tgt)
    null_ag = sorted(top_agree(n) for n in nulls)
    return {"round": "R133", "target_best_total": s, "target_top_label": tgt["top_label"], "r_nulls_ge_target": r,
            "n_nulls": len(nulls), "empirical_p": round((1 + r) / (1 + len(nulls)), 6),
            "published_letter_agreement": ag, "null_agreement_median": null_ag[len(null_ag) // 2],
            "null_agreement_max": null_ag[-1], "kappa": kappa(c4, tgt["c5"]), "decision": decide(r, ag)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    for line in (ROOT / FREEZE).read_text().splitlines():
        if line.strip():
            digest, path = line.split(None, 1)
            need(sha_file(ROOT / path.strip()) == digest, f"freeze does not verify: {path}")
    agg = json.loads((ROOT / AGG).read_text())
    need(agg["status"] == "COMPLETE", "target run is not COMPLETE")
    need(sha_file(a.results) == agg["results_sha256"], "solver results do not match the frozen sha256")
    res = {}
    for line in a.results.read_text().splitlines():
        j = json.loads(line)
        res[j["id"]] = j
    c4 = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_text().strip()
    need(hashlib.sha256(c4.encode()).hexdigest() == agg["k4_sha256"] or
         sha_file(ROOT / "r39/ic_gate/k4_ciphertext.txt") == agg["k4_sha256"], "K4 ciphertext mismatch")
    ev = evaluate(agg, res, published(), c4)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(ev, indent=1, sort_keys=True) + "\n")
    print("R133 evaluation:", ev["decision"], "| r =", ev["r_nulls_ge_target"], "| agreement", ev["published_letter_agreement"])


if __name__ == "__main__":
    main()
