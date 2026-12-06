#!/usr/bin/env python3
"""R135 sealed gate (PREREGISTRATION section 5). Synthetic only: reads no K4 file and no published letter. Plaintexts
and free alphabets are random; keys are corpus windows (G2-G4) or random letters (G1). Seed 1350901.
G0-G4 decide GO; G5 is descriptive.

This file has its own encryptor and its own brute-force checker, written from the cipher equations with each of the
three operations explicit (no operation classes), and shares no code with the kernel or the reference.
Usage: python3 -I r135/gate135.py --raw132 DIR --raw134 DIR --work DIR --out r135/holdout/GATE.json
(--work: a scratch directory outside the repository for the corpus file and the compiled kernel)"""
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import corpus135 as C  # noqa: E402
import ref135 as R  # noqa: E402
import scan135 as K  # noqa: E402

SEED = 1350901
SOURCE_FILES = ["r135/onefree135.c", "r135/ref135.py", "r135/scan135.py", "r135/corpus135.py", "r135/gate135.py",
                "r135/run_target135.py", "r135/evaluate135.py", "audit/tests/test_r135.py"]
N = 97
POS = list(range(21, 34)) + list(range(63, 74))
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
NUMS = {"AZ": AZ, "KRY": "KRYPTOSABCDEFGHIJLMNQUVWXZ"}
# R40's 7 fixed alphabets, written out here again (checked against the kernel's and the reference's below)
ALPHABETS = {"AZ": AZ, "KRY": "KRYPTOSABCDEFGHIJLMNQUVWXZ", "PALP": "PALIMSETBCDFGHJKNOQRUVWXYZ",
             "ABSP": "ABSCIDEFGHJKLMNOPQRTUVWXYZ", "ACAKRY": "KAHUOFNPDLXRBIVSGQTEMZYCJW",
             "ACAPAL": "ACOZEJWIFRLDQMGUPBNYSHVTKX", "ACAABS": "ADJOUZBEKPVCGMRXIHNTYSFLQW"}
OPCLASS = {("PA", "VIG"): "VIG|BEAU", ("PA", "BEAU"): "VIG|BEAU", ("PA", "VARB"): "VARB",
           ("CA", "VIG"): "VIG", ("CA", "BEAU"): "BEAU|VARB", ("CA", "VARB"): "BEAU|VARB"}
# K1, solved and published (not K4 data): the KRYPTOS tableau with key PALIMPSEST (R134's gate literal)
K1_CT = "EMUFPHZLRFAXYUSDJKZLDKRNSHGNFIVJYQTQUXQBQVYUVLLTREVJYQTMKYRDMFD"
K1_PT = "BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCEOFIQLUSION"
K1_CT_FILE = "archive/2026-10-27_solver_and_carter_excerpts/source_excerpts/cia_k1k3_cipher_drop_q.txt"
K1_PT_FILE = "k4kit/data/k1k3_plaintext.txt"


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rand_text(rng, n):
    return "".join(rng.choice(AZ) for _ in range(n))


def rand_alphabet(rng):
    a = list(AZ)
    rng.shuffle(a)
    return "".join(a)


# ---------------------------------------------------------------- the gate's own cipher and checker
def encrypt(mode, op, alph, free, num, pt, keytext):
    """Mode PA: plaintext alphabet = free, cipher alphabet = alph. Mode CA: plaintext alphabet = alph, cipher
    alphabet = free. VIG c = C[x + k], VARB c = C[x - k], BEAU c = C[k - x], x = P^-1(p), k = rank in numbering."""
    P, Cc = (free, alph) if mode == "PA" else (alph, free)
    out = []
    for p, kl in zip(pt, keytext):
        x, k = P.index(p), NUMS[num].index(kl)
        i = {"VIG": x + k, "VARB": x - k, "BEAU": k - x}[op]
        out.append(Cc[i % 26])
    return "".join(out)


