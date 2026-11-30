#!/usr/bin/env python3
"""R128 sealed synthetic gate, the pilot (PREREGISTRATION section 2). Synthetic only: reads no K4 file and no published
letter or position. Part A: C = route(S3b(P)), checked by R109 on unroute(C). Part B: C = SF(route(P)), checked by
R117's X112 with the routed mask. Usage: python3 -I r128/gate128.py OUT.json"""
import hashlib
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r119"), str(ROOT / "r109"), str(ROOT / "r117"), str(ROOT / "r112"),
                str(ROOT / "r98")]
import routes119 as RT  # noqa: E402
import check109 as K  # noqa: E402
import gate109 as G9  # noqa: E402
import gate117 as G7  # noqa: E402
import slidefair98 as SF  # noqa: E402
import x112 as X  # noqa: E402
import ref112 as RF  # noqa: E402

SEED = 1280901
AZ = SF.AZ
P_NAT = list(range(1, 13)) + [16, 24, 36, 47, None]
SOURCES = ("gate128.py", "run_target128.py", "evaluate128.py", "crosscheck128.py")


def plant_a(rng, txt, perm):
    A, B = "".join(rng.sample(AZ, 26)), "".join(rng.sample(AZ, 26))
    F = rng.choice(K.FEEDBACK)
    s1, s2 = rng.choice(K.SIGNS)
    L = rng.choice(G9.LAGS_V1)
    pt = G9.window(rng, txt)
    x = K.AK.encrypt(pt, A, B, F, L, s1, s2, rng.randrange(26), [rng.randrange(26) for _ in range(L)])
    pos = G9.mask(rng)
    return RT.route(x, perm), [pt[i] if i in pos else None for i in range(97)], pt, pos, (L, s1, s2, F)


def plant_b(rng, txt, k, perm):
    PA, CA = "".join(rng.sample(AZ, 26)), "".join(rng.sample(AZ, 26))
    conv = SF.CONVENTIONS[k % 16]
    pt = G7.window(rng, txt)
    pos = G7.mask(rng)
    y = RT.route(pt, perm)
    pos_y = {j for j in range(97) if perm[j] in pos}
    p = P_NAT[k % len(P_NAT)] if k % 2 == 0 else None
    keys = G7.make_keys(rng, PA, CA, conv, y, p, force_pos=pos_y if p is None else None)
    ct = SF.encrypt(y, PA, CA, conv, keys)
    return ct, [y[j] if j in pos_y else None for j in range(97)], y, pos_y, conv, p


def main():
    out = Path(sys.argv[1])
    rng = random.Random(SEED)
    txt_a, txt_b = G9.corpus(), G7.corpus()
    t0w, t0c = time.time(), time.process_time()
    rep = {"round": "R128", "gate_type": "EXACT_CHECKER_CORRECTNESS", "seed": SEED}
    routes = RT.routes()
    f = 0
    for _ in range(100):
        s = "".join(rng.choice(AZ) for _ in range(97))
        f += sum(RT.unroute(RT.route(s, r["perm"]), r["perm"]) != s for r in routes)
    rep["G1_routes"] = {"routes": len(routes), "roundtrip_failures": f, "pass": f == 0 and len(routes) == 26}

    bad = bad_drop = noeq = 0
    for r in routes:
        for _ in range(4):
            ct, hyp, pt, pos, (L, s1, s2, F) = plant_a(rng, txt_a, r["perm"])
            xs = RT.unroute(ct, r["perm"])
            v = K.exact(xs, hyp, L, s1, s2, F)[0]
            noeq += v == "NO_EQUATIONS"
            bad += v == "INCONSISTENT"
            j = rng.choice(pos)
            h2 = list(hyp)
            h2[j] = rng.choice([x for x in AZ if x != pt[j]])
            bad_drop += K.exact(xs, h2, L, s1, s2, F)[0] == "INCONSISTENT" and K.drop(xs, h2, L, s1, s2, F)
    rep["G2a_autokey_soundness"] = {"plants": 4 * len(routes), "no_equations": noeq, "inconsistent_true": bad,
                                    "excluded_drop_with_one_error": bad_drop, "pass": bad == 0 and bad_drop == 0}

    bad = bad_drop = 0
    pairs = []
    k = 0
    for r in routes:
        for _ in range(4):
            ct, hyp, y, pos_y, conv, p = plant_b(rng, txt_b, k, r["perm"])
            k += 1
            pairs.append(len(X.crib_pairs(ct, hyp, conv, p)))
            bad += X.check(ct, hyp, conv, p) != "OPEN"
            if pos_y:
                j = rng.choice(sorted(pos_y))
                h2 = list(hyp)
                h2[j] = rng.choice([c for c in AZ if c != y[j]])
                bad_drop += X.check(ct, h2, conv, p, allow_drop=True) != "OPEN"
    rep["G2b_slidefair_soundness"] = {"plants": k, "excluded_true": bad, "excluded_drop_with_one_error": bad_drop,
                                      "crib_pairs_median": sorted(pairs)[len(pairs) // 2], "crib_pairs_max": max(pairs),
                                      "pass": bad == 0 and bad_drop == 0}

    dis_a = dec_a = dis_b = 0
    for r in routes:
        for _ in range(2):
            while True:
                L, F = rng.choice(G9.LAGS_V1), rng.choice(K.FEEDBACK)
                s1, s2 = rng.choice(K.SIGNS)
                pos = G9.mask(rng)
                xs = RT.unroute("".join(rng.choice(AZ) for _ in range(97)), r["perm"])
                hyp = [rng.choice(AZ) if i in pos else None for i in range(97)]
                a = K.primary_only(xs, hyp, L, s1, s2, F)
                if a != "NO_EQUATIONS":
                    break
            b = K.dfs_crosscheck(xs, hyp, L, s1, s2, F)
            dec = a in ("CONSISTENT", "INCONSISTENT") and b in ("CONSISTENT", "INCONSISTENT")
            dec_a += dec
            dis_a += dec and a != b
            ct, hyp, _, _, _, _ = plant_b(rng, txt_b, k, r["perm"])
            k += 1
            conv, p = rng.choice(SF.CONVENTIONS), rng.choice(P_NAT)
            dis_b += X.check(ct, hyp, conv, p) != RF.check(ct, hyp, conv, p)
    rep["G3_two_implementations"] = {"cells_per_part": 2 * len(routes), "autokey_both_decided": dec_a,
                                     "autokey_disagreements": dis_a, "slidefair_disagreements": dis_b,
                                     "pass": dis_a == 0 and dis_b == 0}
    rep["status"] = "COMPLETE"
    gates = ("G1_routes", "G2a_autokey_soundness", "G2b_slidefair_soundness", "G3_two_implementations")
    rep["gate_verdict"] = "GO" if all(rep[g]["pass"] for g in gates) else "NO-GO"
    rep["wall_s"], rep["cpu_s"] = round(time.time() - t0w, 2), round(time.process_time() - t0c, 2)
    rep["source_sha256"] = {s: hashlib.sha256((HERE / s).read_bytes()).hexdigest() for s in SOURCES}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(rep["gate_verdict"], json.dumps({g: rep[g] for g in gates}))


if __name__ == "__main__":
    main()
