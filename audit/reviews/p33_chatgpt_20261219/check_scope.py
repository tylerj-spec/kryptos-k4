#!/usr/bin/env python3
"""Additive P33 source/math review. Only artificial factors and records; no K4 or acceptance truth."""
import ast
import hashlib
import itertools
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent

def functions(path, names, ns):
    source = (ROOT / path).read_text()
    tree = ast.parse(source, filename=path)
    picked = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in picked} == set(names)
    exec(compile(ast.Module(body=picked, type_ignores=[]), path, "exec"), ns)
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def objective(f, u):
    return sum(float(f[t][tuple(u[(t + j) % len(u)] for j in range(4))]) for t in range(len(u)))

ns = {"np": np, "NEG": np.float32(-1e9), "chain_factors": lambda f, _k, _m: f}
sha_solver = functions("audit/p33/solver/solve33.py",
                       ["chain_start_values", "chain_dp_from", "chain_dp"], ns)
rng = np.random.default_rng(20261219)
m = 6
conditional_ok = 0
example = None
for trial in range(12):
    # Embed a binary-domain cyclic objective in the actual code's 26-letter tensors.
    # Values outside {0,1} are prohibitively bad. This is an algorithm-scope example,
    # not a counterexample on real language-model ciphertexts.
    f = []
    for _ in range(m):
        a = np.full((26,) * 4, -10000.0, dtype=np.float32)
        a[:2, :2, :2, :2] = rng.integers(-9, 10, size=(2,) * 4)
        f.append(a)
    brute = sorted(((objective(f, u), u) for u in itertools.product(range(2), repeat=m)), reverse=True)
    for start in itertools.product(range(2), repeat=3):
        want = max(sc for sc, u in brute if u[:3] == start)
        got, u = ns["chain_dp_from"](f, m, start)
        assert got == want and objective(f, u) == want and tuple(u[:3]) == start
        conditional_ok += 1
    got, u = ns["chain_dp"](f, None, m)
    want, best = brute[0]
    if got < want and example is None:
        b = ns["chain_start_values"](f, m)
        starts = [list(map(int, np.unravel_index(i, b.shape))) for i in np.argsort(b, axis=None)[::-1][:3]]
        example = {"trial": trial, "conditional_start_count": 3, "start_triples": starts,
                   "heuristic_score": got, "heuristic_u": u.tolist(), "global_score": want,
                   "global_u": list(best), "binary_factors": [a[:2, :2, :2, :2].tolist() for a in f]}
assert example is not None

en = {"math": math, "LETTERS": "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "LET": list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
      "STRATA": {"p33-dev-menu-2": (("D1", "D2", "D3", "D4", "O3"), ("N1", "N2", "N3", "O1", "O2"))}}
fn = ["strata", "wilson", "cp_upper", "rate", "agree", "aligned_key", "score_one", "summarize", "evaluate"]
sha_eval = functions("audit/p33/evaluate.py", fn, en)
# No claim is supplied, so every candidate witness is invalid by the original scorer.
# Nevertheless the certification fields can be true: witness_valid is reported, not gated.
truth = {"menu": "p33-dev-menu-2", "truths": []}
answers = {"answers": []}
for fam in ("D1", "D2", "D3", "D4", "O3", "N1", "N2", "N3", "O1", "O2"):
    for j in range(40 if fam.startswith("D") or fam == "O3" else 50):
        cid = fam + "-" + str(j)
        truth["truths"].append({"id": cid, "menu": "p33-dev-menu-2", "family": fam, "condition": "plain",
                               "plaintext": "A" * 97, "ciphertext": "B" * 97, "params": {}})
        recoverable = fam.startswith("D") or fam == "O3"
        answers["answers"].append({"id": cid, "family": fam if recoverable else "ABSTAIN",
                                   "confidence": 1.0 if recoverable else 0.0, "plaintext": "A" * 97})
thresholds = {"top1": .8, "exact_within_top1": .5, "family_min_n": 25, "recoverable_min_n": 200,
              "negatives_min_n": 200, "max_confident_false": 1}
result = en["evaluate"](truth, answers, .5, thresholds)
assert result["pooled_standards"]["all_met"]
assert all(c["certified"] for c in result["family_certification"].values())
assert not any(r["witness_valid"] for r in result["rows"])
report = {"scope": "public-source synthetic unit checks only; no K4, no acceptance truth",
          "source_sha256": {"audit/p33/solver/solve33.py": sha_solver, "audit/p33/evaluate.py": sha_eval},
          "conditional_dp_bruteforce_checks": conditional_ok, "conditional_dp_disagreements": 0,
          "bounded_start_global_counterexample": example,
          "witness_reporting_not_gate_example": {"pooled_standards_all_met": True,
              "families_certified": list(result["family_certification"]), "valid_answer_witnesses": 0,
              "warning": "Artificial records isolate scorer semantics; not a finding that actual answers lack witnesses."}}
(OUT / "scope_checks.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print(json.dumps({"conditional_checks": conditional_ok, "counterexample_trial": example["trial"],
                  "heuristic_score": example["heuristic_score"], "global_score": example["global_score"],
                  "witness_is_not_acceptance_gate": True}, sort_keys=True))

