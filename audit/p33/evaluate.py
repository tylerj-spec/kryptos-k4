#!/usr/bin/env python3
"""P33 evaluator (audit/p33/DESIGN.md sections 4 and 9). Synthetic only; reads no K4 file.

Independence: every cipher here is written again from its definition, with a different formulation from
audit/p32/grammar.py and audit/p33/builder.py, and this file imports neither. Only the seed and commitment helpers
(sealing.py) are shared. The evaluator:
  1. opens the truth (clear truth.json for development builds; truth.sealed + the seed for sealed builds) and checks
     the seed commitment and every per-challenge commitment against challenges.json;
  2. re-encrypts every truth record with its own ciphers and requires the published ciphertext (a builder audit);
  3. scores a frozen answers file: family, letters, exact recovery, re-encryption witnesses (encrypting the solver's
     plaintext with the solver's claimed workflow, again with its own ciphers), abstention and confident errors;
  4. reports Wilson 95% intervals, the negatives' one-sided 95% upper bound, family certification and the pooled
     standards, with the thresholds given on the command line (PREREGISTRATION.md freezes them).

Usage
  python3 -I audit/p33/evaluate.py --challenges C.json (--truth T.json | --sealed T.sealed (--seed-env P33_SEED | --seed-file F) |
      --sealed T.sealed --dev-seed NAME) [--answers A.json --c-star 0.9] [--out EVAL.json] [--write-truth OUT.json]
"""
import argparse
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sealing as S  # noqa: E402

LET = [chr(65 + i) for i in range(26)]
LETTERS = "".join(LET)
# Scoring strata of each registered menu: (recoverable families, negatives/confusers). Menu 2 (DESIGN 9.7) scores
# the running-key constructions O1/O2 as confusers: on them the right answer is OTHER or ABSTAIN.
STRATA = {
    "p33-dev-menu-1": (("D1", "D2", "D3", "D4", "O1", "O2", "O3"), ("N1", "N2", "N3")),
    "p33-dev-menu-2": (("D1", "D2", "D3", "D4", "O3"), ("N1", "N2", "N3", "O1", "O2")),
}
RECOVERABLE, NEGATIVE = STRATA["p33-dev-menu-1"]          # menu-1 names, kept for older callers
LABELS = RECOVERABLE + ("OTHER", "ABSTAIN")


def strata(menu):
    """(recoverable, negative, valid labels) of a registered menu id."""
    rec, neg = STRATA[menu]
    return rec, neg, rec + ("OTHER", "ABSTAIN")


# ---------------------------------------------------------------- independent ciphers
def alpha_from_word(word):
    return "".join(dict.fromkeys(word.upper() + LETTERS))


def resolve_alphabet(spec, word=None):
    if spec == "AZ":
        return LETTERS
    if spec == "KA":
        return alpha_from_word("KRYPTOS")
    if spec == "WORD":
        return alpha_from_word(word)
    if isinstance(spec, str) and len(spec) == 26 and sorted(spec) == LET:
        return spec
    raise ValueError(f"bad alphabet {spec!r}")


def tab(p, k, mode, pa, ca):
    """One letter through the tableau. Ranks: x = rank of p in pa, y = rank of k in ca (key alphabet = cipher)."""
    x, y = pa.find(p), ca.find(k)
    if x < 0 or y < 0:
        raise ValueError("letter outside alphabet")
    z = {"VIG": x + y, "VARB": x - y, "BEAU": y - x}[mode]
    return ca[z % 26]


