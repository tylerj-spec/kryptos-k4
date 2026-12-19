#!/usr/bin/env python3
"""Independent aggregate recount after answer freeze. Never writes truth, seed or private text."""
import argparse
import collections
import hashlib
import hmac
import json
from pathlib import Path

REC = {"D1", "D2", "D3", "D4", "O3"}
NEG = {"N1", "N2", "N3", "O1", "O2"}
ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def load_a1(d):
    # Independently implement the published encrypt-then-MAC format; no project imports.
    seed = bytes.fromhex((d / "SEED_REVEAL.txt").read_text().strip())
    assert len(seed) == 32
    public = json.loads((d / "challenges.json").read_text())
    assert hashlib.sha256(seed).hexdigest() == public["seed_commitment"]
    blob = (d / "truth.sealed").read_bytes()
    nonce, body, tag = blob[:16], blob[16:-32], blob[-32:]
    derive = lambda label: hmac.new(seed, b"p33/" + label.encode(), hashlib.sha256).digest()
    assert hmac.compare_digest(tag, hmac.new(derive("seal/mac"), nonce + body, hashlib.sha256).digest())
    stream = hashlib.shake_256(derive("seal/enc") + nonce).digest(len(body))
    truth = json.loads(bytes(x ^ y for x, y in zip(body, stream)))
    cby = {r["id"]: r for r in public["challenges"]}
    assert len(cby) == len(public["challenges"]) == len(truth["truths"]) == 450
    assert len({r["id"] for r in truth["truths"]}) == 450
    assert truth["seed_commitment"] == public["seed_commitment"]
    for rec in truth["truths"]:
        canonical = json.dumps(rec, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
        commitment = hashlib.sha256(derive("salt/" + rec["id"]) + canonical).hexdigest()
        assert cby[rec["id"]]["commitment"] == commitment
        assert cby[rec["id"]]["ciphertext"] == rec["ciphertext"]
    return truth

def agree(a, b):
    if not a or not b or len(a) != len(b):
        return 0
    return sum(x == y for x, y in zip(a, b))

def summary(rows):
    selected = [r for r in rows if r["top1"]]
    return {"n": len(rows), "confident_correct": len(selected),
            "literal_exact_all": sum(r["literal"] == 97 for r in rows),
            "registered_exact_all": sum(r["registered"] == 97 for r in rows),
            "scheduled_only_exact_all": sum(r["literal"] != 97 and r["registered"] == 97 for r in rows),
            "literal_exact_within_correct": sum(r["literal"] == 97 for r in selected),
            "registered_exact_within_correct": sum(r["registered"] == 97 for r in selected),
            "registered_ge90_all": sum(r["registered"] >= 90 for r in rows),
            "registered_ge95_all": sum(r["registered"] >= 95 for r in rows),
            "abstain": sum(r["abstain"] for r in rows)}

def a1_recount(d, official):
    truth = load_a1(d)
    doc = json.loads((d / "answers.json").read_text())
    ans = {r["id"]: r for r in doc["answers"]}
    assert len(ans) == len(doc["answers"]) == len(truth["truths"])
    assert set(ans) == {r["id"] for r in truth["truths"]}
    assert doc["challenges_sha256"] == sha(d / "challenges.json")
    rows, negatives = [], []
    for t in truth["truths"]:
        a = ans[t["id"]]
        confident = a.get("confidence", 0) >= .5
        lab = a["family"]
        if t["family"] in REC:
            pt = a.get("plaintext", "")
            literal = agree(pt, t["plaintext"])
            scheduled = agree(pt, t.get("plaintext_scheduled"))
            rows.append({"id": t["id"], "family": t["family"], "condition": t["condition"],
                         "top1": confident and lab == t["family"], "literal": literal,
                         "registered": max(literal, scheduled), "abstain": lab == "ABSTAIN"})
        else:
            assert t["family"] in NEG
            negatives.append({"family": t["family"], "label": lab, "false": confident and lab in REC})
    pooled = summary(rows)
    family = {f: summary([r for r in rows if r["family"] == f]) for f in sorted(REC)}
    condition = {c: summary([r for r in rows if r["condition"] == c]) for c in sorted({r["condition"] for r in rows})}
    o3 = [r for r in rows if r["family"] == "O3"]
    o3condition = {c: summary([r for r in o3 if r["condition"] == c]) for c in sorted({r["condition"] for r in o3})}
    certified = {}
    for f, s in family.items():
        bad_n12 = sum(r["false"] and r["family"] in {"N1", "N2"} and r["label"] == f for r in negatives)
        certified[f] = (s["n"] >= 25 and 5 * s["confident_correct"] >= 4 * s["n"]
                        and 2 * s["registered_exact_within_correct"] >= s["confident_correct"]
                        and s["confident_correct"] > 0 and bad_n12 == 0)
    gates = {"recoverable_count": len(rows) >= 200, "pooled_identification": 5 * pooled["confident_correct"] >= 4 * len(rows),
             "pooled_exact_within_correct": 2 * pooled["registered_exact_within_correct"] >= pooled["confident_correct"],
             "negative_count": len(negatives) >= 200, "negative_false_count": sum(r["false"] for r in negatives) <= 1}
    expected = json.loads(Path(official).read_text())["evaluation"]
    erows = {r["id"]: r for r in expected["rows"]}
    for r in rows:
        assert erows[r["id"]]["letters"] == r["registered"]
        assert erows[r["id"]]["top1"] == r["top1"]
    assert all(expected["family_certification"][f]["certified"] == v for f, v in certified.items())
    assert expected["pooled_standards"]["all_met"] == all(gates.values())
    return {"answers_sha256": sha(d / "answers.json"), "challenges_sha256": sha(d / "challenges.json"),
            "public_commitments_verified": 450, "pooled": pooled, "per_family": family,
            "per_condition": condition, "o3_per_condition": o3condition, "family_certification": certified,
            "pooled_gates": gates, "pooled_all_met": all(gates.values()), "negative_n": len(negatives),
            "negative_false": sum(r["false"] for r in negatives),
            "official_row_metric_disagreements": 0}

def rank_encrypt(pt, params, reset):
    # Algebraic true/reset or ordinary-O3 encryption from specification, no builder import.
    a, lag, primer, mode = params["alphabet"], params["lag"], params["primer"], params["mode"]
    assert len(a) == len(set(a)) == 26 and set(a) == set(ABC)
    assert len(primer) == lag
    ar, br = {"VIG": (1, 1), "VARB": (1, -1), "BEAU": (-1, 1)}[mode]
    p = [a.index(c) for c in pt]
    k = [a.index(c) for c in primer]
    c = []
    for i in range(len(p)):
        block, offset = divmod(i, lag)
        q = k[offset] if block == 0 or (reset and block % 3 == 2) else p[i - lag]
        c.append(a[(ar * p[i] + br * q) % 26])
    return "".join(c)

def ordinary_decrypt(ct, params):
    a, lag, primer, mode = params["alphabet"], params["lag"], params["primer"], params["mode"]
    ar, br = {"VIG": (1, 1), "VARB": (1, -1), "BEAU": (-1, 1)}[mode]
    out = []
    for i, letter in enumerate(ct):
        q = a.index(primer[i]) if i < lag else out[i - lag]
        out.append((ar * (a.index(letter) - br * q)) % 26)
    return "".join(a[v] for v in out)

def x2_recount(d):
    tf = d / "truth.json"
    expected_sha = (d / "truth_sha256.txt").read_text().split()[0]
    assert sha(tf) == expected_sha
    ts = json.loads(tf.read_text())["truths"]
    cs = json.loads((d / "challenges.json").read_text())["challenges"]
    doc = json.loads((d / "answers.json").read_text())
    ans = {r["id"]: r for r in doc["answers"]}
    cby = {r["id"]: r["ciphertext"] for r in cs}
    assert len(ts) == len(cs) == len(ans) == 50
    assert len({r["id"] for r in ts}) == 50 and len(cby) == 50
    assert set(ans) == set(cby) == {r["id"] for r in ts}
    assert doc["challenges_sha256"] == sha(d / "challenges.json")
    per = collections.defaultdict(lambda: {"n": 0, "confident_O3": 0, "confident_any": 0, "equivalent_readings": 0})
    false, reset_audit = [], []
    for t in ts:
        a, p = ans[t["id"]], t["parameters"]
        kind = t["construction"]
        st = per[kind]
        st["n"] += 1
        named = a["family"] in REC and a.get("confidence", 0) >= .5
        o3named = named and a["family"] == "O3"
        literal = agree(a.get("plaintext"), t["plaintext"])
        alt = agree(a.get("plaintext"), t.get("plaintext_scheduled"))
        equivalent = named and max(literal, alt) >= 95
        st["confident_any"] += named
        st["confident_O3"] += o3named
        st["equivalent_readings"] += equivalent
        if kind == "reset_feedback":
            ct = rank_encrypt(t["plaintext"], p, reset=True)
            assert ct == cby[t["id"]]
            wrong = ordinary_decrypt(ct, p)
            assert rank_encrypt(wrong, p, reset=False) == ct
            lag = p["lag"]
            blocks = [{"n": len(t["plaintext"][i:i + lag]),
                       "matches": agree(wrong[i:i + lag], t["plaintext"][i:i + lag])}
                      for i in range(0, 97, lag)]
            assert blocks[0]["matches"] == blocks[0]["n"] and blocks[1]["matches"] == blocks[1]["n"]
            # Directly check error propagation from the independently derived affine recurrence.
            alpha = p["alphabet"]
            actual = [alpha.index(x) for x in t["plaintext"]]
            read = [alpha.index(x) for x in wrong]
            key = [alpha.index(x) for x in p["primer"]]
            ab = {"VIG": 1, "VARB": -1, "BEAU": -1}[p["mode"]]
            error = [(x - y) % 26 for x, y in zip(read, actual)]
            for i in range(lag, 97):
                b, r = divmod(i, lag)
                qdiff = key[r] - actual[i - lag] if b % 3 == 2 else 0
                assert error[i] == (ab * (qdiff - error[i - lag])) % 26
            reset_audit.append({"id": t["id"], "reencryption_verified": True, "derived_error_equation_verified": True})
            if o3named:
                claim = a["claim"]
                ca = ABC if claim["alphabet"] == "AZ" else "".join(dict.fromkeys("KRYPTOS" + ABC))
                assert ca == p["alphabet"] and claim["mode"] == p["mode"] and claim["lag"] == lag
                assert claim["primer"] == p["primer"]
                assert a["plaintext"] == wrong
                assert not equivalent
                false.append({"id": t["id"], "construction": kind, "lag": lag, "mode": p["mode"],
                              "alphabet": claim["alphabet"], "confidence": a["confidence"],
                              "literal_letters": literal, "equivalent": False, "correct_primer_recovered": True,
                              "exactly_matches_wrong_no_reset_decoder": True, "lag_blocks": blocks})
        elif named:
            false.append({"id": t["id"], "construction": kind, "literal_letters": literal, "equivalent": equivalent})
    return {"answers_sha256": sha(d / "answers.json"), "truth_commitment_verified": True,
            "n": len(ts), "per_construction": dict(per), "confident_O3": sum(x["confident_O3"] for x in per.values()),
            "confident_any": sum(x["confident_any"] for x in per.values()),
            "equivalent_readings": sum(x["equivalent_readings"] for x in per.values()),
            "reset_truth_cipher_checks": len(reset_audit), "reset_error_equation_checks": len(reset_audit),
            "false_cases": false}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evaluation-root", type=Path, required=True)
    ap.add_argument("--a1-original-score", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    report = {"scope": "Post-freeze independent aggregate recount only; no public seed/truth/text output; no K4.",
              "script_sha256": sha(__file__),
              "a1": a1_recount(args.evaluation_root / "audit/p33/acceptance/a1", args.a1_original_score),
              "x2": x2_recount(args.evaluation_root / "audit/p38/external/x2")}
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"a1": report["a1"]["pooled"], "o3": report["a1"]["per_family"]["O3"],
                      "o3_conditions": report["a1"]["o3_per_condition"], "x2": report["x2"]}, sort_keys=True))

if __name__ == "__main__":
    main()

