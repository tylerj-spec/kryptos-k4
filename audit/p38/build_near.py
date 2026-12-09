#!/usr/bin/env python3
"""P38-dev (registered as P36-dev): near-O3 rival constructions for the frozen P33 solver (Claude Code, development only).

Every construction here is outside the frozen O3 family (plaintext autokey, lag 24-33, one alphabet AZ or KA used as
PA = CA = KN, modes VIG/VARB/BEAU), but each differs from it in only one respect. The output challenges.json has the
schema and menu the frozen solver accepts; truth.json holds the plaintext and parameters. No K4 data is read.

Usage: python3 -I audit/p38/build_near.py --pool DIR --out DIR [--dev-seed P36_DEV_NEAR_O3] [--per 24]
"""
import argparse
import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "audit" / "p33"))
import builder as B  # noqa: E402  (frozen P33 builder: pool windows, word list, phrases, Porta)
import grammar as G  # noqa: E402
import sealing as S  # noqa: E402

N = 97
AZ, KA = G.AZ, G.keyed_alphabet("KRYPTOS")
MODES = ("VIG", "VARB", "BEAU")
O3_LAGS = tuple(range(24, 34))
SHORT_LAGS = tuple(range(2, 24))
LONG_LAGS = tuple(range(34, 48))
CONSTRUCTIONS = ("R01_ctak_in", "R02_ctak_out", "R03_ptak_short", "R04_ptak_long", "R05_ptak_word",
                 "R06_ptak_mixed", "R07_ptak_shift", "R08_ptak_prog", "R09_ptak_twolag", "R10_ptak_porta")


@dataclass
class ShiftAutokey:        # key = KN[KN^-1(p[i-L]) + m]; the primer is used as written
    primer: str
    kn: str
    m: int
    tag: str = "RIVAL"
    position_keyed: bool = False

    def key(self, i, pt, ct):
        L = len(self.primer)
        return self.primer[i] if i < L else self.kn[(self.kn.index(pt[i - L]) + self.m) % 26]


@dataclass
class ProgAutokey:         # key = KN[KN^-1(p[i-L]) + s*(i-L)]
    primer: str
    kn: str
    s: int
    tag: str = "RIVAL"
    position_keyed: bool = False

    def key(self, i, pt, ct):
        L = len(self.primer)
        return self.primer[i] if i < L else self.kn[(self.kn.index(pt[i - L]) + self.s * (i - L)) % 26]


@dataclass
class TwoLagAutokey:       # key = KN[KN^-1(p[i-L1]) + KN^-1(p[i-L2])] once i >= L2; primer of length L2 before
    primer: str
    kn: str
    l1: int
    tag: str = "RIVAL"
    position_keyed: bool = False

    def key(self, i, pt, ct):
        L2 = len(self.primer)
        if i < L2:
            return self.primer[i]
        return self.kn[(self.kn.index(pt[i - self.l1]) + self.kn.index(pt[i - L2])) % 26]


def porta_autokey_encrypt(pt, primer):
    ks = primer + pt[:len(pt) - len(primer)]
    return B.porta(pt, ks)


def porta_autokey_decrypt(ct, primer):
    L, out = len(primer), []
    for i, c in enumerate(ct):
        k = primer[i] if i < L else out[i - L]
        out.append(B.porta(c, k))      # Porta is reciprocal letter by letter
    return "".join(out)


def pick_alph(rng):
    return ("AZ", AZ) if rng.randbelow(2) == 0 else ("KA", KA)


def word_alphabet(rng, words):
    while True:
        w = B.pick_word(rng, words, 5, 10)
        a = G.keyed_alphabet(w)
        if a not in (AZ, KA):
            return w, a


