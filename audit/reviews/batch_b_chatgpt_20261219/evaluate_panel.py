#!/usr/bin/env python3
"""Post-freeze independent S105 panel evaluation. No solver imports or optimisation."""
import argparse
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


def full_witness(case, answer):
    A, B, pt = answer["A"], case["B"], answer["plaintext"]
    lag, s1, s2, constant = case["L"], case["s1"], case["s2"], answer["c"]
    primer = answer["primer"]
    if len(pt) != 97 or sorted(A) != list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") or len(primer) != lag:
        return False
    encrypted, decrypted = [], []
    for i, letter in enumerate(pt):
        shift = primer[i] if i < lag else s2 * A.index(pt[i - lag]) + constant
        encrypted.append(B[(s1 * A.index(letter) + shift) % 26])
        prior = primer[i] if i < lag else s2 * A.index(decrypted[i - lag]) + constant
        decrypted.append(A[(s1 * (B.index(case["ciphertext"][i]) - prior)) % 26])
    return "".join(encrypted) == case["ciphertext"] and "".join(decrypted) == pt


def main():
    ap = argparse.ArgumentParser()
    for arg in ("inputs", "truth", "answers", "answers-sha256", "truth-sha256", "resource-log", "out"):
        ap.add_argument("--" + arg, required=True)
    args = ap.parse_args()
    assert sha(args.answers) == args.answers_sha256
    assert sha(args.truth) == args.truth_sha256
    inputs, truth, answers = load(args.inputs), load(args.truth), load(args.answers)
    resource = load(args.resource_log)
    assert resource["status"] == "COMPLETE", "Incomplete runs are not experiment results"
    assert truth["inputs_sha256"] == answers["inputs_sha256"] == sha(args.inputs)
    ci = {x["id"]: x for x in inputs["cases"]}
    ct = {x["id"]: x for x in truth["cases"]}
    ca = {x["id"]: x for x in answers["answers"]}
    assert len(ci) == len(ct) == len(ca) == 80 and ci.keys() == ct.keys() == ca.keys()
    rows, nulls, witness_bad = [], [], []
    for ident, case in ci.items():
        answer, real = ca[ident], ct[ident]
        witness = full_witness(case, answer)
        if not witness:
            witness_bad.append(ident)
        row = {"id": ident, "kind": real["kind"], "L": case["L"],
               "sigma": -case["s1"] * case["s2"], "score": answer["score"],
               "full_97_witness": witness}
        if real["kind"] == "M1":
            row["letters"] = sum(a == b for a, b in zip(answer["plaintext"], real["original"]["plaintext"]))
            rows.append(row)
        else:
            nulls.append(row)
    assert len(rows) == 50 and len(nulls) == 30
    assert all(sum(n["kind"] == kind for n in nulls) == 10
               for kind in ("random_ciphertext", "wrong_B", "wrong_L"))
    recovered = [r for r in rows if r["letters"] >= 90 and r["full_97_witness"]]
    maximum = max(n["score"] for n in nulls)
    above = sum(r["score"] > maximum for r in recovered)
    per_lag = {str(lag): sum(r["L"] == lag for r in recovered) for lag in range(1, 6)}
    per_cell = {f"L{lag}_sigma{sigma:+d}": sum(r["L"] == lag and r["sigma"] == sigma for r in recovered)
                for lag in range(1, 6) for sigma in (-1, 1)}
    gates = {"full_witness_all_80": not witness_bad,
             "original_ge35_of_50_and_ge5_per_lag": len(recovered) >= 35 and min(per_lag.values()) >= 5,
             "original_ge90percent_recovered_above_decoy_max": 10 * above >= 9 * len(recovered) and bool(recovered)}
    verdict = "GATE_FAILED" if witness_bad else "GO_ON_SUPPLEMENTAL_PANEL" if all(gates.values()) else "NO_POWER_ON_SUPPLEMENTAL_PANEL"
    result = {"schema": "r105-independent-panel-result-v1", "verdict": verdict,
              "scope": "Supplemental reviewer-authored English only; not entire batch-B closeout or K4 recovery",
              "inputs_sha256": sha(args.inputs), "truth_sha256": sha(args.truth),
              "answers_sha256": sha(args.answers), "gates": gates, "witness_failures": witness_bad,
              "M1": {"plants": 50, "exact_97": sum(r["letters"] == 97 for r in rows),
                     "ge95": sum(r["letters"] >= 95 for r in rows), "ge90": len(recovered),
                     "ge80": sum(r["letters"] >= 80 for r in rows), "per_lag_ge90": per_lag,
                     "per_cell_ge90": per_cell, "rows": rows},
              "M2": {"nulls": 30, "max_score": maximum, "recovered_above_max": above,
                     "unrecovered_above_max": sum(r["letters"] < 90 and r["score"] > maximum for r in rows),
                     "rows": nulls}}
    Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verdict": verdict, "gates": gates, "exact_97": result["M1"]["exact_97"],
                      "ge90": len(recovered), "per_lag": per_lag, "decoy_max": maximum}, indent=2))


if __name__ == "__main__":
    main()
