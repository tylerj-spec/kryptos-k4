#!/usr/bin/env python3
"""Independent post-reveal recount and scalar check of all 70 planted originals.

No solver/builder/evaluator functions are imported. This checks scientific claims;
it does not search, select new candidates, or change any registered threshold.
"""
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path


def main():
    base = Path(__file__).resolve().parent
    def read(name):
        return json.loads((base / name).read_text())
    def digest(name):
        return hashlib.sha256((base / name).read_bytes()).hexdigest()
    commitments = read("COMMITMENTS.json")
    assert digest("inputs.json") == commitments["inputs_sha256"]
    assert digest("panel_reveal/truth.json") == commitments["truth_sha256"]
    assert digest("panel_reveal/TEXTS.txt") == commitments["texts_sha256"]
    assert digest("panel_run/answers.json") == "ca9f17dfcbb9a284a31d617f2f4c06c59121935f5601c34ccba08e1d4594114d"
    inputs = read("inputs.json")["cases"]
    truth = read("panel_reveal/truth.json")["cases"]
    answers = read("panel_run/answers.json")["answers"]
    assert len(inputs) == len(truth) == len(answers) == 80
    ix = {c["id"]: c for c in inputs}
    tx = {c["id"]: c for c in truth}
    ax = {c["id"]: c for c in answers}
    assert len(ix) == len(tx) == len(ax) == 80 and ix.keys() == tx.keys() == ax.keys()
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    paragraphs = (base / "panel_reveal/TEXTS.txt").read_text().strip().split("\n\n")
    originals = ["".join(x for x in p.upper() if x in letters)[:97] for p in paragraphs]
    assert len(originals) == len(set(originals)) == 70 and all(len(p) == 97 for p in originals)
    used, planted_ok, rows, decoys = set(), 0, [], []
    for ident in sorted(ix):
        case, real, answer = ix[ident], tx[ident], ax[ident]
        p = real["original"]
        if p is not None:
            index = real["paragraph_index"]
            assert index not in used and p["plaintext"] == originals[index]
            used.add(index)
            assert len(p["A"]) == len(p["B"]) == 26
            assert set(p["A"]) == set(p["B"]) == set(letters)
            ranks = [p["A"].index(ch) for ch in p["plaintext"]]
            lag = p["L"]
            shifts = p["primer"] + [p["s2"] * rank + p["c"] for rank in ranks[:-lag]]
            encoded = "".join(p["B"][(p["s1"] * rank + shift) % 26] for rank, shift in zip(ranks, shifts))
            assert encoded == p["ciphertext"] == case["ciphertext"]
            assert (case["s1"], case["s2"]) == (p["s1"], p["s2"])
            if real["kind"] == "M1":
                assert case["B"] == p["B"] and case["L"] == lag and index < 50
            elif real["kind"] == "wrong_B":
                assert case["B"] != p["B"] and case["L"] == lag and 50 <= index < 60
            elif real["kind"] == "wrong_L":
                assert case["B"] == p["B"] and case["L"] != lag and 60 <= index < 70
            else:
                raise AssertionError("Unexpected planted kind")
            planted_ok += 1
        else:
            assert real["kind"] == "random_ciphertext" and real["paragraph_index"] is None
        score = Decimal(str(answer["score"]))
        assert score.is_finite()
        row = {"id": ident, "kind": real["kind"], "L": case["L"],
               "sigma": -case["s1"] * case["s2"], "score": float(score)}
        if real["kind"] == "M1":
            assert len(answer["plaintext"]) == 97
            row["letters"] = sum(x == y for x, y in zip(answer["plaintext"], p["plaintext"]))
            rows.append(row)
        else:
            decoys.append(row)
    assert planted_ok == 70 and used == set(range(70))
    assert len(rows) == 50 and Counter(x["kind"] for x in decoys) == {
        "random_ciphertext": 10, "wrong_B": 10, "wrong_L": 10}
    assert Counter((x["L"], x["sigma"]) for x in rows) == {
        (lag, sign): 5 for lag in range(1, 6) for sign in (-1, 1)}
    max_decoy = max(Decimal(str(x["score"])) for x in decoys)
    recoveries = [x for x in rows if x["letters"] >= 90]
    above = lambda x: Decimal(str(x["score"])) > max_decoy
    recovered_above = sum(above(x) for x in recoveries)
    misses_above = [x for x in rows if x["letters"] < 90 and above(x)]
    per_lag = {str(lag): sum(x["L"] == lag for x in recoveries) for lag in range(1, 6)}
    counts = {"exact_97": sum(x["letters"] == 97 for x in rows)}
    counts.update({f"ge{n}": sum(x["letters"] >= n for x in rows) for n in (95, 90, 80)})
    independent_gates = {
        "ge35_of_50_and_ge5_per_lag": len(recoveries) >= 35 and min(per_lag.values()) >= 5,
        "ge90percent_recovered_above_all_decoys": len(recoveries) > 0 and 10 * recovered_above >= 9 * len(recoveries),
    }
    frozen = read("panel_result/RESULTS.json")
    for k, v in counts.items():
        assert frozen["M1"][k] == v
    assert frozen["M1"]["per_lag_ge90"] == per_lag
    assert frozen["M2"]["recovered_above_max"] == recovered_above
    assert frozen["M2"]["unrecovered_above_max"] == len(misses_above)
    assert Decimal(str(frozen["M2"]["max_score"])) == max_decoy
    for row in rows + decoys:
        fr = next(x for x in frozen["M1"]["rows"] + frozen["M2"]["rows"] if x["id"] == row["id"])
        assert all(fr[k] == v for k, v in row.items())
    assert frozen["gates"]["original_ge35_of_50_and_ge5_per_lag"] == independent_gates["ge35_of_50_and_ge5_per_lag"]
    assert frozen["gates"]["original_ge90percent_recovered_above_decoy_max"] == independent_gates["ge90percent_recovered_above_all_decoys"]
    result = {
        "scope": "Independent root post-reveal recount; not a new solver run or K4 result",
        "all_70_planted_originals_reencrypt": planted_ok,
        "all_70_unique_registered_paragraphs_used": True,
        "kind_parameter_and_cell_definitions_valid": True,
        "counts": counts, "per_lag_ge90": per_lag,
        "max_decoy_score": float(max_decoy), "recoveries_above_decoy_max": recovered_above,
        "unrecovered_above_decoy_max": misses_above,
        "independent_recovery_separation_gates": independent_gates,
        "all_frozen_result_rows_agree": True,
        "inputs_sha256": digest("inputs.json"), "answers_sha256": digest("panel_run/answers.json"),
        "truth_sha256": digest("panel_reveal/truth.json"), "frozen_result_sha256": digest("panel_result/RESULTS.json"),
    }
    (base / "panel_result/ROOT_RECOUNT.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
