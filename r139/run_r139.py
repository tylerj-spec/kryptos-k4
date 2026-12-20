#!/usr/bin/env python3
"""R139 runner (development only; no K4): R138 version 2 for the true-B condition (8 restarts x 12,000 sweeps), then the
joint stage (4 restarts x 20,000 sweeps) for lines that pass. Same frozen solver r138/wpt.cpp; new seeds."""
import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "r139"
SRC = ROOT / "r138" / "wpt.cpp"
OUT = HERE / "out"
DATA = ROOT / "k4kit/data"
BIN = OUT / "wpt"
sys.path.insert(0, str(ROOT / "r94"))
sys.path.insert(0, str(ROOT / "k4kit/r30"))
import reference as RX  # noqa: E402  R94's RX2-O reference (no file reads)
from r30lib import AZ, chain_key, encrypt  # noqa: E402

COMMON = ["8", None, "0.2", "3", "1.0", "0.0", "3", "9", "0.5", "1.0"]   # replicas, sweeps, Tmin, Tmax, lambda, pword, minlen, maxlen, pgibbs, gtemp
CAPS = {"conditional": 3600, "joint": 3000}
BARS = {"A": (44, 48), "B": (18, 20)}
csv = lambda v: ",".join(str(x) for x in v)  # noqa: E731
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()  # noqa: E731


def inverse(w):
    inv = [0] * 26
    for x, y in enumerate(w):
        inv[y] = x
    return inv


def panel_a():
    truth = json.loads((ROOT / "r94/inputs/PANEL_TRUTH.json").read_text())
    rows = []
    for cid in sorted(truth):
        t = truth[cid]
        ein, eout, n, r, h, d1, d2 = t["label"]
        s1, s2 = RX.shifts(len(t["ct"]), n, r, h, d1, d2)
        c = "".join(chr(65 + RX.IDX[eout][ch]) for ch in t["ct"])
        rows.append({"id": cid, "ct": c, "al": s1, "be": s2, "d": [(a - b) % 26 for a, b in zip(s1, s2)],
                     "pmap": RX.ALPH[ein], "A": t["W1"], "B": inverse(t["W2"]), "pt": t["pt"], "cell": t["cell"]})
    return rows


def panel_b():
    bases = json.loads((DATA / "reference_messages.json").read_text())["calibration"]
    rng = random.Random(30009)                       # identical to the R30/L109 generator; U0-U7 = L109
    rows = []
    for i, p in enumerate(bases[:20]):
        pa, ca = list(AZ), list(AZ)
        rng.shuffle(pa)
        rng.shuffle(ca)
        k = chain_key(rng.randrange(10 ** 5), 5)
        ct = encrypt(p, k, pa, ca)
        rows.append({"id": f"U{i}", "ct": ct, "al": [0] * 97, "be": [0] * 97, "d": [(-x) % 26 for x in k], "pmap": AZ,
                     "A": [pa.index(ch) for ch in AZ], "B": [ca.index(ch) for ch in AZ], "pt": p, "cell": "all"})
    return rows


def line(row, seed, with_truth):
    cols = [row["id"], row["ct"], csv(row["al"]), csv(row["be"]), csv(row["d"]), row["pmap"], str(seed)]
    if with_truth:
        cols += [csv(row["A"]), csv(row["B"])]
    return "\t".join(cols)


def decrypt(row, A, B):
    ai = inverse(A)
    return "".join(row["pmap"][(ai[(B[(ord(c) - 65 + b) % 26] + d) % 26] - a) % 26]
                   for c, a, b, d in zip(row["ct"], row["al"], row["be"], row["d"]))