def brute(mode, op, alph, num, ct, want, keytext):
    """(V, V1, drops) of one setting from the inverted cipher equation of op, by checking every pair.
    Mode PA: the unknown is the plaintext rank x = P^-1(p), bijective with p. Mode CA: the unknown is the cipher rank
    C^-1(c), bijective with c."""
    pos = [i for i in range(N) if want[i] != "?"]
    vals, labs = [], []
    for i in pos:
        k = NUMS[num].index(keytext[i])
        if mode == "PA":
            c = alph.index(ct[i])
            vals.append({"VIG": c - k, "VARB": c + k, "BEAU": k - c}[op] % 26)
            labs.append(want[i])
        else:
            x = alph.index(want[i])
            vals.append({"VIG": x + k, "VARB": x - k, "BEAU": k - x}[op] % 26)
            labs.append(ct[i])
    n = len(pos)
    inv = [0] * n
    V = 0
    for x in range(n):
        for y in range(x + 1, n):
            if (vals[x] == vals[y]) != (labs[x] == labs[y]):
                V += 1
                inv[x] += 1
                inv[y] += 1
    V1 = min(V - inv[j] for j in range(n))
    drops = [j for j in range(n) if V > 0 and V - inv[j] == 0]
    return V, V1, drops


def hit_tuple(mode, op, aname, num, doc, direction, off, V, V1, drops):
    return ("EXACT" if V == 0 else "DROP", str(doc), direction, num, aname, OPCLASS[(mode, op)], str(off), str(V),
            str(V1), ",".join(str(j) for j in drops))


def crib_of(pt):
    return "".join(pt[i] if i in POS else "?" for i in range(N))


# ---------------------------------------------------------------- plants on corpus documents
def pick_doc(rng, docs, cum, n, allowed=None):
    """Even n: a document chosen uniformly; odd n: chosen by letter count. allowed: restrict to these indices."""
    while True:
        if n % 2 == 0:
            d = rng.randrange(len(docs))
        else:
            g = rng.randrange(cum[-1])
            d = next(i for i, c in enumerate(cum) if c > g)
        if allowed is None or d in allowed:
            return d


def make_plant(rng, docs, cum, mode, kind, n, allowed=None):
    d = pick_doc(rng, docs, cum, n, allowed)
    direction = rng.choice(("fwd", "rev"))
    text = docs[d][1] if direction == "fwd" else docs[d][1][::-1]
    off = rng.randrange(0, len(text) - N + 1)
    keytext = text[off:off + N]
    num = rng.choice(("AZ", "KRY"))
    aname = rng.choice(sorted(ALPHABETS))
    op = rng.choice(("VIG", "VARB", "BEAU"))
    free = rand_alphabet(rng)
    pt = rand_text(rng, N)
    ct = encrypt(mode, op, ALPHABETS[aname], free, num, pt, keytext)
    want = crib_of(pt)
    j = None
    if kind == "DROP":
        j = rng.randrange(len(POS))
        i = POS[j]
        if mode == "PA":
            want = want[:i] + rng.choice([c for c in AZ if c != want[i]]) + want[i + 1:]
        else:
            ct = ct[:i] + rng.choice([c for c in AZ if c != ct[i]]) + ct[i + 1:]
    V, V1, drops = brute(mode, op, ALPHABETS[aname], num, ct, want, keytext)
    ok_construction = V1 == 0 and (V == 0 if kind == "EXACT" else (V == 0 or j in drops))
    exp = hit_tuple(mode, op, aname, num, d, direction, off, V, V1, drops)
    return {"mode": mode, "kind": kind, "doc": d, "doc_id": docs[d][0], "dir": direction, "offset": off, "num": num,
            "alphabet": aname, "op": op, "drop_index": j, "ct": ct, "want": want, "expected": exp,
            "brute_V": V, "construction_ok": ok_construction}


def plant_record(pl, found):
    return {k: pl[k] for k in ("mode", "kind", "doc_id", "dir", "offset", "num", "alphabet", "op", "drop_index",
                               "brute_V")} | {"expected_verdict": pl["expected"][0], "found": found}


