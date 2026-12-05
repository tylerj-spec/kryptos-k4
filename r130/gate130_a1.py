#!/usr/bin/env python3
"""R130 sealed gate, Amendment 1 rerun (PREREGISTRATION section 3; r130/audit/AMENDMENT_1.md). Identical to gate130.py
except: seed 1300902; the recorded source files; G4 also counts found case (c), and every plant block reports its finds
per case. Synthetic only: reads no K4 file and no published letter; the 24 published positions (21-33, 63-73) are
protocol constants. Checks G0-G6 decide GO; G7 is descriptive.
Usage: python3 -I r130/gate130_a1.py --out r130/holdout/A1/GATE.json"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from itertools import permutations, product  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m94_130 as M  # noqa: E402
import ref130 as R  # noqa: E402

SEED = 1300902
POS = list(range(21, 34)) + list(range(63, 74))
DISK_SHA = "97270a0c022dbbb34ef282e846f0a9dc4a264a2cc2f76f563d3287b53d7541f5"
SOURCE_FILES = ["m94_130.py", "ref130.py", "gate130_a1.py", "run_target130.py", "evaluate130.py",
                "run_target130_a1.py", "evaluate130_a1.py"]
AZ = M.AZ


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def canon_primary(ex, dr):
    return (sorted(tuple(sorted(e["g"].items())) for e in ex),
            sorted((d["drop"], tuple((a, -1 if b is None else b) for a, b in sorted(d["g"].items()))) for d in dr))


def canon_ref(ex, dr):
    return (sorted(ex), sorted((j, tuple((a, -1 if b is None else b) for a, b in v)) for j, v in dr))


def rand_text(rng, n):
    return "".join(rng.choice(AZ) for _ in range(n))


def plant(rng, disks, s, n=97, L=25, cribpos=POS, nlines=6):
    pt = rand_text(rng, n)
    sigma = rng.sample(range(len(disks)), L)
    gs = [rng.randrange(1, 26) for _ in range(nlines)]
    ct = M.encipher(pt, sigma, gs, disks, L, s)
    return pt, ct, gs, {i: pt[i] for i in cribpos}


def corrupt(rng, ct, cribpos=POS):
    i = rng.choice(cribpos)
    new = rng.choice([c for c in AZ if c != ct[i]])
    return ct[:i] + new + ct[i + 1:], sorted(cribpos).index(i)


def true_vectors(P, gs, j=None):
    """The true exact vector, and the true DROP pair for corrupted letter j (None for a freed line)."""
    tru = tuple(sorted((l, gs[l]) for l in P.lines))
    if j is None:
        return tru, None
    lj = P.cons[j][3]
    freed = sum(1 for c in P.cons if c[3] == lj) == 1
    return tru, (j, tuple((l, -1 if (freed and l == lj) else gs[l]) for l in P.lines))


def found_c(P, tru, j, exact):
    """Amendment 1, case (c): letter j is the only published letter on its line, and some exact survivor equals the
    true vector on every other line."""
    lj = P.cons[j][3]
    if sum(1 for c in P.cons if c[3] == lj) != 1:
        return False
    want = tuple((l, g) for l, g in tru if l != lj)
    return any(tuple((l, g) for l, g in e if l != lj) == want for e in exact)


# ---- G6 brute force (tiny devices) ----
def brute(ct, cribs, disks, L, s):
    items = [(j, (i + s) % L, (i + s) // L, cribs[i], ct[i]) for j, i in enumerate(sorted(cribs))]
    all_lines = sorted({it[2] for it in items})

    def sols(its):
        slots = sorted({k for _, k, _, _, _ in its})
        lines = sorted({l for _, _, l, _, _ in its})
        out = set()
        for perm in permutations(range(len(disks)), len(slots)):
            assign = dict(zip(slots, perm))
            per_line = []
            for l in lines:
                per_line.append([g for g in range(26)
                                 if all(disks[assign[k]][(disks[assign[k]].index(p) + g) % 26] == c
                                        for _, k, ll, p, c in its if ll == l)])
            for gv in product(*per_line):
                out.add(tuple(zip(lines, gv)))
        return out

    exact = sols(items)
    drop = set()
    for j in range(len(items)):
        for vec in sols([it for it in items if it[0] != j]):
            gd = dict(vec)
            if any(all(dict(e)[l] == v for l, v in gd.items()) for e in exact):
                continue
            drop.add((j, tuple((l, gd.get(l, -1)) for l in all_lines)))
    return sorted(exact), sorted(drop)


def tiny_case(rng, planted):
    disks = []
    for _ in range(6):
        a = list(AZ)
        rng.shuffle(a)
        disks.append("".join(a))
    L, n = 4, 12
    s = rng.randrange(L)
    while True:
        lines = sorted({(i + s) // L for i in range(n)})
        la, lb = rng.sample(lines, 2)
        ca = [i for i in range(n) if (i + s) // L == la]
        cb = [i for i in range(n) if (i + s) // L == lb]
        na = 1 if rng.random() < 0.3 else rng.randrange(1, 5)
        nb = 5 - na
        if na <= len(ca) and nb <= len(cb):
            cribpos = sorted(rng.sample(ca, na) + rng.sample(cb, nb))
            break
    if planted:
        pt, ct, gs, cribs = plant(rng, disks, s, n=n, L=L, cribpos=cribpos, nlines=4)
    else:
        ct = rand_text(rng, n)
        cribs = {i: rng.choice(AZ) for i in cribpos}
    return disks, L, s, ct, cribs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    out = ap.parse_args().out
    if out.exists():
        raise SystemExit("REFUSED: gate output exists; no overwrite or retry")
    t0w, t0c = time.time(), time.process_time()
    rng = random.Random(SEED)
    res = {"round": "R130", "amendment": "r130/audit/AMENDMENT_1.md", "seed": SEED, "published_positions": POS,
           "source_sha256": {f: sha_file(HERE / f) for f in SOURCE_FILES}}

    # G0 disks
    disks = M.load_disks()
    g0 = {"disk_sha256": M.disk_sha(), "n": len(disks)}
    g0["pass"] = g0["disk_sha256"] == DISK_SHA and len(disks) == 25
    res["G0_disks"] = g0
    print("G0", g0, flush=True)

    # G1 manuals; G1b provenance
    fm = json.loads((HERE / "data" / "FM_EXAMPLES.json").read_text())
    key = M.numerical_key(fm["key_phrase"])
    sigma = [k - 1 for k in key]
    lines_out, ok = [], key == fm["printed_key"]
    for name, ex in fm["examples"].items():
        pt = ex["plaintext"]
        for n, cl in enumerate(ex["cipher_lines"]):
            seg = pt[25 * n:25 * n + len(cl)]
            offs = [g for g in range(26) if M.encipher(seg, sigma, [g], disks) == cl]
            lines_out.append({"example": name, "line": n + 1, "offsets": offs})
            ok &= len(offs) == 1
    res["G1_manuals"] = {"numerical_key": key, "key_matches_printed": key == fm["printed_key"], "lines": lines_out,
                         "pass": ok and len(lines_out) == 9}
    print("G1", res["G1_manuals"]["pass"], [x["offsets"] for x in lines_out], flush=True)

    st = json.loads((HERE / "data" / "SOURCE_TABLES.json").read_text())
    cm = [st["crypto_museum"]["disks"][str(i)] for i in range(1, 26)]
    corrected = {(d["disk"], d["index"]) for d in st["differences"]}
    misfits, g1b_ok = [], True
    for rec in lines_out:
        ex = fm["examples"][rec["example"]]
        n, g = rec["line"] - 1, (rec["offsets"] or [None])[0]
        cl = ex["cipher_lines"][n]
        seg = ex["plaintext"][25 * n:25 * n + len(cl)]
        for k, (p, c) in enumerate(zip(seg, cl)):
            d = cm[sigma[k]]
            if not (p in d and c in d and d[(d.index(p) + g) % 26] == c):
                dn = sigma[k] + 1
                missing = sorted(set(AZ) - set(d))
                hit = [x for x in (p, c) if x in missing]
                fixed = bool(hit) and all((dn, disks[sigma[k]].index(x)) in corrected for x in hit)
                misfits.append({"example": rec["example"], "line": n + 1, "slot": k + 1, "disk": dn, "p": p, "c": c,
                                "missing_letter_involved": hit, "fits_at_corrected_cell": fixed})
                g1b_ok &= fixed
    res["G1b_provenance"] = {"misfits_under_crypto_museum_table": misfits, "pass": g1b_ok and len(misfits) == 3}
    print("G1b", res["G1b_provenance"]["pass"], len(misfits), flush=True)

    # G2, G3 plants; G4 corrupted plants
    def plant_block(n_by_shift, corrupted):
        found, total, n_exact = 0, 0, []
        by_case = {"a": 0, "b": 0, "c": 0}
        for s, n in n_by_shift:
            for _ in range(n):
                pt, ct, gs, cribs = plant(rng, disks, s)
                j = None
                if corrupted:
                    ct, j = corrupt(rng, ct)
                P = M.Problem(ct, cribs, disks, 25, s)
                a = canon_primary(*P.survivors(want_drop=corrupted))
                tru, trd = true_vectors(P, gs, j)
                case = None
                if tru in a[0]:
                    case = "a"
                elif corrupted and trd in a[1]:
                    case = "b"
                elif corrupted and found_c(P, tru, j, a[0]):
                    case = "c"
                hit = case is not None
                if hit:
                    by_case[case] += 1
                found += hit
                total += 1
                n_exact.append(len(a[0]))
        return {"found": found, "total": total, "found_by_case": by_case, "exact_survivors_per_plant_max": max(n_exact),
                "pass": found == total}

    res["G2_plants_A"] = plant_block([(0, 300)], False)
    print("G2", res["G2_plants_A"], flush=True)
    res["G3_plants_B"] = plant_block([(s, 10) for s in range(1, 25)], False)
    print("G3", res["G3_plants_B"], flush=True)
    g4a = plant_block([(0, 300)], True)
    g4b = plant_block([(s, 10) for s in range(1, 25)], True)
    res["G4_one_wrong_letter"] = {"arm_A": g4a, "arm_B": g4b, "pass": g4a["pass"] and g4b["pass"]}
    print("G4", res["G4_one_wrong_letter"], flush=True)

    # G5 implementations
    cases = [(0, kind) for kind in ("plant", "corrupt", "random") for _ in range(30)]
    cases += [(s, kind) for s in range(1, 25) for kind in ("plant", "corrupt", "random")]
    dis, n5 = [], 0
    for s, kind in cases:
        if kind == "random":
            ct = rand_text(rng, 97)
            cribs = {i: rng.choice(AZ) for i in POS}
        else:
            pt, ct, gs, cribs = plant(rng, disks, s)
            if kind == "corrupt":
                ct, _ = corrupt(rng, ct)
        P = M.Problem(ct, cribs, disks, 25, s)
        a = canon_primary(*P.survivors())
        f = canon_primary(*P.survivors(prune=False))
        b = canon_ref(*R.survivors(ct, cribs, disks, 25, s))
        n5 += 1
        if not (a == f == b):
            dis.append({"s": s, "kind": kind, "ct": ct, "cribs": cribs})
    res["G5_implementations"] = {"cases": n5, "disagreements": dis, "pass": not dis and n5 == 162}
    print("G5", n5, len(dis), flush=True)

    # G6 brute force
    dis6, n6, nonempty = [], 0, 0
    for t in range(40):
        disks6, L, s, ct, cribs = tiny_case(rng, planted=t % 2 == 0)
        P = M.Problem(ct, cribs, disks6, L, s)
        a = canon_primary(*P.survivors())
        f = canon_primary(*P.survivors(prune=False))
        b = canon_ref(*R.survivors(ct, cribs, disks6, L, s))
        c = brute(ct, cribs, disks6, L, s)
        n6 += 1
        nonempty += bool(c[0] or c[1])
        if not (a == f == b == c):
            dis6.append({"case": t, "s": s, "ct": ct, "cribs": cribs, "disks": disks6})
    res["G6_brute_force"] = {"cases": n6, "cases_with_survivors": nonempty, "disagreements": dis6,
                             "pass": not dis6 and n6 == 40}
    print("G6", n6, nonempty, len(dis6), flush=True)

    res["gate_verdict"] = "GO" if all(res[k]["pass"] for k in (
        "G0_disks", "G1_manuals", "G1b_provenance", "G2_plants_A", "G3_plants_B", "G4_one_wrong_letter",
        "G5_implementations", "G6_brute_force")) else "NO-GO"

    # G7 descriptive null rates
    ea = da = 0
    for _ in range(10000):
        ct = rand_text(rng, 97)
        cribs = {i: rng.choice(AZ) for i in POS}
        ex, dr = M.Problem(ct, cribs, disks, 25, 0).survivors()
        ea += bool(ex)
        da += bool(dr)
    eb = db = 0
    for _ in range(2000):
        ct = rand_text(rng, 97)
        cribs = {i: rng.choice(AZ) for i in POS}
        anye = anyd = False
        for s in range(1, 25):
            ex, dr = M.Problem(ct, cribs, disks, 25, s).survivors()
            anye |= bool(ex)
            anyd |= bool(dr)
        eb += anye
        db += anyd
    g7 = {"arm_A": {"inputs": 10000, "with_exact": ea, "with_drop": da},
          "arm_B": {"inputs": 2000, "with_exact_any_shift": eb, "with_drop_any_shift": db}}
    g7["arm_A"]["power"] = "OK" if ea / 10000 <= 0.01 and da / 10000 <= 0.05 else "LOW_POWER"
    g7["arm_B"]["power"] = "OK" if eb / 2000 <= 0.05 and db / 2000 <= 0.25 else "LOW_POWER"
    res["G7_null_rates"] = g7
    print("G7", g7, flush=True)

    res["status"] = "COMPLETE"
    res["wall_s"] = round(time.time() - t0w, 2)
    res["cpu_s"] = round(time.process_time() - t0c, 2)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    print("VERDICT", res["gate_verdict"], flush=True)


if __name__ == "__main__":
    main()