def run(stage, name, lines, extra, deadline):
    """Two worker processes over interleaved lines; returns parsed rows or None when the stage cap is hit."""
    procs, outs = [], []
    for w in range(2):
        inp, out = OUT / f"{name}.in{w}.tsv", OUT / f"{name}.out{w}.tsv"
        inp.write_text("\n".join(lines[w::2]) + "\n")
        outs.append(out)
        procs.append(subprocess.Popen([str(BIN), str(DATA / "quad_log10.f32"), str(DATA / "word_model_orth.tsv"), str(inp), str(out)] + extra))
    for p in procs:
        left = deadline - time.time()
        try:
            p.wait(timeout=max(1, left))
        except subprocess.TimeoutExpired:
            for q in procs:
                q.kill()
            return None
        if p.returncode != 0:
            raise SystemExit(f"{name}: solver exit {p.returncode}")
    rows = []
    for o in outs:
        rows += [ln.rstrip("\n").split("\t") for ln in o.read_text().splitlines() if ln.strip()]
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    subprocess.run(["g++", "-std=c++17", "-O3", "-march=native", str(SRC), "-o", str(BIN)], check=True)
    panels = {"A": panel_a(), "B": panel_b()}
    for key, rows in panels.items():     # the encoding must reproduce every true plaintext exactly
        assert all(decrypt(r, r["A"], r["B"]) == r["pt"] for r in rows), key
    res = {"schema": "r139-results-v1", "source_sha256": sha(SRC), "lines": {}}
    for key, rows in panels.items():
        L = res["lines"][key] = {"n": len(rows)}
        L["stage1"] = "R138 PASS (not rerun)"
        # Stage 2: conditional, one true permutation supplied; 4 restarts x 6,000 sweeps
        t0 = time.time()
        L["stage2"] = {}
        ok = True
        for fz, cond in ((2, "true_B"),):
            lines = [line(r, 139_000_000 + {"A": 0, "B": 500_000}[key] + ci * 100 + rs, True)
                     for ci, r in enumerate(rows) for rs in range(8)]
            out = run(2, f"{key}2v2_{cond}", lines, COMMON[:1] + ["12000"] + COMMON[2:] + [str(fz), "0"], t0 + CAPS["conditional"])
            if out is None:
                L["stage2"][cond] = "INCOMPLETE"
                ok = False
                break
            best = {}
            for o in out:
                if o[0] not in best or float(o[1]) > float(best[o[0]][1]):
                    best[o[0]] = o
            by = {r["id"]: r for r in rows}
            corr = {cid: sum(a == b for a, b in zip(o[2], by[cid]["pt"])) for cid, o in best.items()}
            cells = {}
            for cid, c in corr.items():
                cells.setdefault(by[cid]["cell"], []).append(c >= 95)
            need, total = BARS[key]
            cell_ok = all(sum(v) >= len(v) - 1 for v in cells.values()) if key == "A" else True
            passed = sum(c >= 95 for c in corr.values()) >= need and len(corr) == total and cell_ok
            L["stage2"][cond] = {"recovered_ge95": sum(c >= 95 for c in corr.values()), "of": len(corr),
                                 "per_cell": {k: [sum(v), len(v)] for k, v in sorted(cells.items())}, "pass": passed,
                                 "correct": corr, "best_score": {cid: float(o[1]) for cid, o in best.items()}}
            ok = ok and passed
        if not ok:
            continue
        # Stage 3: joint, structure/key supplied; outputs hashed before truth is read
        t0 = time.time()
        lines = [line(r, 139_900_000 + {"A": 0, "B": 50_000}[key] + ci * 10 + rs, False) for ci, r in enumerate(rows) for rs in range(4)]
        out = run(3, f"{key}3_joint", lines, COMMON[:1] + ["20000"] + COMMON[2:] + ["0", "0"], t0 + CAPS["joint"])
        if out is None:
            L["stage3"] = "INCOMPLETE"
            continue
        hashes = {p.name: sha(p) for p in sorted(OUT.glob(f"{key}3_joint.out*.tsv"))}
        by = {r["id"]: r for r in rows}
        bestj = {}
        for o in out:
            if o[0] not in bestj or float(o[1]) > float(bestj[o[0]][1]):
                bestj[o[0]] = o
        out = list(bestj.values())
        corr = {o[0]: sum(a == b for a, b in zip(o[2], by[o[0]]["pt"])) for o in out}
        need, total = BARS[key]
        L["stage3"] = {"output_sha256_before_truth": hashes, "recovered_ge95": sum(c >= 95 for c in corr.values()),
                       "of": len(corr), "pass": sum(c >= 95 for c in corr.values()) >= need, "correct": corr,
                       "best_score": {o[0]: float(o[1]) for o in out}}
    (HERE / "RESULTS.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: {s: (v[s] if isinstance(v.get(s), str) else {kk: vv for kk, vv in v[s].items() if kk in ("pass", "recovered_ge95", "of")}
                          if isinstance(v.get(s), dict) and s != "stage2" else
                          ({c: {kk: vv for kk, vv in x.items() if kk in ("pass", "recovered_ge95", "of")} if isinstance(x, dict) else x
                            for c, x in v[s].items()} if s == "stage2" else v.get(s))) for s in ("stage1", "stage2", "stage3") if s in v}
                      for k, v in res["lines"].items()}, indent=1))


if __name__ == "__main__":
    main()