# ---------------------------------------------------------------- gates
def g1_algebra(rng, binary, work):
    """168 single-window plants plus the K1 worked example, kernel and reference."""
    cases, texts = [], []
    for mode in ("PA", "CA"):
        for aname in ALPHABETS:
            for op in ("VIG", "VARB", "BEAU"):
                for num in ("AZ", "KRY"):
                    for _ in range(2):
                        keytext = rand_text(rng, N)
                        free = rand_alphabet(rng)
                        pt = rand_text(rng, N)
                        ct = encrypt(mode, op, ALPHABETS[aname], free, num, pt, keytext)
                        cases.append((mode, op, aname, num, ct, crib_of(pt), keytext))
                        texts.append(keytext)
    k1_key = ("PALIMPSEST" * 10)[:N]
    texts.append(k1_key)
    k1_doc = len(texts) - 1
    corpus = Path(work) / "g1_corpus.bin"
    C.write_bin(texts, corpus)
    lens, text = C.read_bin(corpus)
    nd = len(texts)
    jobs, expected, bad = [], [], []
    for d, (mode, op, aname, num, ct, want, keytext) in enumerate(cases):
        V, V1, drops = brute(mode, op, ALPHABETS[aname], num, ct, want, keytext)
        if V != 0:
            bad.append(("brute", d))
        expected.append(hit_tuple(mode, op, aname, num, d, "fwd", 0, 0, 0, []))
        jobs.append((binary, mode, ct, want, corpus, d, nd))
    k1_ct = K1_CT + "A" * (N - len(K1_CT))
    k1_want = K1_PT + "?" * (N - len(K1_PT))
    k1_exp = {"PA": ("EXACT", str(k1_doc), "fwd", "KRY", "KRY", "VIG|BEAU", "0", "0", "0", ""),
              "CA": ("EXACT", str(k1_doc), "fwd", "KRY", "KRY", "VIG", "0", "0", "0", "")}
    for mode in ("PA", "CA"):
        jobs.append((binary, mode, k1_ct, k1_want, corpus, k1_doc, nd))
    res = K.run_many(jobs)
    for d, (r, exp) in enumerate(zip(res, expected)):
        mode, _, _, _, ct, want, _ = cases[d]
        if exp not in r["hits"]:
            bad.append(("kernel", d))
        rr = R.scan_docs(mode, ct, want, lens, text, [d])
        if exp not in rr["hits"]:
            bad.append(("reference", d))
        if K.agree(r, rr):
            bad.append(("disagree", d))
    k1 = {}
    for mode, r in zip(("PA", "CA"), res[len(cases):]):
        rr = R.scan_docs(mode, k1_ct, k1_want, lens, text, [k1_doc])
        k1[mode] = {"kernel": k1_exp[mode] in r["hits"], "reference": k1_exp[mode] in rr["hits"],
                    "checked_positions": r["checked_positions"]}
    ct_file = "".join(c for c in (ROOT / K1_CT_FILE).read_text() if "A" <= c <= "Z")
    pt_file = (ROOT / K1_PT_FILE).read_text().strip()
    k1_literal = ct_file.startswith(K1_CT) and pt_file.startswith(K1_PT)
    tables = (R.ALNAMES == list(ALPHABETS) and R.ALPHS == list(ALPHABETS.values()))
    src = K.SOURCE.read_text()
    tables &= all(f'"{a}"' in src for a in ALPHABETS.values())
    ok = (not bad and len(cases) == 168 and k1_literal and tables
          and all(v["kernel"] and v["reference"] and v["checked_positions"] == 63 for v in k1.values()))
    return {"pass": ok, "plants": len(cases), "failures": bad[:50], "k1_example": k1,
            "k1_literals_match_files": k1_literal, "alphabet_tables_match": tables}


