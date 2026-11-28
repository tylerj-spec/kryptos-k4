#!/usr/bin/env python3
"""Read-only arithmetic/reference review of frozen R111/R114/R118 evidence.

No solver runs, target generation, K4 ciphertext or candidate-plaintext input.
R111 reads only its already-published evaluation/count report. R118's synthetic
R-arm inputs/truth are reconstructed from the registered source and seed using
this separate implementation, then compared against saved solver outputs.
No plaintext is written to the report.
"""
import argparse
import csv
import hashlib
import io
import json
import random
import re
import statistics
import subprocess
from pathlib import Path

PIN = "0a8539a404c8de72de5cfcbb88f759c0e553b228"
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
KINDS = ("U", "G", "T")
CONVS = ("AZ_VIG", "AZ_BEAU", "KRY_VIG", "KRY_BEAU")
SKIP_WORDS = ("EASTNORTHEAST", "NORTHEAST", "BERLIN", "CLOCK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, type=Path)
    ap.add_argument("--ref", default=PIN)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    checked_hashes = {}

    def blob(path):
        raw = subprocess.check_output(["git", "-C", str(a.repo), "show", f"{a.ref}:{path}"])
        checked_hashes[path] = hashlib.sha256(raw).hexdigest()
        return raw

    def js(path):
        return json.loads(blob(path))

    resolved = subprocess.check_output(["git", "-C", str(a.repo), "rev-parse", a.ref]).decode().strip()
    assert resolved == PIN, "This review is scoped to its named frozen snapshot"
    report = {"reviewed_commit": resolved, "scope": "PARTIAL: frozen arithmetic, synthetic R118 R-arm input reconstruction and saved full witnesses; no optimizer replay", "new_K4_runs": 0}

    ev = js("r111/k4/EVALUATION.json")
    clues = js("r111/k4/CLUE_CHECK.json")
    rows = clues["cells"]
    top = max(rows, key=lambda r: r["score"])
    assert top == clues["top_cell"]
    assert max(r["agreement"] for r in rows) == clues["max_agreement_any_cell"]
    assert sum(t >= ev["K4_T"] for t in ev["null_T"]) == ev["nulls_at_or_above_K4"]
    assert ev["decision"] == "NO_SIGNAL"
    report["R111"] = {"selected_candidate_agreement": top["agreement"], "retrospective_max_of_20": clues["max_agreement_any_cell"], "cells": len(rows), "K4_score": ev["K4_T"], "nulls_at_or_above": ev["nulls_at_or_above_K4"], "nulls": len(ev["null_T"]), "decision": ev["decision"], "limitation": "These are independently recounted published score/count fields, not fresh candidate or null-plaintext agreement calculations"}

    j1 = js("r114/run_v1/RESULTS_JOB1.json")
    j2 = js("r114/run_v1/RESULTS_JOB2.json")
    arms = {}
    for name in ("A1", "A2", "A3"):
        rr = j1[name]["rows"]
        stats = {"n": len(rr), "witness_flag_failures": sum(not r["witness_ok"] for r in rr)}
        for label, threshold in (("exact", 97), ("ge95", 95), ("ge90", 90)):
            count = sum(r["witness_ok"] and r["letters"] >= threshold for r in rr)
            assert count == j1[name][label]["hits"]
            stats[label] = count
        stages = {}
        for row in rr:
            if row["lost_at"] is not None:
                stages[row["lost_at"]] = stages.get(row["lost_at"], 0) + 1
        assert stages == j1[name]["lost_at"]
        stats["misses_by_reported_stage"] = stages
        arms[name] = stats
    counts = {}
    for row in j1["A1"]["rows"]:
        key = f"{row['B']}_L{row['L']}_sig{row['sigma']:+d}"
        counts[key] = counts.get(key, 0) + row["recovered90"]
    assert counts == j1["A1"]["per_cell_ge90"]
    base = sum(r["recovered90"] for r in j1["A1"]["rows"][:60] + j1["A2"]["rows"])
    alternate = sum(r["recovered90"] for r in j1["A3"]["rows"])
    a4 = j2["A4"]["rows"]
    a5 = j2["A5"]["rows"]
    arms["A4"] = {"n": len(a4), "exact": sum(r["witness_ok"] and r["letters"] == 97 for r in a4), "ge95": sum(r["witness_ok"] and r["letters"] >= 95 for r in a4), "ge90": sum(r["recovered90"] for r in a4), "right_cell": sum(r["right_cell"] for r in a4), "witness_flag_failures": sum(not r["witness_ok"] for r in a4), "min_score": min(r["T"] for r in a4)}
    assert arms["A4"]["ge90"] == j2["A4"]["recovered90"]
    assert arms["A4"]["right_cell"] == j2["A4"]["right_cell"]
    report["R114"] = {"arms": arms, "minimum_A1_cell_ge90": min(counts.values()), "A3_boundary": {"inherited_count_of_100": base, "alternate_count_of_100": alternate, "drop_percentage_points": base - alternate, "inclusive_integer_bar": abs(base - alternate) <= 15, "frozen_float_bar": j1["bars"]["bar3_A3"]}, "A5_max_score": max(r["T"] for r in a5), "witness_limitation": "Full re-encryption is in source for A1-A3 and A4 winner only; saved S105 rows do not retain complete candidate witnesses, and no fresh optimization was performed"}

    # This spelling transformation follows the registered prose directly.
    def respell(word):
        for old, new in (("PH", "F"), ("CK", "K"), ("QU", "KW")):
            word = word.replace(old, new)
        word = re.sub("C(?=[EIY])", "Z", word)
        for old, new in (("C", "K"), ("W", "V"), ("X", "KS")):
            word = word.replace(old, new)
        if word.startswith("Y"):
            word = "J" + word[1:]
        for old, new in (("Y", "IJ"), ("SH", "SJ"), ("OO", "OE")):
            word = word.replace(old, new)
        if word.startswith("F"):
            word = "V" + word[1:]
        return word

    def form(sequence, kind):
        out = []
        for word in sequence:
            if word == ".":
                if kind == "T":
                    out.append("STOP")
            elif kind == "G":
                out.append(respell(word))
            elif kind != "T" or word not in ("THE", "A", "AN", "OF"):
                out.append(word)
        return "".join(out)

    raw = blob("r33/data/source_carter_mace_1923_google_ocr.txt").decode(errors="ignore")
    toks = re.findall("[A-Z]+|[.]", raw.upper())
    letters = "".join(t for t in toks if t != ".")
    mid = len(letters) // 2
    acc, start = 0, None
    for i, token in enumerate(toks):
        if token != ".":
            acc += len(token)
        if start is None and acc >= mid + 2000:
            start = i + 1
    keytext = letters[:mid]
    rng = random.Random(1180903)

    def next_window():
        while True:
            s = rng.randrange(start, len(toks) - 200)
            e = s
            while e < len(toks) and min(len(form(toks[s:e], kind)) for kind in KINDS) < 97:
                e += 1
            fs = {kind: form(toks[s:e], kind)[:97] for kind in KINDS}
            if all(len(v) == 97 for v in fs.values()) and not any(w in v for v in fs.values() for w in SKIP_WORDS):
                return fs

    def forward(plain, key, convention):
        alphabet = AZ if convention.startswith("AZ_") else KRY
        rank = {ch: i for i, ch in enumerate(alphabet)}
        sign = 1 if convention.endswith("VIG") else -1
        assert len(plain) == len(key) == 97
        return "".join(alphabet[(rank[k] + sign * rank[p]) % 26] for p, k in zip(plain, key))

    out_rows, inputs = {}, {}
    for conv in CONVS:
        for line in blob(f"r118/run_v1/work_R/out_{conv}.jsonl").decode().splitlines():
            output = json.loads(line)
            assert output["id"] not in out_rows
            out_rows[output["id"]] = output["best"]
        parsed = csv.DictReader(io.StringIO(blob(f"r118/run_v1/work_R/in_{conv}.tsv").decode()), delimiter="\t")
        for row in parsed:
            assert row["id"] not in inputs
            inputs[row["id"]] = row["ciphertext"]
    reconstructed = []
    for i in range(12):
        conv = CONVS[i % 4]
        forms = next_window()
        while True:
            s = rng.randrange(0, len(keytext) - 97)
            key = keytext[s:s + 97]
            if not any(w in key for w in SKIP_WORDS):
                break
        for kind, plain in forms.items():
            ident = f"W{i:02d}_{kind}"
            output = out_rows[ident]
            assert forward(plain, key, conv) == inputs[ident], (ident, "synthetic input mismatch")
            assert output["convention"] == conv
            assert forward(output["plaintext"], output["key"], conv) == inputs[ident], (ident, "witness mismatch")
            pair = sum({op, ok} == {tp, tk} for op, ok, tp, tk in zip(output["plaintext"], output["key"], plain, key))
            stream = max(sum(op == tp for op, tp in zip(output["plaintext"], plain)), sum(ok == tp for ok, tp in zip(output["key"], plain)))
            reconstructed.append({"window": i, "form": kind, "pair_correct": pair, "plaintext_stream_correct": stream})
    rr = js("r118/run_v1/RESULTS_R.json")
    assert len(reconstructed) == len(rr["rows"]) == 36
    for fresh, saved in zip(reconstructed, rr["rows"]):
        assert all(fresh[key] == saved[key] for key in fresh)
    r_stats = {}
    for kind in KINDS:
        rows = [r for r in reconstructed if r["form"] == kind]
        r_stats[kind] = {"n": len(rows), "pair_ge60": sum(r["pair_correct"] >= 60 for r in rows), "exact_plaintext_stream": sum(r["plaintext_stream_correct"] == 97 for r in rows), "standard_median": statistics.median(r["pair_correct"] for r in rows), "frozen_upper_median": rr["summary"][kind]["median_pair_correct"]}
        assert r_stats[kind]["pair_ge60"] == rr["summary"][kind]["pc60"]
        assert r_stats[kind]["exact_plaintext_stream"] == rr["summary"][kind]["exact"]
    ss = js("r118/run_v1/RESULTS_S.json")
    s_stats = {}
    for kind in KINDS:
        rows = [r for r in ss["rows"] if r["form"] == kind]
        st = {"n": len(rows), "ge90": sum(r["witness_ok"] and r["letters"] >= 90 for r in rows), "exact": sum(r["witness_ok"] and r["letters"] == 97 for r in rows), "witness_flag_failures": sum(not r["witness_ok"] for r in rows)}
        st["median_letters"] = statistics.median(r["letters"] for r in rows)
        st["mean_letters"] = statistics.mean(r["letters"] for r in rows)
        for field in ("ge90", "exact"):
            assert st[field] == ss["summary"][kind][field]
        st["misses_by_reported_stage"] = {stage: sum(r["lost_at"] == stage for r in rows) for stage in ("stage1", "stage2", "stage3", "scorer", "annealer")}
        s_stats[kind] = st
    paired = {}
    for arm, data, field in (("R", rr, "pc60"), ("S", ss, "recovered90")):
        by_window = {}
        for row in data["rows"]:
            by_window.setdefault(row["window"], {})[row["form"]] = row[field]
        paired[arm] = {}
        for kind in ("G", "T"):
            lost = sum(v["U"] and not v[kind] for v in by_window.values())
            gained = sum(v[kind] and not v["U"] for v in by_window.values())
            assert lost == data["drops"][kind]["recovered_U_not_M"]
            assert gained == data["drops"][kind]["recovered_M_not_U"]
            paired[arm][kind] = {"lost": lost, "gained": gained, "drop_percentage_points": 100 * (lost - gained) / len(by_window)}
    report["R118"] = {"R_synthetic_inputs_reconstructed": 36, "R_input_mismatches": 0, "R_endpoint_row_mismatches": 0, "R_full_97_position_witnesses_checked": 36, "R_witness_failures": 0, "R_arm": r_stats, "S_arm_saved_row_recount": s_stats, "paired_comparisons": paired, "scope_limit": "Both arms supply the true setting/convention; these data do not validate full blind masked selection or show that K4 is masked"}
    report["read_input_sha256"] = checked_hashes
    a.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "PASS", "out": str(a.out), "read_files": len(checked_hashes), "R118_independent_synthetic_witnesses": 36, "new_K4_runs": 0}))


if __name__ == "__main__":
    main()
