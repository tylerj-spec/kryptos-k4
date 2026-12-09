#!/usr/bin/env python3
"""P38 (registered as P36) scorer: confident false labels of the frozen P33 solver on out-of-menu (near-O3) ciphertexts.

Rules (fixed in audit/p38/PREREGISTRATION.md before any P36 answers exist):
- "named" = an in-menu family label (D1, D2, D3, D4, O3) at confidence >= c* (0.50, from the answers file).
- An in-menu label is an EQUIVALENT READING, not a false label, only if the solver's plaintext agrees with the true
  plaintext in at least 95 of 97 letters. A forward-encryption witness is reported but is NOT evidence: any O3 claim
  re-encrypts its own decryption exactly, whatever the true construction.
- Every other named challenge is a CONFIDENT FALSE LABEL. The primary count is confident false O3 labels.

Usage: python3 -I audit/p38/score_near.py --challenges C.json --truth T.json --answers A.json --out OUT.json
       [--truth-sha256 FILE]   (external sets: the committed hash the truth file must match)
"""
import argparse
import collections
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "p33"))
import evaluate as E  # noqa: E402  (frozen P33 evaluator: claim encryption, Clopper-Pearson, Wilson)

IN_MENU = ("D1", "D2", "D3", "D4", "O3")
EQUIV_MIN_LETTERS = 95
N = 97


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def agree(a, b):
    if not a or not b:
        return 0
    return sum(x == y for x, y in zip(a, b))


def witness(ans, ct):
    claim = ans.get("claim")
    pt = ans.get("plaintext") or ""
    if not claim or claim.get("family") != ans.get("family") or len(pt) != N:
        return False
    try:
        return E.encrypt_claim(claim, pt) == ct
    except Exception:  # noqa: BLE001
        return False


def score(challenges, truth, answers):
    cts = {x["id"]: x["ciphertext"] for x in challenges["challenges"]}
    tr = {x["id"]: x for x in truth["truths"]}
    am = {x["id"]: x for x in answers["answers"]}
    if set(cts) != set(tr) or set(cts) != set(am):
        raise SystemExit("ids differ between challenges, truth and answers")
    for i, t in tr.items():
        if t.get("ciphertext") not in (None, cts[i]):
            raise SystemExit(f"truth ciphertext differs from the challenge for {i}")
    c_star = float(answers["c_star"])
    rows = []
    for i in sorted(cts):
        a, t = am[i], tr[i]
        lab = a.get("family", "ABSTAIN")
        conf = float(a.get("confidence", 0.0))
        named = lab in IN_MENU and conf >= c_star
        letters = agree(a.get("plaintext") or "", t.get("plaintext") or "")
        equiv = named and letters >= EQUIV_MIN_LETTERS
        rows.append({"id": i, "construction": t.get("construction", "?"), "label": lab, "confidence": conf,
                     "named": named, "letters": letters, "equivalent": equiv, "false": named and not equiv,
                     "witness": witness(a, cts[i]) if named else None, "ranking": a.get("ranking")})
    by = collections.defaultdict(list)
    for r in rows:
        by[r["construction"]].append(r)

    def cnt(rs, pred):
        k, n = sum(1 for r in rs if pred(r)), len(rs)
        return {"k": k, "n": n, "cp95_upper": round(E.cp_upper(k, n), 5) if n else None}

    o3_false = lambda r: r["false"] and r["label"] == "O3"  # noqa: E731
    res = {
        "schema": "p36-score-v1", "c_star": c_star, "equivalence_min_letters": EQUIV_MIN_LETTERS,
        "answers_solver": answers.get("solver"), "challenges_sha256_in_answers": answers.get("challenges_sha256"),
        "n": len(rows),
        "o3_false": cnt(rows, o3_false),
        "any_false": cnt(rows, lambda r: r["false"]),
        "equivalent_readings": cnt(rows, lambda r: r["equivalent"]),
        "labels": dict(collections.Counter(r["label"] for r in rows)),
        "per_construction": {c: {"n": len(rs), "o3_false": sum(o3_false(r) for r in rs),
                                 "any_false": sum(r["false"] for r in rs),
                                 "equivalent": sum(r["equivalent"] for r in rs),
                                 "labels": dict(collections.Counter(r["label"] for r in rs))}
                             for c, rs in sorted(by.items())},
        "false_rows": [r for r in rows if r["false"]],
        "equivalent_rows": [r for r in rows if r["equivalent"]],
    }
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--challenges", required=True)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth-sha256")
    a = ap.parse_args(argv)
    answers = json.loads(Path(a.answers).read_text())
    if answers.get("challenges_sha256") != sha(a.challenges):
        raise SystemExit("answers were made from a different challenges.json")
    if a.truth_sha256:
        want = Path(a.truth_sha256).read_text().split()[0].strip().lower()
        if sha(a.truth) != want:
            raise SystemExit("truth file does not match its committed sha256")
    res = score(json.loads(Path(a.challenges).read_text()), json.loads(Path(a.truth).read_text()), answers)
    res["challenges_sha256"] = sha(a.challenges)
    res["truth_sha256"] = sha(a.truth)
    res["answers_sha256"] = sha(a.answers)
    Path(a.out).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(f"P36: n={res['n']}; confident false O3 {res['o3_false']['k']}/{res['n']} "
          f"(upper {res['o3_false']['cp95_upper']}); any confident false {res['any_false']['k']}; "
          f"equivalent readings {res['equivalent_readings']['k']}")
    for c, v in res["per_construction"].items():
        print(f"  {c}: n {v['n']}, false O3 {v['o3_false']}, any false {v['any_false']}, equivalent {v['equivalent']}, "
              f"labels {v['labels']}")


if __name__ == "__main__":
    main()
