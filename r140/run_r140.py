#!/usr/bin/env python3
"""R140 runner (development only; no K4): funnel diagnostic for the joint two-permutation search. The frozen R138 solver
starts from the true pair with k entries of each permutation displaced and searches both freely (12,000 sweeps).
Panels are built exactly as in r139/run_r139.py."""
import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "r140"
SRC = ROOT / "r138" / "wpt.cpp"
OUT = HERE / "out"
DATA = ROOT / "k4kit/data"
BIN = OUT / "wpt"
sys.path.insert(0, str(ROOT / "r94"))
sys.path.insert(0, str(ROOT / "k4kit/r30"))
import reference as RX  # noqa: E402  R94's RX2-O reference (no file reads)
from r30lib import AZ, chain_key, encrypt  # noqa: E402

ARGS = ["8", "12000", "0.2", "3", "1.0", "0.0", "3", "9", "0.5", "1.0", "0", "1"]   # R139 settings; freeze 0; init 1
KS = [2, 4, 6, 8, 10, 13]
CAP_WALL = 5100                     # solver deadline inside the 5,400 s registered cap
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


def decrypt(row, A, B):
    ai = inverse(A)
    return "".join(row["pmap"][(ai[(B[(ord(c) - 65 + b) % 26] + d) % 26] - a) % 26]
                   for c, a, b, d in zip(row["ct"], row["al"], row["be"], row["d"]))


def displace(perm, k, rng):
    """Move exactly k entries: a derangement of the values at k randomly chosen positions."""
    p = list(perm)
    idx = rng.sample(range(26), k)
    vals = [p[i] for i in idx]
    while True:
        new = vals[:]
        rng.shuffle(new)
        if all(a != b for a, b in zip(new, vals)):
            break
    for i, v in zip(idx, new):
        p[i] = v
    assert sorted(p) == list(range(26)) and sum(a != b for a, b in zip(p, perm)) == k
    return p


def main():
    OUT.mkdir(exist_ok=True)
    subprocess.run(["g++", "-std=c++17", "-O3", "-march=native", str(SRC), "-o", str(BIN)], check=True)
    truth_scores = {k: {c: v["truth_score"] for c, v in json.loads((ROOT / "r138/RESULTS.json").read_text())["lines"][k]
                        ["stage1"]["rows"].items()} for k in ("A", "B")}
    rng = random.Random(140001)
    jobs = []                                         # (line, case row, k, start A, start B)
    for key, rows in (("A", panel_a()), ("B", panel_b())):
        for k in KS:
            for r in rows:
                jobs.append((key, r, k, displace(r["A"], k, rng), displace(r["B"], k, rng)))
    lines = [f"{key}|{k}|{r['id']}\t" + "\t".join([r["ct"], csv(r["al"]), csv(r["be"]), csv(r["d"]), r["pmap"],
                                                     str(140_000_000 + i), csv(a), csv(b)])
             for i, (key, r, k, a, b) in enumerate(jobs)]
    t0 = time.time()
    procs, outs = [], []
    for w in range(2):
        inp, out = OUT / f"funnel.in{w}.tsv", OUT / f"funnel.out{w}.tsv"
        inp.write_text("\n".join(lines[w::2]) + "\n")
        outs.append(out)
        procs.append(subprocess.Popen([str(BIN), str(DATA / "quad_log10.f32"), str(DATA / "word_model_orth.tsv"),
                                       str(inp), str(out)] + ARGS))
    status = "COMPLETE"
    for p in procs:
        try:
            p.wait(timeout=max(1, t0 + CAP_WALL - time.time()))
        except subprocess.TimeoutExpired:
            for q in procs:
                q.kill()
            status = "INCOMPLETE"
            break
        if p.returncode != 0:
            raise SystemExit(f"solver exit {p.returncode}")
    res = {"schema": "r140-funnel-v1", "status": status, "source_sha256": sha(SRC), "args": ARGS,
           "output_sha256": {o.name: sha(o) for o in outs if o.exists()}, "runs": {}}
    by = {(key, r["id"], k): (r, a, b) for key, r, k, a, b in jobs}
    found = {}
    for o in outs:
        if o.exists():
            for ln in o.read_text().splitlines():
                f = ln.rstrip("\n").split("\t")
                found[f[0]] = f
    for tag, f in sorted(found.items()):
        key, k, cid = tag.split("|")
        r, a, b = by[(key, cid, int(k))]
        res["runs"][tag] = {"line": key, "k": int(k), "case": cid,
                            "start_correct": sum(x == y for x, y in zip(decrypt(r, a, b), r["pt"])),
                            "end_correct": sum(x == y for x, y in zip(f[2], r["pt"])),
                            "found_score": float(f[1]), "truth_score": truth_scores[key][cid]}
    summ = {}
    for key, total in (("A", 48), ("B", 20)):
        summ[key] = {}
        for k in KS:
            rr = [v for v in res["runs"].values() if v["line"] == key and v["k"] == k]
            miss = [v for v in rr if v["end_correct"] < 95]
            summ[key][str(k)] = {
                "runs": len(rr), "of": total, "recovered_ge95": sum(v["end_correct"] >= 95 for v in rr),
                "mean_start_correct": round(sum(v["start_correct"] for v in rr) / max(1, len(rr)), 2),
                "mean_end_correct": round(sum(v["end_correct"] for v in rr) / max(1, len(rr)), 2),
                "misses": len(miss), "misses_found_below_truth": sum(v["found_score"] < v["truth_score"] for v in miss)}
    res["summary"] = summ
    s = {key: summ[key] for key in summ}
    allmiss = [v for v in res["runs"].values() if v["end_correct"] < 95]
    res["predictions"] = {
        "P1": s["B"]["2"]["recovered_ge95"] >= 18 and s["B"]["4"]["recovered_ge95"] >= 18,
        "P2": s["B"]["8"]["recovered_ge95"] <= 10 and s["A"]["8"]["recovered_ge95"] <= 24,
        "P3": all(s["B"][k]["recovered_ge95"] <= 2 and s["A"][k]["recovered_ge95"] <= 5 for k in ("10", "13")),
        "P4": all(s[key][k]["mean_end_correct"] < s[key][k]["mean_start_correct"] for key in s for k in ("10", "13")),
        "P5": sum(v["found_score"] < v["truth_score"] for v in allmiss) >= 0.9 * len(allmiss)}
    p = res["predictions"]
    if status != "COMPLETE" or len(res["runs"]) != len(jobs):
        res["decision"] = "INCOMPLETE"
    elif p["P2"] and p["P3"] and p["P4"]:
        res["decision"] = "JOINT_NO_FUNNEL"
    elif s["B"]["10"]["recovered_ge95"] >= 5 or s["A"]["10"]["recovered_ge95"] >= 12:
        res["decision"] = "FUNNEL_AT_K10"
    else:
        res["decision"] = "AS_REPORTED"
    res["wall_seconds_solver"] = round(time.time() - t0, 1)
    (HERE / "RESULTS.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"status": status, "decision": res["decision"], "predictions": p, "summary": summ}, indent=1))


if __name__ == "__main__":
    main()
