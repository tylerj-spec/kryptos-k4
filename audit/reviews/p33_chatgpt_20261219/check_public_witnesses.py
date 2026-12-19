#!/usr/bin/env python3
"""Independent forward cipher review of public synthetic answer witnesses; no truth/K4 read."""
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
FAMILIES = {"D1", "D2", "D3", "D4", "O3"}

def turn(values, width, clockwise):
    # Explicit ragged rectangle traversals, independent of evaluate.py's sorted coordinates.
    assert isinstance(width, int) and width >= 1
    rows = [values[i:i + width] for i in range(0, len(values), width)]
    if clockwise:
        return [row[col] for col in range(width) for row in reversed(rows) if col < len(row)]
    return [row[col] for col in reversed(range(width)) for row in rows if col < len(row)]

def route(values, widths, clockwise):
    assert type(clockwise) is bool
    out = list(values)
    for width in widths:
        out = turn(out, width, clockwise)
    assert len(out) == len(values)
    return out

def alphabet(spec, word=None):
    if spec == "AZ":
        out = ABC
    elif spec == "KA":
        out = "".join(dict.fromkeys("KRYPTOS" + ABC))
    elif spec == "WORD":
        assert word and all(c in ABC for c in word)
        out = "".join(dict.fromkeys(word + ABC))
    else:
        out = spec
    assert isinstance(out, str) and len(out) == 26 and set(out) == set(ABC)
    return out

def text_valid(s, n):
    return isinstance(s, str) and len(s) == n and set(s) <= set(ABC)

def encrypt(answer):
    fam = answer["family"]
    claim = answer["claim"]
    assert fam in FAMILIES and claim["family"] == fam
    pt = answer["plaintext"]
    assert text_valid(pt, 97)
    omission = claim.get("omit_index")
    full = claim.get("plaintext_full") if omission is not None else pt
    if omission is not None:
        assert type(omission) is int and 0 <= omission < 98 and text_valid(full, 98)
        # All actual omission answers are D1; align their retained full/plain texts explicitly.
        # No unreviewed transposed-omission convention is silently accepted.
        assert fam in {"D1", "D4"}
        assert full[:omission] + full[omission + 1:] == pt
    message = list(full)
    if fam in {"D2", "D3"}:
        message = route(message, claim["widths"], claim["clockwise"])
    if fam == "D2":
        ct = "".join(message)
    else:
        ca = alphabet(claim["alphabet"], claim.get("alphabet_word"))
        pa = alphabet(claim["plain_alphabet"]) if claim.get("plain_alphabet") else ca
        n = len(message)
        if fam in {"D1", "D3"}:
            kw = claim["keyword"]
            assert kw and set(kw) <= set(ABC)
            key = [kw[i % len(kw)] for i in range(n)]
        elif fam == "D4":
            kw = claim["keyword"]
            assert kw and set(kw) <= set(ABC)
            schedule = route(list(range(n)), claim["route_widths"], claim["route_clockwise"])
            key = [kw[i % len(kw)] for i in schedule]
        elif fam == "O3":
            lag, primer = claim["lag"], claim["primer"]
            assert type(lag) is int and 24 <= lag <= 33 and text_valid(primer, lag)
            key = list(primer) + message[:-lag]
        else:
            raise AssertionError("unhandled family")
        if claim.get("slip"):
            i = claim["slip"]["index"]
            assert 0 <= i < n and text_valid(claim["slip"]["letter"], 1)
            key[i] = claim["slip"]["letter"]
        out = []
        for p, k in zip(message, key):
            pr, kr = pa.index(p), ca.index(k)
            mode = claim["mode"]
            assert mode in {"VIG", "VARB", "BEAU"}
            if mode == "VIG":
                cr = pr + kr
            elif mode == "VARB":
                cr = pr - kr
            else:
                cr = kr - pr
            out.append(ca[cr % 26])
        ct = "".join(out)
    if omission is not None:
        ct = ct[:omission] + ct[omission + 1:]
    assert text_valid(ct, 97)
    return ct

def review(label, rel):
    d = ROOT / rel
    cp, ap = d / "challenges.json", d / "answers.json"
    ch, ans = json.loads(cp.read_text()), json.loads(ap.read_text())
    cids = [x["id"] for x in ch["challenges"]]
    aids = [x["id"] for x in ans["answers"]]
    assert len(set(cids)) == len(cids) and len(set(aids)) == len(aids)
    assert set(cids) == set(aids)
    assert ans["challenges_sha256"] == hashlib.sha256(cp.read_bytes()).hexdigest()
    cby = {x["id"]: x["ciphertext"] for x in ch["challenges"]}
    totals = collections.Counter()
    families = {}
    failures = []
    rows = []
    for a in ans["answers"]:
        f = a["family"]
        totals["answers"] += 1
        if f in {"ABSTAIN", "OTHER"}:
            totals["abstain" if f == "ABSTAIN" else "other"] += 1
            rows.append({"id": a["id"], "family": f, "witness": "not applicable"})
            continue
        totals["retained"] += 1
        totals["confident_retained" if a.get("confidence", 0) >= .5 else "below_threshold_retained"] += 1
        families[f] = families.get(f, 0) + 1
        if not a.get("claim"):
            totals["missing_claim"] += 1
            failures.append({"id": a["id"], "reason": "missing claim"})
            continue
        try:
            generated = encrypt(a)
            ok = generated == cby[a["id"]]
            differences = [i for i, (x, y) in enumerate(zip(generated, cby[a["id"]])) if x != y]
            assert ok, str(differences)
        except Exception as exc:
            totals["invalid"] += 1
            failures.append({"id": a["id"], "reason": str(exc) or type(exc).__name__})
            rows.append({"id": a["id"], "family": f, "witness": "invalid"})
            continue
        totals["valid"] += 1
        if a["claim"].get("omit_index") is not None:
            totals["omission_full_text_alignment_valid"] += 1
        rows.append({"id": a["id"], "family": f, "witness": "valid"})
    return {"label": label, "path": rel, "counts": dict(totals), "retained_families": families,
            "challenges_sha256": hashlib.sha256(cp.read_bytes()).hexdigest(),
            "answers_sha256": hashlib.sha256(ap.read_bytes()).hexdigest(), "failures": failures, "rows": rows}

def main():
    reports = [review("a1", "audit/p33/acceptance/a1"), review("x2", "audit/p38/external/x2")]
    output = {"scope": "Public synthetic ciphertexts and frozen answers only; no acceptance truth, seed or K4.",
              "method": "Independent standard-library forward encryption; no imports of project cipher code.",
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "reports": reports,
              "interpretation": "A valid forward witness shows compatibility with a claimed cipher/key, not true plaintext or historical method."}
    (OUT / "public_witness_checks.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps([{"label": r["label"], "counts": r["counts"], "failures": r["failures"]} for r in reports], sort_keys=True))
    assert all(not r["failures"] for r in reports)

if __name__ == "__main__":
    main()