def g2_plants(rng, docs, cum, binary, corpus, nd):
    sched = [("PA", "EXACT")] * 100 + [("CA", "EXACT")] * 100 + [("PA", "DROP")] * 50 + [("CA", "DROP")] * 50
    plants = [make_plant(rng, docs, cum, mode, kind, n) for n, (mode, kind) in enumerate(sched)]
    res = K.run_many([(binary, p["mode"], p["ct"], p["want"], corpus, p["doc"], nd) for p in plants])
    found = {}
    misses = []
    for p, r in zip(plants, res):
        ok = p["construction_ok"] and p["expected"] in r["hits"] and r["docs_scanned"] == 1 and r["selfchecks"] > 0
        key = f'{p["mode"]}_{p["kind"]}'
        found.setdefault(key, [0, 0])
        found[key][0] += ok
        found[key][1] += 1
        if not ok:
            misses.append(plant_record(p, False))
    verdicts = {}
    for p in plants:
        verdicts.setdefault(f'{p["mode"]}_{p["kind"]}', {}).setdefault(p["expected"][0], 0)
        verdicts[f'{p["mode"]}_{p["kind"]}'][p["expected"][0]] += 1
    ok = all(v[0] == v[1] for v in found.values()) and sum(v[1] for v in found.values()) == 300
    return {"pass": ok, "found": {k: v[0] for k, v in found.items()}, "total": {k: v[1] for k, v in found.items()},
            "brute_verdicts": verdicts, "misses": misses}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw132", type=Path, required=True)
    ap.add_argument("--raw134", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit("REFUSED: gate output exists; no overwrite or retry")
    if ROOT in a.work.resolve().parents or a.work.resolve() == ROOT:
        raise SystemExit("REFUSED: --work must be outside the repository")
    a.work.mkdir(parents=True, exist_ok=True)
    t0w, t0c = time.time(), time.process_time()
    rng = random.Random(SEED)
    res = {"round": "R135", "seed": SEED, "source_sha256": {f: sha_file(ROOT / f) for f in SOURCE_FILES}}
    binary, res["kernel_build"] = K.build(a.work)

    # G0 corpus
    docs = C.load(a.raw132, a.raw134)
    s = C.summary(docs)
    corpus = a.work / "corpus135.bin"
    s["bin_sha256"] = C.write_bin([t for _, t in docs], corpus)
    lens, text = C.read_bin(corpus)
    g0 = (s["documents"] == 690 and s["letters"] == 33_816_697 and s["window_starts_per_direction"] == 33_750_457
          and lens == [len(t) for _, t in docs])
    res["G0_corpus"] = {"pass": g0, **s}
    print("G0", g0, s["documents"], s["letters"], s["corpus_sha256"], flush=True)
    nd = len(docs)
    cum, c = [], 0
    for _, t in docs:
        c += len(t)
        cum.append(c)
    res["load_s"] = round(time.time() - t0w, 2)

    # G1 algebra
    t = time.time()
    res["G1_algebra"] = g1_algebra(rng, binary, a.work) | {"seconds": round(time.time() - t, 1)}
    print("G1", res["G1_algebra"]["pass"], res["G1_algebra"]["seconds"], "s", flush=True)

    # G2 plants, each against its whole source document
    t = time.time()
    res["G2_plants"] = g2_plants(rng, docs, cum, binary, corpus, nd) | {"seconds": round(time.time() - t, 1)}
    print("G2", res["G2_plants"]["pass"], res["G2_plants"]["found"], res["G2_plants"]["seconds"], "s", flush=True)

    # G3 end to end, full corpus in the plant's mode
    t = time.time()
    g3 = []
    for n, (mode, kind) in enumerate((("PA", "EXACT"), ("PA", "DROP"), ("CA", "EXACT"), ("CA", "DROP"))):
        p = make_plant(rng, docs, cum, mode, kind, n)
        r = K.scan(binary, mode, p["ct"], p["want"], corpus)
        ok = (p["construction_ok"] and p["expected"] in r["hits"] and r["docs_scanned"] == nd
              and r["settings"] == 33_750_457 * 56 and not r["hits_truncated"])
        others = [h for h in r["hits"] if h != p["expected"]]
        g3.append(plant_record(p, ok) | {"settings": r["settings"], "selfchecks": r["selfchecks"],
                                         "other_exact": sum(h[0] == "EXACT" for h in others),
                                         "other_drop": sum(h[0] == "DROP" for h in others),
                                         "min_V": r["min_V"], "min_V1": r["min_V1"]})
        print("G3", mode, kind, ok, "other hits", len(others), flush=True)
    res["G3_end_to_end"] = {"pass": all(x["found"] for x in g3), "plants": g3, "seconds": round(time.time() - t, 1)}

    # G4 kernel vs reference, documents with index = 0 (mod 10), both modes
    t = time.time()
    sel = [d for d in range(nd) if d % 10 == 0]
    want_settings = sum(len(docs[d][1]) - 96 for d in sel) * 56
    inputs = [("random", rand_text(rng, N), crib_of(rand_text(rng, N)), None),
              ("random", rand_text(rng, N), crib_of(rand_text(rng, N)), None)]
    p = make_plant(rng, docs, cum, "PA", "EXACT", 0, allowed=set(sel))
    inputs.append(("PA_EXACT_plant", p["ct"], p["want"], p))
    p = make_plant(rng, docs, cum, "CA", "DROP", 1, allowed=set(sel))
    inputs.append(("CA_DROP_plant", p["ct"], p["want"], p))
    g4, total_dis = [], 0
    for label, ct, want, pl in inputs:
        for mode in ("PA", "CA"):
            k = K.run_part(binary, mode, ct, want, corpus, 0, 10)
            r = R.scan(mode, ct, want, lens, text, sel, workers=4)
            dis = K.agree(k, r)
            if k["settings"] != want_settings or k["docs_scanned"] != len(sel) or k["selfchecks"] == 0:
                dis.append("kernel_coverage")
            rec = {"input": label, "mode": mode, "disagreements": dis, "settings": k["settings"],
                   "kernel_hits": len(k["hits"]), "reference_hits": len(r["hits"]), "selfchecks": k["selfchecks"],
                   "min_V": k["min_V"], "min_V1": k["min_V1"]}
            if pl is not None and pl["mode"] == mode:
                rec["plant_found_kernel"] = pl["construction_ok"] and pl["expected"] in k["hits"]
                rec["plant_found_reference"] = pl["expected"] in r["hits"]
                if not (rec["plant_found_kernel"] and rec["plant_found_reference"]):
                    dis.append("plant_missed")
            total_dis += len(dis)
            g4.append(rec)
            print("G4", label, mode, "disagreements", dis, flush=True)
    res["G4_implementations"] = {"pass": total_dis == 0, "documents": len(sel), "settings_per_mode": want_settings,
                                 "runs": g4, "disagreements": total_dis, "seconds": round(time.time() - t, 1)}

    # G5 descriptive: random inputs, full corpus, both modes
    g5 = []
    for _ in range(3):
        ct, want = rand_text(rng, N), crib_of(rand_text(rng, N))
        for mode in ("PA", "CA"):
            t = time.time()
            r = K.scan(binary, mode, ct, want, corpus)
            g5.append({"mode": mode, "settings": r["settings"], "exact": r["exact"], "drop": r["drop"],
                       "min_V": r["min_V"], "n_min_V": r["n_min_V"], "min_V1": r["min_V1"],
                       "n_min_V1": r["n_min_V1"], "selfchecks": r["selfchecks"], "seconds": round(time.time() - t, 1)})
            print("G5", mode, r["exact"], r["drop"], r["min_V"], r["min_V1"], g5[-1]["seconds"], "s", flush=True)
    res["G5_random_descriptive"] = g5

    go = (res["G0_corpus"]["pass"] and res["G1_algebra"]["pass"] and res["G2_plants"]["pass"]
          and res["G3_end_to_end"]["pass"] and res["G4_implementations"]["pass"])
    res["gate_verdict"] = "GO" if go else "NO-GO"
    res["status"] = "COMPLETE"
    res["wall_s"] = round(time.time() - t0w, 2)
    res["cpu_s_main_process"] = round(time.process_time() - t0c, 2)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(res, indent=1) + "\n")
    print("GATE", res["gate_verdict"], res["wall_s"], "s", flush=True)


if __name__ == "__main__":
    main()
