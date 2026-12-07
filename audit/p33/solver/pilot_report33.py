#!/usr/bin/env python3
"""P33 pilot summary (development data only): per-family recovery when the family is given ("known-family
capability"), and each family solver's score distribution on true members versus N1/N2/N3.

  python3 -I audit/p33/solver/pilot_report33.py FEATURES.jsonl TRUTH.json [O1_JSONL ...]
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classify33 as C  # noqa: E402


def agree(a, b):
    return sum(x == y for x, y in zip(a or "", b or ""))


def aligned_key(rec):
    kt = rec["params"].get("key_text")
    if kt is None:
        return None
    x = rec["params"].get("omit_index")
    return kt if x is None else kt[:x] + kt[x + 1:]


def load(features, truth, o1_files):
    feats = {}
    for line in Path(features).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            feats[r["id"]] = r
    for f in o1_files:
        for line in Path(f).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r["id"] in feats:
                    feats[r["id"]]["o1"] = r
    tr = {r["id"]: r for r in json.loads(Path(truth).read_text())["truths"]}
    return feats, tr


def main():
    feats, tr = load(sys.argv[1], sys.argv[2], sys.argv[3:])
    own = {"D1": "D1", "D2": "D2", "D3": "D3", "D4": "D4", "O3": "O3"}
    if any("o1" in r for r in feats.values()):
        own.update({"O1": "O1", "O2": "O1"})
    print("Known-family capability (the family's own solver; letters out of 97)")
    for fam, sol in own.items():
        rows = []
        for cid, rec in tr.items():
            if rec["family"] != fam or cid not in feats:
                continue
            cands = C.family_cands(feats[cid])
            if sol not in cands:
                continue
            pt = cands[sol]["plaintext"]
            n = max(agree(pt, rec["plaintext"]), agree(pt, rec.get("plaintext_scheduled")))   # slip rule (9.7)
            k = aligned_key(rec)
            if fam in ("O1", "O2") and k:
                n = max(n, agree(pt, k))
            rows.append((n, rec["condition"]))
        if not rows:
            print(f"  {fam}: no candidates")
            continue
        ns = sorted(n for n, _ in rows)
        exact = sum(n == 97 for n in ns)
        ge95 = sum(n >= 95 for n in ns)
        byc = {}
        for n, c in rows:
            byc.setdefault(c.split(":")[0], []).append(n)
        cond = ", ".join(f"{c} {sum(x == 97 for x in v)}/{len(v)}" for c, v in sorted(byc.items()))
        print(f"  {fam} via {sol}: n={len(ns)} exact {exact} (>=95: {ge95}) median {ns[len(ns) // 2]} | exact by "
              f"condition: {cond}")
    print("\nScore per family solver (per quadgram, log10): members vs negatives")
    fams = ("D1", "D2", "D3", "D4", "O3") + (("O1",) if "O1" in own else ())
    for sol in fams:
        groups = {}
        for cid, rec in tr.items():
            if cid not in feats:
                continue
            cands = C.family_cands(feats[cid])
            if sol not in cands:
                continue
            g = rec["family"] if rec["family"] in ("N1", "N2", "N3", "O1", "O2") and own.get(rec["family"]) != sol \
                else ("member" if own.get(rec["family"]) == sol else "other")
            groups.setdefault(g, []).append(cands[sol]["score"])
        txt = "; ".join(f"{g} n={len(v)} med {statistics.median(v):.2f} [{min(v):.2f}, {max(v):.2f}]"
                        for g, v in sorted(groups.items()))
        print(f"  {sol}: {txt}")
    groups = {}
    for cid, rec in tr.items():
        c = feats.get(cid, {}).get("cands", {}).get("O3", {})
        if "lm6" in c:
            g = "member" if rec["family"] == "O3" else rec["family"]
            groups.setdefault(g, []).append(c["lm6"])
    if groups:
        print("  O3 order-6 score per letter: " + "; ".join(
            f"{g} n={len(v)} med {statistics.median(v):.3f} [{min(v):.3f}, {max(v):.3f}]" for g, v in sorted(groups.items())))


if __name__ == "__main__":
    main()
