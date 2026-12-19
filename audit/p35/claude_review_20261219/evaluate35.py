#!/usr/bin/env python3
"""P35 stage-1 evaluator (draft). Runs after the frozen solver's outputs are committed and BEFORE any published
letter is read. It reads no published K4 letter or position.

  python3 -I audit/p35/claude_review_20261219/evaluate35.py RUN_DIR LM6.bin OUT.json

It checks every output's forward-encryption witness with its own cipher code (no import from the solver), computes
the three registered blind conditions for K4's primary O3 output, and writes the stage-1 outcome.
  A  the frozen classifier names O3 on K4 with confidence >= C_STAR;
  B  K4's O3 z (answers.json) is exceeded or equalled by at most MAX_NULL_GE of the N same-search shuffles
     (add-one p = (1 + count) / (N + 1));
  W  every lag-block of the primary reads as English (wholetext.py, T_BLOCK).
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

C_STAR = 0.50          # P33 FROZEN.json
MAX_NULL_GE = 1        # B: at most 1 of 200 shuffles at or above K4 (add-one p <= 2/201)
T_BLOCK = -1.10        # W: lowest lag-block mean log10 P under R59's order-6 model (CALIBRATION.md)
T_TEXT = float("-inf")  # whole-text mean is reported only (min block >= T_BLOCK already bounds it)
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KA = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
ALPH = {"AZ": AZ, "KA": KA}


def forward_o3(plaintext, alphabet, mode, lag, primer):
    """Plaintext autokey on one tableau (key alphabet = cipher alphabet). Key at i is primer[i] for i < lag, else the
    plaintext letter lag places back. Ranks are positions in the alphabet.
    VIG: c = p + k; VARB: c = p - k; BEAU: c = k - p (mod 26)."""
    a = ALPH[alphabet]
    r = {ch: i for i, ch in enumerate(a)}
    if len(primer) != lag:
        raise ValueError("primer length != lag")
    out = []
    for i, p in enumerate(plaintext):
        k = primer[i] if i < lag else plaintext[i - lag]
        if mode == "VIG":
            c = r[p] + r[k]
        elif mode == "VARB":
            c = r[p] - r[k]
        elif mode == "BEAU":
            c = r[k] - r[p]
        else:
            raise ValueError(mode)
        out.append(a[c % 26])
    return "".join(out)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    run, lm_path, out_path = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    import wholetext as W
    import lm33 as L
    ch = json.loads((run / "challenges.json").read_text())
    ans = json.loads((run / "answers.json").read_text())
    feats = {r["id"]: r for r in map(json.loads, (run / "features.jsonl").read_text().splitlines()) if r}
    if ans["challenges_sha256"] != sha(run / "challenges.json") or ans["features_sha256"] != sha(run / "features.jsonl"):
        raise SystemExit("refusing: answers do not match the committed challenges/features")
    ct = {x["id"]: x["ciphertext"] for x in ch["challenges"]}
    byid = {a["id"]: a for a in ans["answers"]}
    # witnesses: every family candidate of every input must re-encrypt; O3 checked here, the rest are listed
    o3_witness = {}
    for cid, row in feats.items():
        c = row["cands"].get("O3")
        if c:
            cl = c["claim"]
            o3_witness[cid] = forward_o3(c["plaintext"], cl["alphabet"], cl["mode"], cl["lag"], cl["primer"]) == ct[cid]
    k4a, k4f = byid["K4"], feats["K4"]["cands"].get("O3")
    z = {cid: a.get("z", {}).get("O3", float("-inf")) for cid, a in byid.items()}
    nulls = [v for cid, v in z.items() if cid != "K4"]
    ge = sum(v >= z["K4"] for v in nulls)
    cond_a = k4a.get("family") == "O3" and k4a.get("confidence", 0.0) >= C_STAR
    cond_b = ge <= MAX_NULL_GE
    lm = L.LM6(lm_path)
    w = W.verdict(lm, k4f["plaintext"], k4f["claim"]["lag"], T_BLOCK, T_TEXT) if k4f else None
    cond_w = bool(w and w["pass"])
    if not (cond_a and cond_b):
        outcome = "NO_SIGNAL"
    elif cond_w:
        outcome = "SIGNAL_WHOLE_TEXT_PASS"
    else:
        outcome = "SIGNAL_WHOLE_TEXT_FAIL"
    doc = {"schema": "p35-stage1-v1", "files": {f: sha(run / f) for f in
                                                ("challenges.json", "features.jsonl", "answers.json", "solver_log.txt")},
           "k4_answer": k4a, "primary": k4f, "primary_witness_97": o3_witness.get("K4"),
           "o3_witness_all": {"valid": sum(o3_witness.values()), "n": len(o3_witness),
                              "invalid_ids": sorted(k for k, v in o3_witness.items() if not v)},
           "A_confident_O3": cond_a, "B_nulls_ge": ge, "B_n": len(nulls), "B_p_add1": (1 + ge) / (1 + len(nulls)),
           "B_pass": cond_b, "W": w, "W_pass": cond_w, "outcome_stage1": outcome,
           "thresholds": {"c_star": C_STAR, "max_null_ge": MAX_NULL_GE, "t_block": T_BLOCK, "t_text": T_TEXT}}
    out_path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(outcome, "A", cond_a, "B", ge, "/", len(nulls), "W", cond_w, "witness", o3_witness.get("K4"))


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parents[1] / "p33" / "solver"))
    main()