def turn_order(n, w, cw):
    """Positions of an n-letter text written in rows of w (short last row) in quarter-turn reading order."""
    cells = [(p % w, p // w, p) for p in range(n)]
    if cw:
        cells.sort(key=lambda t: (t[0], -t[1]))
    else:
        cells.sort(key=lambda t: (-t[0], t[1]))
    return [t[2] for t in cells]


def turns(text, widths, cw):
    for w in widths:
        text = "".join(text[p] for p in turn_order(len(text), w, cw))
    return text


def keystream(claim, pt_for_tableau, n):
    fam = claim["family"]
    if fam in ("D1", "D3"):
        w = claim["keyword"]
        return [w[i % len(w)] for i in range(n)]
    if fam == "D4":
        w = claim["keyword"]
        idx = list(range(n))
        for width in claim["route_widths"]:
            order = turn_order(n, width, claim["route_clockwise"])
            idx = [idx[p] for p in order]
        return [w[idx[i] % len(w)] for i in range(n)]
    if fam in ("O1", "O2"):
        kt = claim["key_text"]
        if len(kt) < n:
            raise ValueError("key text too short")
        return list(kt[:n])
    if fam == "O3":
        primer, L = claim["primer"], claim["lag"]
        if len(primer) != L:
            raise ValueError("primer length != lag")
        return [primer[i] if i < L else pt_for_tableau[i - L] for i in range(n)]
    if fam == "N1":
        return list(claim["pad"][:n])
    raise ValueError(fam)


def encrypt_claim(claim, pt):
    """Ciphertext of `pt` (98 letters when the claim has an omission, else 97) under a claimed in-menu workflow."""
    fam = claim["family"]
    text = pt
    if fam in ("D2", "D3"):
        text = turns(text, claim["widths"], claim["clockwise"])
    if fam != "D2":
        ca = resolve_alphabet(claim["alphabet"], claim.get("alphabet_word"))
        pa = resolve_alphabet(claim["plain_alphabet"]) if claim.get("plain_alphabet") else ca
        ks = keystream(claim, text, len(text))
        slip = claim.get("slip")
        if slip:
            ks[slip["index"]] = slip["letter"]
        text = "".join(tab(p, k, claim["mode"], pa, ca) for p, k in zip(text, ks))
    if claim.get("omit_index") is not None:
        x = claim["omit_index"]
        text = text[:x] + text[x + 1:]
    return text


def square(word):
    out = []
    for c in (word.upper().replace("J", "I") + LETTERS.replace("J", "")):
        if c not in out:
            out.append(c)
    return out


def playfair_digraphs(pt):
    """Standard preparation: J -> I; split doubled letters of a pair with X (Q for XX); final single gets X."""
    q, out = list(pt.replace("J", "I")), []
    while q:
        a = q.pop(0)
        if not q:
            out.append(a + "X")
        elif q[0] == a:
            out.append(a + ("Q" if a == "X" else "X"))
        else:
            out.append(a + q.pop(0))
    return "".join(out)


def enc_n3(params, pt):
    t = params["n3_type"]
    if t == "columnar":
        kw = params["keyword"]
        cols = sorted(range(len(kw)), key=lambda i: (kw[i], i))
        return "".join("".join(pt[r] for r in range(c, len(pt), len(kw))) for c in cols)
    if t == "porta":
        kw, out = params["keyword"], []
        for i, p in enumerate(pt):
            g = (ord(kw[i % len(kw)]) - 65) >> 1
            v = ord(p) - 65
            out.append(chr(65 + (13 + (v + g) % 13 if v <= 12 else (v - g - 13) % 13)))
        return "".join(out)
    if t == "progressive":
        kw, st = params["keyword"], params["step"]
        return "".join(chr(65 + (ord(p) + ord(kw[i % len(kw)]) - 130 + st * (i // len(kw))) % 26)
                       for i, p in enumerate(pt))
    if t == "bifid":
        sq = square(params["keyword"])
        pos = {c: divmod(i, 5) for i, c in enumerate(sq)}
        q = pt.replace("J", "I")
        out = []
        per = params["period"]
        for b in range(0, len(q), per):
            blk = q[b:b + per]
            line = [pos[c][0] for c in blk] + [pos[c][1] for c in blk]
            out += [sq[5 * line[j] + line[j + 1]] for j in range(0, len(line), 2)]
        return "".join(out)
    if t == "hill2":
        a, b, c, d = params["matrix"]
        out = []
        for i in range(0, 96, 2):
            u, v = ord(pt[i]) - 65, ord(pt[i + 1]) - 65
            out += [chr(65 + (a * u + b * v) % 26), chr(65 + (c * u + d * v) % 26)]
        return "".join(out) + params["null"]
    if t == "playfair":
        sq = square(params["keyword"])
        pos = {c: divmod(i, 5) for i, c in enumerate(sq)}
        prep = params["prepared"]
        if prep != playfair_digraphs(pt)[:96]:
            raise ValueError("playfair preparation differs from the plaintext")
        out = []
        for i in range(0, 96, 2):
            (r1, c1), (r2, c2) = pos[prep[i]], pos[prep[i + 1]]
            if r1 == r2:
                out += [sq[5 * r1 + (c1 + 1) % 5], sq[5 * r2 + (c2 + 1) % 5]]
            elif c1 == c2:
                out += [sq[5 * ((r1 + 1) % 5) + c1], sq[5 * ((r2 + 1) % 5) + c2]]
            else:
                out += [sq[5 * r1 + c2], sq[5 * r2 + c1]]
        return "".join(out) + params["null"]
    raise ValueError(t)


def truth_claim(rec):
    """The truth record's parameters in the claim schema."""
    p = dict(rec["params"])
    c = {"family": rec["family"]}
    for k in ("keyword", "widths", "clockwise", "route_widths", "route_clockwise", "key_text", "lag", "primer",
              "mode", "pad", "plain_alphabet", "omit_index", "alphabet_word"):
        if k in p:
            c[k] = p[k]
    if "alphabet" in p:
        c["alphabet"] = p["alphabet"]
    if "slip" in p:
        c["slip"] = {"index": p["slip"]["index"], "letter": p["slip"]["letter"]}
    return c


def reencrypt_truth(rec):
    fam = rec["family"]
    if fam == "N2":
        return rec["ciphertext"]
    if fam == "N3":
        return enc_n3(rec["params"], rec["plaintext"])
    return encrypt_claim(truth_claim(rec), rec.get("plaintext_full") or rec["plaintext"])


# ---------------------------------------------------------------- statistics
def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def cp_upper(k, n, alpha=0.05):
    """One-sided Clopper-Pearson upper bound: the p with P(X <= k; n, p) = alpha."""
    if n == 0:
        return None
    if k >= n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        cdf = sum(math.comb(n, i) * mid ** i * (1 - mid) ** (n - i) for i in range(k + 1))
        if cdf > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def rate(k, n):
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "rate": (k / n if n else None), "wilson95": [lo, hi]}


# ---------------------------------------------------------------- truth handling
def open_truth(args, challenges):
    if args.truth:
        truth = json.loads(Path(args.truth).read_text())
        seed = S.dev_seed(truth["dev_seed_name"]) if truth.get("seed_kind") == "dev" else None
        if seed is None and args.dev_seed:
            seed = S.dev_seed(args.dev_seed)
    else:
        if args.seed_env:
            seed = S.seed_from_hex(os.environ.get(args.seed_env, ""))
        elif args.seed_file:
            seed = S.seed_from_hex(Path(args.seed_file).read_text())
        else:
            seed = S.dev_seed(args.dev_seed)
        truth = json.loads(S.unseal(seed, Path(args.sealed).read_bytes()))
    if seed is None:
        raise SystemExit("cannot verify commitments without the seed")
    if S.seed_commitment(seed) != challenges["seed_commitment"] or truth["seed_commitment"] != challenges["seed_commitment"]:
        raise SystemExit("seed commitment mismatch")
    pub = {c["id"]: c for c in challenges["challenges"]}
    if len(pub) != len(truth["truths"]):
        raise SystemExit("truth and challenges differ in size")
    for rec in truth["truths"]:
        c = pub.get(rec["id"])
        if c is None or c["ciphertext"] != rec["ciphertext"]:
            raise SystemExit(f"ciphertext mismatch for {rec['id']}")
        if S.commitment(seed, rec["id"], rec) != c["commitment"]:
            raise SystemExit(f"commitment mismatch for {rec['id']}")
    return truth


def builder_audit(truth):
    bad = []
    for rec in truth["truths"]:
        try:
            ok = reencrypt_truth(rec) == rec["ciphertext"] and len(rec["ciphertext"]) == 97
            if ok and rec.get("plaintext_scheduled"):
                c = truth_claim(rec)
                c.pop("slip", None)
                ok = encrypt_claim(c, rec["plaintext_scheduled"]) == rec["ciphertext"]
        except Exception as e:  # noqa: BLE001
            ok = False
            rec = dict(rec, _err=str(e))
        if not ok:
            bad.append(rec["id"])
    return {"records": len(truth["truths"]), "reencrypted_exactly": len(truth["truths"]) - len(bad), "failures": bad}


# ---------------------------------------------------------------- scoring
def agree(a, b):
    if not a or not b or len(a) != len(b):
        return 0
    return sum(x == y for x, y in zip(a, b))


def aligned_key(rec):
    kt = rec["params"].get("key_text")
    if kt is None:
        return None
    x = rec["params"].get("omit_index")
    return kt if x is None else kt[:x] + kt[x + 1:]


def score_one(rec, ans, c_star):
    fam = rec["family"]
    RECOVERABLE, _, LABELS = strata(rec["menu"])  # noqa: N806
    lab = ans.get("family", "ABSTAIN") if ans else "ABSTAIN"
    if lab not in LABELS:
        lab = "ABSTAIN"
    conf = float(ans.get("confidence", 0.0)) if ans else 0.0
    ranking = (ans.get("ranking") or [lab]) if ans else ["ABSTAIN"]
    pt = (ans.get("plaintext") or "") if ans else ""
    # An identification counts only when it is made with confidence >= c* (DESIGN 9.7): otherwise c* could be set
    # above every answer and the confident-false standard on negatives would be empty. top1_any ignores confidence.
    out = {"id": rec["id"], "family": fam, "condition": rec["condition"], "label": lab, "confidence": conf,
           "confident": conf >= c_star, "top1": lab == fam and conf >= c_star, "top1_any": lab == fam,
           "top3": fam in ranking[:3]}
    if fam in RECOVERABLE:
        letters = agree(pt, rec["plaintext"])
        role = "plaintext"
        alt = rec.get("plaintext_scheduled")
        if alt and agree(pt, alt) > letters:
            letters, role = agree(pt, alt), "scheduled-key reading (slip rule)"
        key = aligned_key(rec)
        if fam in ("O1", "O2") and key and agree(pt, key) > letters:
            letters, role = agree(pt, key), "key_text (pair rule)"
        out.update({"letters": letters, "exact": letters == 97, "ge95": letters >= 95, "ge90": letters >= 90,
                    "stream": role})
    witness = False
    claim = (ans or {}).get("claim")
    if claim and lab in RECOVERABLE and claim.get("family") == lab:
        try:
            full = claim.get("plaintext_full") if claim.get("omit_index") is not None else pt
            witness = encrypt_claim(claim, full) == rec["ciphertext"] and len(pt) == 97
        except Exception:  # noqa: BLE001
            witness = False
    out["witness_valid"] = witness
    out["abstain"] = lab == "ABSTAIN"
    out["confident_wrong"] = out["confident"] and lab in RECOVERABLE and lab != fam
    return out


def summarize(rows, sel):
    r = [x for x in rows if sel(x)]
    n = len(r)
    d = {"n": n, "top1": rate(sum(x["top1"] for x in r), n), "top1_any": rate(sum(x["top1_any"] for x in r), n),
         "top3": rate(sum(x["top3"] for x in r), n),
         "abstain": rate(sum(x["abstain"] for x in r), n), "confident_wrong": rate(sum(x["confident_wrong"] for x in r), n),
         "witness_valid": rate(sum(x["witness_valid"] for x in r), n)}
    if r and "letters" in r[0]:
        correct = [x for x in r if x["top1"]]
        d.update({"exact": rate(sum(x["exact"] for x in r), n), "ge95": rate(sum(x["ge95"] for x in r), n),
                  "ge90": rate(sum(x["ge90"] for x in r), n),
                  "exact_within_top1": rate(sum(x["exact"] for x in correct), len(correct)),
                  "median_letters": sorted(x["letters"] for x in r)[n // 2]})
    return d


def evaluate(truth, answers, c_star, th):
    RECOVERABLE, NEGATIVE, _ = strata(truth["menu"])  # noqa: N806
    if any(r["menu"] != truth["menu"] for r in truth["truths"]):
        raise SystemExit("truth records disagree with the build's menu")
    amap = {a["id"]: a for a in answers.get("answers", [])}
    rows = [score_one(rec, amap.get(rec["id"]), c_star) for rec in truth["truths"]]
    fams = sorted({x["family"] for x in rows})
    res = {"c_star": c_star, "thresholds": th, "strata": {"recoverable": list(RECOVERABLE), "negative": list(NEGATIVE)},
           "per_family": {f: summarize(rows, lambda x, f=f: x["family"] == f) for f in fams}}
    conds = sorted({x["condition"] for x in rows if x["family"] in RECOVERABLE})
    res["per_condition"] = {c: summarize(rows, lambda x, c=c: x["family"] in RECOVERABLE and x["condition"] == c)
                            for c in conds}
    res["pooled_recoverable"] = summarize(rows, lambda x: x["family"] in RECOVERABLE)
    neg = [x for x in rows if x["family"] in NEGATIVE]
    cf = [x for x in neg if x["confident"] and x["label"] in RECOVERABLE]
    res["negatives"] = {"n": len(neg), "confidently_false": len(cf), "ids": [x["id"] for x in cf],
                        "one_sided_95_upper": cp_upper(len(cf), len(neg))}
    cert = {}
    for f in RECOVERABLE:
        s = res["per_family"].get(f)
        if not s:
            continue
        n12 = [x for x in neg if x["family"] in ("N1", "N2") and x["confident"] and x["label"] == f]
        ok = (s["n"] >= th["family_min_n"] and s["top1"]["rate"] >= th["top1"]
              and (s["exact_within_top1"]["rate"] or 0) >= th["exact_within_top1"] and not n12)
        cert[f] = {"certified": bool(ok), "n": s["n"], "top1": s["top1"], "exact_within_top1": s["exact_within_top1"],
                   "confident_N1N2_as_family": len(n12)}
    res["family_certification"] = cert
    pr = res["pooled_recoverable"]
    res["pooled_standards"] = {
        "recoverable_n": pr["n"], "recoverable_n_ok": pr["n"] >= th["recoverable_min_n"],
        "top1_ok": (pr["top1"]["rate"] or 0) >= th["top1"],
        "exact_within_top1_ok": (pr["exact_within_top1"]["rate"] or 0) >= th["exact_within_top1"],
        "negatives_n_ok": len(neg) >= th["negatives_min_n"],
        "confident_false_ok": len(cf) <= th["max_confident_false"],
    }
    res["pooled_standards"]["all_met"] = all(res["pooled_standards"][k] for k in res["pooled_standards"] if k.endswith("_ok"))
    res["rows"] = rows
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--challenges", required=True)
    ap.add_argument("--truth")
    ap.add_argument("--sealed")
    ap.add_argument("--seed-env")
    ap.add_argument("--seed-file")
    ap.add_argument("--dev-seed")
    ap.add_argument("--answers")
    ap.add_argument("--c-star", type=float, default=None)
    ap.add_argument("--top1", type=float, default=0.80)
    ap.add_argument("--exact-within-top1", type=float, default=0.50)
    ap.add_argument("--family-min-n", type=int, default=25)
    ap.add_argument("--recoverable-min-n", type=int, default=200)
    ap.add_argument("--negatives-min-n", type=int, default=200)
    ap.add_argument("--max-confident-false", type=int, default=1)
    ap.add_argument("--out")
    ap.add_argument("--write-truth")
    a = ap.parse_args(argv)
    if not a.truth and not a.sealed:
        raise SystemExit("give --truth or --sealed")
    challenges = json.loads(Path(a.challenges).read_text())
    truth = open_truth(a, challenges)
    audit = builder_audit(truth)
    report = {"schema": "p33-evaluation-v1", "menu": challenges["menu"], "seed_commitment": challenges["seed_commitment"],
              "builder_audit": audit}
    if a.answers:
        if a.c_star is None:
            raise SystemExit("--c-star is required when scoring answers")
        answers = json.loads(Path(a.answers).read_text())
        th = {"top1": a.top1, "exact_within_top1": a.exact_within_top1, "family_min_n": a.family_min_n,
              "recoverable_min_n": a.recoverable_min_n, "negatives_min_n": a.negatives_min_n,
              "max_confident_false": a.max_confident_false}
        report["answers_solver"] = answers.get("solver")
        report["evaluation"] = evaluate(truth, answers, a.c_star, th)
    if a.out:
        Path(a.out).write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    if a.write_truth:
        Path(a.write_truth).write_text(json.dumps(truth, indent=1, sort_keys=True) + "\n")
    print(f"builder audit: {audit['reencrypted_exactly']}/{audit['records']} truth records re-encrypt exactly"
          + (f"; FAILURES {audit['failures']}" if audit["failures"] else ""))
    if "evaluation" in report:
        e = report["evaluation"]
        pr = e["pooled_recoverable"]
        print(f"pooled recoverable n={pr['n']} top1={pr['top1']['k']}/{pr['n']} exact={pr['exact']['k']}/{pr['n']}; "
              f"negatives confidently false {e['negatives']['confidently_false']}/{e['negatives']['n']}; "
              f"standards met: {e['pooled_standards']['all_met']}")
    return 1 if audit["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
