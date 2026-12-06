#!/usr/bin/env python3
"""R131 sealed gate (PREREGISTRATION section 5). Synthetic only: reads no K4 file and no published letter; crib letters
are random letters at the protocol positions. G0-G3 decide GO; G4 is descriptive.
Usage: python3 -I r131/gate131.py --out r131/holdout/GATE.json"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from math import factorial  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import amsco131 as A  # noqa: E402
import ref131 as R  # noqa: E402

SEED = 1310901
REG_HASH = "8a785302fe0edfe81d340921492c1069849af3c09b8ecc8c35ce8bd8b88e7238"
SOURCE_FILES = ["amsco131.py", "ref131.py", "gate131.py", "run_target131.py", "evaluate131.py"]
AZ = A.AZ
N_SMALL = 6976          # settings of widths 2-6 (the first blocks in canonical order)


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rand_text(rng, n):
    return "".join(rng.choice(AZ) for _ in range(n))


def lexrank(sigma):
    w, r, rest = len(sigma), 0, list(range(len(sigma)))
    for i, x in enumerate(sigma):
        k = rest.index(x)
        r += k * factorial(w - 1 - i)
        rest.pop(k)
    return r


def setting_id(w, s0, rule, direction, sigma):
    for bw, bs0, brule, bdir, start, n in A.blocks():
        if (bw, bs0, brule, bdir) == (w, s0, rule, direction):
            return start + lexrank(sigma)
    raise ValueError("no such block")


def random_setting(rng, widths):
    w = rng.choice(widths)
    sigma = list(range(w))
    rng.shuffle(sigma)
    return (w, rng.choice((1, 2)), rng.choice(("alternate", "same")), rng.choice(("forward", "inverse")), tuple(sigma))


def plant(rng, widths, order):
    s = random_setting(rng, widths)
    variant = rng.choice(R.VARIANTS)
    p = rng.randrange(1, 27)
    key = [rng.randrange(26) for _ in range(p)]
    pt = rand_text(rng, 97)
    ct = R.encipher(pt, s, order, variant, key)
    return s, variant, p, ct, "".join(pt[i] for i in R.POS)


def ct_idx(ct):
    return np.array([AZ.index(c) for c in ct])


def primary_sets(Psub, ct, crib):
    """For each row of Psub: {(order, variant tuple): set of periods} from the primary."""
    U, inv, _ = A.distinct(Psub)
    alive = A.check(U, ct_idx(ct), crib)
    out = []
    for r in inv:
        d = {}
        for o in A.ORDERS:
            for v, var in enumerate(A.VARIANTS):
                a = int(alive[o][v, r])
                d[(o, var)] = {p for p in range(1, 27) if a >> p & 1}
        out.append(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    out = ap.parse_args().out
    if out.exists():
        raise SystemExit("REFUSED: gate output exists; no overwrite or retry")
    t0w, t0c = time.time(), time.process_time()
    rng = random.Random(SEED)
    res = {"round": "R131", "seed": SEED, "source_sha256": {f: sha_file(HERE / f) for f in SOURCE_FILES}}
    table = json.loads((HERE / "data" / "POWER_TABLE.json").read_text())

    # G0 AMSCO
    P = A.placements()
    h = hashlib.sha256(np.ascontiguousarray(P).tobytes()).hexdigest()
    perm_ok = rt_ok = 0
    for _ in range(2000):
        s = random_setting(rng, list(range(2, 10)))
        order = R.read_order(97, s[0], s[1], s[2], s[4])
        perm_ok += sorted(order) == list(range(97))
        txt = rand_text(rng, 97)
        rt_ok += R.untranspose(R.transpose(txt, s), s) == txt
    small_bad = sum(list(P[i]) != R.placement(s) for i, s in zip(range(N_SMALL), R.all_settings()))
    wide = rng.sample(range(N_SMALL, len(P)), 20000)
    wide_bad = sum(list(P[i]) != R.placement(R.setting_by_id(i)) for i in wide)
    g0 = {"settings": int(len(P)), "placements_sha256": h, "registered": REG_HASH,
          "permutation_ok": perm_ok, "roundtrip_ok": rt_ok, "small_mismatches": small_bad,
          "wide_checked": len(wide), "wide_mismatches": wide_bad}
    g0["pass"] = (h == REG_HASH == table["positions_sha256"] and perm_ok == rt_ok == 2000 and small_bad == 0
                  and wide_bad == 0 and len(P) == table["settings"])
    res["G0_amsco"] = g0
    print("G0", g0, flush=True)
    U, inv, mult = A.distinct(P)

    # G1 plants
    found, miss = 0, []
    for k in range(400):
        order = "TS" if k < 200 else "ST"
        s, variant, p, ct, crib = plant(rng, list(range(2, 10)), order)
        sid = setting_id(*s)
        assert list(P[sid]) == R.placement(s)
        batch = np.vstack([P[sid:sid + 1], U[rng.sample(range(len(U)), 999)]])
        alive = A.check(batch, ct_idx(ct), crib)
        v = A.VARIANTS.index(variant)
        hit = bool(int(alive[order][v, 0]) >> p & 1)
        found += hit
        if not hit:
            miss.append({"k": k, "setting": sid, "order": order, "variant": variant, "p": p})
    res["G1_plants"] = {"found": found, "total": 400, "misses": miss, "pass": found == 400}
    print("G1", found, "/ 400", flush=True)

    # G2 implementations
    dis, compared = [], 0
    small_settings = list(zip(range(N_SMALL), R.all_settings()))
    small_pl = [R.placement(s) for _, s in small_settings]
    inputs = [("random", None) for _ in range(10)] + [("TS", None) for _ in range(10)] + [("ST", None) for _ in range(10)]
    for kind, _ in inputs:
        if kind == "random":
            ct, crib = rand_text(rng, 97), rand_text(rng, 24)
        else:
            _, _, _, ct, crib = plant(rng, [2, 3, 4, 5, 6], kind)
        prim = primary_sets(P[:N_SMALL], ct, crib)
        for (i, s), pl, d in zip(small_settings, small_pl, prim):
            ref = R.passes(ct, crib, s, pl)
            compared += 1
            if any(ref[key] != d[key] for key in ref):
                dis.append({"part": "a", "kind": kind, "setting": i})
    wide_ids = rng.sample(range(N_SMALL, len(P)), 2000)
    for kind in ["random"] * 10 + ["TS"] * 5 + ["ST"] * 5:
        ids = list(wide_ids)
        if kind == "random":
            ct, crib = rand_text(rng, 97), rand_text(rng, 24)
        else:
            s, _, _, ct, crib = plant(rng, [7, 8, 9], kind)
            ids.append(setting_id(*s))
        prim = primary_sets(P[ids], ct, crib)
        for i, d in zip(ids, prim):
            ref = R.passes(ct, crib, R.setting_by_id(i))
            compared += 1
            if any(ref[key] != d[key] for key in ref):
                dis.append({"part": "b", "kind": kind, "setting": i})
    res["G2_implementations"] = {"setting_inputs_compared": compared, "disagreements": dis[:50],
                                 "n_disagreements": len(dis), "pass": not dis and compared == 30 * N_SMALL + 20 * 2000 + 10}
    print("G2", compared, len(dis), flush=True)

    # G3 power table
    posa = np.array(R.POS)
    bad = []
    for p in range(1, 27):
        r = np.sort(U.astype(np.int64) % p, axis=1)
        k = 1 + (np.diff(r, axis=1) != 0).sum(axis=1)
        e_ts = 8 * float((mult * 26.0 ** -(24 - k)).sum())
        e_st = 8 * len(P) * 26.0 ** -(24 - len(set((posa % p).tolist())))
        for o, e in (("TS", e_ts), ("ST", e_st)):
            if float(f"{e:.6g}") != table["E_settings"][o][str(p)]:
                bad.append({"order": o, "p": p, "E": e, "registered": table["E_settings"][o][str(p)]})
    res["G3_power_table"] = {"mismatches": bad, "pass": not bad}
    print("G3", len(bad), flush=True)

    res["gate_verdict"] = "GO" if all(res[k]["pass"] for k in (
        "G0_amsco", "G1_plants", "G2_implementations", "G3_power_table")) else "NO-GO"

    # G4 descriptive full scans of random inputs
    g4 = []
    for _ in range(3):
        ct, crib = rand_text(rng, 97), rand_text(rng, 24)
        t = time.time()
        alive = A.check(U, ct_idx(ct), crib)
        c = A.counts(alive, mult)
        g4.append({"scan_s": round(time.time() - t, 1),
                   "settings_passing": {o: {str(p): sum(c[o][v][str(p)][1] for v in A.VNAMES) for p in range(1, 27)}
                                        for o in A.ORDERS}})
        print("G4 scan", g4[-1]["scan_s"], flush=True)
    res["G4_random_scans"] = {"scans": g4, "E_settings": table["E_settings"]}

    res["status"] = "COMPLETE"
    res["wall_s"] = round(time.time() - t0w, 2)
    res["cpu_s"] = round(time.process_time() - t0c, 2)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    print("VERDICT", res["gate_verdict"], flush=True)


if __name__ == "__main__":
    main()
