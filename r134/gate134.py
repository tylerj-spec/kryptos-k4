#!/usr/bin/env python3
"""R134 sealed gate (PREREGISTRATION section 5). Synthetic only: reads no K4 file and no published letter. Plaintexts
are random letters; keys are corpus windows. G0-G4 decide GO; G5 is descriptive. Seed 1340901.
R132's gate, unchanged except for round-specific constants; R132's scanners (r132/rk132.py, r132/ref132.py) are
imported unchanged.
Usage: python3 -I r134/gate134.py --raw RAW_DIR --out r134/holdout/GATE.json"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parent / "r132"))   # R132's scanners, unchanged
import corpus134 as C  # noqa: E402
import ref132 as R  # noqa: E402
import rk132 as P  # noqa: E402

SEED = 1340901
SOURCE_FILES = ["r132/rk132.py", "r132/ref132.py", "r134/corpus134.py", "r134/gate134.py", "r134/run_target134.py",
                "r134/evaluate134.py"]
ROOT = HERE.parent
AZ = P.AZ
# K1, solved and published (not K4 data): the KRYPTOS tableau with key PALIMPSEST
K1_CT = "EMUFPHZLRFAXYUSDJKZLDKRNSHGNFIVJYQTQUXQBQVYUVLLTREVJYQTMKYRDMFD"
K1_PT = "BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCEOFIQLUSION"
K1_CONV = "VIG_KRY_KRY_KRY"
SHIFTS = (-3, -2, -1, 1, 2, 3)


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rand_text(rng, n):
    return "".join(rng.choice(AZ) for _ in range(n))


def name(conv):
    return "_".join(conv)


# ---------------------------------------------------------------- plants
def pick_doc(rng, docs, cum, n):
    """Even n: a document chosen uniformly; odd n: a document chosen by letter count."""
    if n % 2 == 0:
        return rng.randrange(len(docs))
    g = rng.randrange(int(cum[-1]))
    return int(np.searchsorted(cum, g, side="right"))


def make_plant(rng, docs, cum, kind, n, conv=None, direction=None, doc=None, offset=None):
    d = pick_doc(rng, docs, cum, n) if doc is None else doc
    conv = rng.choice(P.CONVS) if conv is None else conv
    direction = rng.choice(P.DIRS) if direction is None else direction
    text = docs[d][1] if direction == "fwd" else docs[d][1][::-1]
    if kind == "SHIFT":
        o = rng.randrange(3, len(text) - 97 - 3) if offset is None else offset
        s = rng.choice(SHIFTS)
        key = text[o:o + 34] + text[o + s + 34:o + s + 97]
    else:
        o = rng.randrange(0, len(text) - 97 + 1) if offset is None else offset
        s = 0
        key = text[o:o + 97]
    assert len(key) == 97
    pt = rand_text(rng, 97)
    ct = P.encipher(pt, key, conv)
    crib = [pt[i] for i in P.POS]
    j = None
    if kind == "DROP":
        j = rng.randrange(24)
        crib[j] = rng.choice([c for c in AZ if c != crib[j]])
    return {"kind": kind, "doc": docs[d][0], "doc_index": d, "dir": direction, "conv": name(conv), "offset": o,
            "shift": s, "drop_index": j, "ct": ct, "crib": "".join(crib)}


def expected_hits(pl):
    """(windows, run hits) the plant must produce: tuples without the conventions list."""
    o, s, j, d, doc = pl["offset"], pl["shift"], pl["drop_index"], pl["dir"], pl["doc"]
    if pl["kind"] == "EXACT":
        return [(d, doc, o, 24, ())], [(d, doc, o + 21, "run1", 13), (d, doc, o + 63, "run2", 11)]
    if pl["kind"] == "DROP":
        c1, c2 = (12, 11) if j < 13 else (13, 10)
        return [(d, doc, o, 23, (j,))], [(d, doc, o + 21, "run1", c1), (d, doc, o + 63, "run2", c2)]
    return [], [(d, doc, o + 21, "run1", 13), (d, doc, o + s + 63, "run2", 11)]


def found(res, pl):
    wins, runs = expected_hits(pl)
    ok = True
    for (d, doc, o, cnt, mism) in wins:
        ok &= any(w["dir"] == d and w["doc"] == doc and w["offset"] == o and w["count"] == cnt
                  and tuple(w["mismatched_indices"]) == mism and pl["conv"] in w["conventions"]
                  for w in res["windows"])
    for (d, doc, st, run, cnt) in runs:
        ok &= any(h["dir"] == d and h["doc"] == doc and h["start"] == st and h["run"] == run and h["count"] == cnt
                  and pl["conv"] in h["conventions"] for h in res["run_hits"])
    extra_w = len(res["windows"]) - len(wins)
    extra_r = len(res["run_hits"]) - len(runs)
    return bool(ok), extra_w, extra_r


def conv_of(nm):
    return tuple(nm.split("_"))


# ---------------------------------------------------------------- checks
def g1_conventions(rng):
    bad = []
    for conv in P.CONVS:
        for p in AZ:
            for k in AZ:
                if P.encipher(p, k, conv) != R.enc_letter(p, k, conv):
                    bad.append(("encipher", name(conv), p, k))
        pairs = [(p, k) for p in AZ for k in AZ]
        rng.shuffle(pairs)
        while len(pairs) % 24:
            pairs.append((rng.choice(AZ), rng.choice(AZ)))
        for b in range(0, len(pairs), 24):
            chunk = pairs[b:b + 24]
            ct = list(rand_text(rng, 97))
            for (p, k), i in zip(chunk, P.POS):
                ct[i] = R.enc_letter(p, k, conv)
            ct = "".join(ct)
            crib = "".join(p for p, _ in chunk)
            keys = "".join(k for _, k in chunk)
            if P.implied(ct, crib, conv) != keys:
                bad.append(("implied_primary", name(conv), b))
            if R.implied(ct, crib, conv) != keys:
                bad.append(("implied_reference", name(conv), b))
    key = ("PALIMPSEST" * 7)[:len(K1_PT)]
    k1_p = [name(c) for c in P.CONVS if P.encipher(K1_PT, key, c) == K1_CT]
    k1_r = [name(c) for c in P.CONVS if "".join(R.enc_letter(p, k, c) for p, k in zip(K1_PT, key)) == K1_CT]
    ok = not bad and k1_p == [K1_CONV] and k1_r == [K1_CONV]
    return {"pass": ok, "conventions": len(P.CONVS), "pairs_per_convention": 676, "failures": bad[:50],
            "k1_reproduced_by_primary": k1_p, "k1_reproduced_by_reference": k1_r}


def strip(res):
    return {"windows": res["windows"], "run_hits": res["run_hits"], "patterns": res["patterns"],
            "groups": res["groups"]}


def compare(cp, tc, rng, ct, crib, true=None):
    """Primary vs reference on one input: full lists, plus 2,000 sampled window counts."""
    pa = P.scan(cp, ct, crib)
    ra = R.scan(tc, ct, crib)
    dis = []
    if pa["windows"] != ra["windows"]:
        dis.append("windows")
    if pa["run_hits"] != ra["run_hits"]:
        dis.append("run_hits")
    if pa["groups"] != ra["groups"]:
        dis.append("groups")
    pats = list(pa["groups"])
    combos = [(d, pat) for d in P.DIRS for pat in pats]
    chosen = rng.sample(combos, 4)
    if true is not None:
        tpat = P.implied(ct, crib, conv_of(true["conv"]))
        if (true["dir"], tpat) not in chosen:
            chosen[0] = (true["dir"], tpat)
    v97 = cp.valid(P.N)
    sampled, bad_counts = 0, []
    for d, pat in chosen:
        codes = np.frombuffer(pat.encode("ascii"), dtype=np.uint8) - 65
        _, _, w = P.window_counts(cp, d, codes)
        gs = []
        if true is not None and (d, pat) == (true["dir"], tpat):
            gs.append(int(cp.starts[true["doc_index"]]) + true["offset"])
        while len(gs) < 500:
            g = rng.randrange(len(v97))
            if v97[g]:
                gs.append(g)
        for g in gs:
            doc, off = cp.locate(g)
            ref = R.window_count(tc, d, doc, off, pat)
            sampled += 1
            if int(w[g]) != ref:
                bad_counts.append({"dir": d, "doc": cp.ids[doc], "offset": off, "primary": int(w[g]),
                                   "reference": ref})
    return pa, ra, dis, sampled, bad_counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit("REFUSED: gate output exists; no overwrite or retry")
    t0w, t0c = time.time(), time.process_time()
    rng = random.Random(SEED)
    res = {"round": "R134", "seed": SEED, "source_sha256": {f: sha_file(ROOT / f) for f in SOURCE_FILES}}

    # G0 corpus
    docs = C.documents(a.raw)
    man = C.manifest(docs)
    reg = (HERE / "data" / "CORPUS_MANIFEST.json").read_text()
    g0 = json.dumps(man, indent=1) + "\n" == reg
    res["G0_corpus"] = {"pass": g0, "documents": man["documents"], "letters": man["letters"],
                        "corpus_sha256": man["corpus_sha256"]}
    print("G0", g0, man["documents"], man["letters"], flush=True)
    cp = P.Corpus(docs)
    tc = R.TextCorpus(docs)
    cum = np.cumsum([len(t) for _, t in docs])
    res["load_s"] = round(time.time() - t0w, 2)

    # G1 conventions
    res["G1_conventions"] = g1_conventions(rng)
    print("G1", res["G1_conventions"]["pass"], flush=True)

    # G2 plants (true convention and direction only)
    t = time.time()
    g2 = {"EXACT": [0, 0], "DROP": [0, 0], "SHIFT": [0, 0]}
    misses = []
    n = 0
    for kind in ("EXACT", "DROP", "SHIFT"):
        for _ in range(100):
            pl = make_plant(rng, docs, cum, kind, n)
            n += 1
            r = P.scan(cp, pl["ct"], pl["crib"], convs=[conv_of(pl["conv"])], dirs=(pl["dir"],))
            ok, _, _ = found(r, pl)
            g2[kind][0] += ok
            g2[kind][1] += 1
            if not ok:
                misses.append({k: pl[k] for k in ("kind", "doc", "dir", "conv", "offset", "shift", "drop_index")})
    g2_ok = all(v[0] == v[1] == 100 for v in g2.values())
    res["G2_plants"] = {"pass": g2_ok, "found": {k: v[0] for k, v in g2.items()},
                        "total": {k: v[1] for k, v in g2.items()}, "misses": misses, "seconds": round(time.time() - t, 1)}
    print("G2", g2_ok, res["G2_plants"]["found"], res["G2_plants"]["seconds"], "s", flush=True)

    # G3 end-to-end (all conventions, both directions)
    t = time.time()
    g3 = []
    for kind in ("EXACT", "EXACT", "DROP", "DROP", "SHIFT", "SHIFT"):
        pl = make_plant(rng, docs, cum, kind, n)
        n += 1
        r = P.scan(cp, pl["ct"], pl["crib"])
        ok, ew, er = found(r, pl)
        g3.append({"kind": kind, "doc": pl["doc"], "dir": pl["dir"], "conv": pl["conv"], "found": ok,
                   "other_windows": ew, "other_run_hits": er, "max_window": r["max_window"]})
    g3_ok = all(x["found"] for x in g3)
    res["G3_end_to_end"] = {"pass": g3_ok, "plants": g3, "seconds": round(time.time() - t, 1)}
    print("G3", g3_ok, res["G3_end_to_end"]["seconds"], "s", flush=True)

    # G4 implementations
    t = time.time()
    inputs = []
    for _ in range(4):
        inputs.append(("random", rand_text(rng, 97), rand_text(rng, 24), None))
    for kind in ("EXACT", "EXACT", "DROP", "DROP", "SHIFT", "SHIFT"):
        pl = make_plant(rng, docs, cum, kind, n)
        n += 1
        inputs.append((kind, pl["ct"], pl["crib"], pl))
    d0 = pick_doc(rng, docs, cum, 0)
    pl = make_plant(rng, docs, cum, "EXACT", 0, direction="fwd", doc=d0, offset=0)
    inputs.append(("EDGE_START_FWD", pl["ct"], pl["crib"], pl))
    d1 = pick_doc(rng, docs, cum, 0)
    pl = make_plant(rng, docs, cum, "EXACT", 0, direction="rev", doc=d1, offset=len(docs[d1][1]) - 97)
    inputs.append(("EDGE_END_REV", pl["ct"], pl["crib"], pl))
    ds = rng.randrange(len(docs) - 1)
    a_txt, b_txt = docs[ds][1], docs[ds + 1][1]
    conv = rng.choice(P.CONVS)
    key = a_txt[-50:] + b_txt[:47]
    pt = rand_text(rng, 97)
    straddle = {"doc": docs[ds][0], "next_doc": docs[ds + 1][0], "offset": len(a_txt) - 50, "conv": name(conv)}
    inputs.append(("STRADDLE", P.encipher(pt, key, conv), "".join(pt[i] for i in P.POS), None))

    g4, total_dis, total_sampled = [], 0, 0
    for label, ct, crib, pl in inputs:
        pa, ra, dis, sampled, bad = compare(cp, tc, rng, ct, crib, pl)
        rec = {"input": label, "list_disagreements": dis, "sampled_window_counts": sampled,
               "count_disagreements": bad[:20], "windows": len(pa["windows"]), "run_hits": len(pa["run_hits"])}
        if pl is not None:
            ok, _, _ = found(pa, pl)
            rec["plant_found"] = ok
            if not ok:
                dis.append("plant_missed")
        if label == "STRADDLE":
            absent = not any(w["doc"] == straddle["doc"] and w["dir"] == "fwd" and w["offset"] == straddle["offset"]
                             for w in pa["windows"] + ra["windows"])
            rec["straddle"] = straddle
            rec["straddle_window_absent"] = absent
            if not absent:
                dis.append("straddle_window_reported")
        total_dis += len(dis) + len(bad)
        total_sampled += sampled
        g4.append(rec)
        print("G4", label, "lists", dis, "sampled", sampled, "bad", len(bad), flush=True)
    g4_ok = total_dis == 0
    res["G4_implementations"] = {"pass": g4_ok, "inputs": g4, "disagreements": total_dis,
                                 "sampled_window_counts": total_sampled, "seconds": round(time.time() - t, 1)}

    # G5 descriptive
    g5 = []
    for _ in range(3):
        t = time.time()
        r = P.scan(cp, rand_text(rng, 97), rand_text(rng, 24))
        g5.append({"patterns": r["patterns"], "hist": r["hist"], "max_window": r["max_window"],
                   "windows": len(r["windows"]), "run_hits": len(r["run_hits"]), "seconds": round(time.time() - t, 1)})
        print("G5", g5[-1]["max_window"], g5[-1]["run_hits"], g5[-1]["seconds"], "s", flush=True)
    res["G5_random_descriptive"] = g5

    go = res["G0_corpus"]["pass"] and res["G1_conventions"]["pass"] and g2_ok and g3_ok and g4_ok
    res["gate_verdict"] = "GO" if go else "NO-GO"
    res["status"] = "COMPLETE"
    res["wall_s"] = round(time.time() - t0w, 2)
    res["cpu_s"] = round(time.process_time() - t0c, 2)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(res, indent=1) + "\n")
    print("GATE", res["gate_verdict"], res["wall_s"], "s", flush=True)


if __name__ == "__main__":
    main()