def build_one(rng, cons, pool, words):
    k, start, pt = pool.window(rng, N, "U")
    rec = {"construction": cons, "condition": "plain", "source": {"doc": pool.docs[k][0], "start": start, "form": "U"}}
    mode = rng.choice(MODES)
    p = {"mode": mode}
    if cons == "R10_ptak_porta":
        L = rng.choice(O3_LAGS)
        primer = B.phrase(rng, words, L)
        ct = porta_autokey_encrypt(pt, primer)
        assert porta_autokey_decrypt(ct, primer) == pt
        rec.update({"params": {"lag": L, "primer": primer, "tableau": "porta"}, "plaintext": pt, "ciphertext": ct})
        return rec
    kind, alph = pick_alph(rng)
    pa = ca = kn = alph
    if cons in ("R01_ctak_in", "R02_ctak_out"):
        L = rng.choice(O3_LAGS if cons == "R01_ctak_in" else SHORT_LAGS + LONG_LAGS)
        sched = G.Autokey(B.phrase(rng, words, L), "ct")
    elif cons in ("R03_ptak_short", "R04_ptak_long"):
        L = rng.choice(SHORT_LAGS if cons == "R03_ptak_short" else LONG_LAGS)
        sched = G.Autokey(B.phrase(rng, words, L), "pt")
    elif cons == "R05_ptak_word":
        L = rng.choice(O3_LAGS)
        w, alph = word_alphabet(rng, words)
        kind, pa = "WORD", alph
        ca = kn = alph
        p["alphabet_word"] = w
        sched = G.Autokey(B.phrase(rng, words, L), "pt")
    elif cons == "R06_ptak_mixed":
        L = rng.choice(O3_LAGS)
        kind = "PA=" + kind + ",CA=KN=" + ("KA" if kind == "AZ" else "AZ")
        ca = kn = KA if alph == AZ else AZ
        sched = G.Autokey(B.phrase(rng, words, L), "pt")
    elif cons == "R07_ptak_shift":
        L = rng.choice(O3_LAGS)
        m = rng.randint(1, 25)
        p["shift"] = m
        sched = ShiftAutokey(B.phrase(rng, words, L), kn, m)
    elif cons == "R08_ptak_prog":
        L = rng.choice(O3_LAGS)
        s = rng.randint(1, 25)
        p["step"] = s
        sched = ProgAutokey(B.phrase(rng, words, L), kn, s)
    elif cons == "R09_ptak_twolag":
        L = rng.choice(O3_LAGS)
        d = rng.randint(1, 10)
        p["lag2"] = L + d
        sched = TwoLagAutokey(B.phrase(rng, words, L + d), kn, L)
    else:
        raise ValueError(cons)
    primer = sched.primer
    p.update({"lag": L, "primer": primer, "alphabet": kind})
    tab = G.Tableau(sched, pa, ca, kn, mode)
    wf = G.Workflow(cons, [tab])
    ct, trail = wf.encrypt(pt)
    assert wf.decrypt(ct, trail) == pt and len(ct) == N
    rec.update({"params": p, "plaintext": pt, "ciphertext": ct})
    return rec


def build(seed, docs, per):
    words = B.keyword_list()
    pool = B.Pool(docs)
    cons = [c for c in CONSTRUCTIONS for _ in range(per)]
    S.DRBG(seed, "p36/order").shuffle(cons)
    truths, public = [], []
    for i, c in enumerate(cons):
        cid = f"R{i + 1:04d}"
        rec = build_one(S.DRBG(seed, f"p36/challenge/{i}"), c, pool, words)
        rec["id"] = cid
        truths.append(rec)
        public.append({"id": cid, "ciphertext": rec["ciphertext"], "commitment": S.commitment(seed, cid, rec)})
    head = {"schema": "p33-challenges-v1", "menu": B.MENU_VERSION, "seed_kind": "dev", "p36": "near-O3 rivals",
            "seed_commitment": S.seed_commitment(seed), "pool_documents": len(docs),
            "constructions": {c: per for c in CONSTRUCTIONS}, "n": len(public)}
    return dict(head, challenges=public), dict(head, schema="p36-truth-v1", pool_manifest=B.pool_manifest(docs),
                                               truths=truths)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dev-seed", default="P36_DEV_NEAR_O3")
    ap.add_argument("--per", type=int, default=24)
    a = ap.parse_args(argv)
    seed = S.dev_seed(a.dev_seed)
    docs = B.load_pool(Path(a.pool))
    ch, truth = build(seed, docs, a.per)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    B.write_json(out / "challenges.json", ch)
    B.write_json(out / "truth.json", truth)
    h = hashlib.sha256((out / "challenges.json").read_bytes()).hexdigest()
    print(f"P36-dev build: {ch['n']} challenges ({a.per} per construction), menu {ch['menu']}, "
          f"seed commitment {ch['seed_commitment']}, challenges.json sha256 {h}")


if __name__ == "__main__":
    main()
