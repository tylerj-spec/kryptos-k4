#!/usr/bin/env python3
"""P33 challenge builder: public code, deterministic in a seed (audit/p33/DESIGN.md sections 2-4 and 9).

Synthetic only. Reads no K4 file, no published K4 letter, position or mask.

Usage
  # development (pilot) build: public seed name, truth written in clear
  python3 -I audit/p33/builder.py --dev-seed P33_DEV_SEED_1 --pool DIR_OR_JSONL --out OUTDIR [--counts D1=30,...]
  # sealed acceptance build (CI only): seed from the environment variable named by --seed-env
  python3 -I audit/p33/builder.py --seed-env P33_SEED --pool DIR --out OUTDIR --counts ...
  (or --seed-file FILE holding the 64 hex characters)

Outputs (OUTDIR)
  challenges.json  public: id, 97-letter ciphertext, salted commitment of the truth record; seed commitment
  truth.json       development builds only: the truth records in clear
  truth.sealed     sealed builds only: every truth record, encrypted and authenticated (sealing.py)

The builder prints counts and hashes only, never a truth field, and turns any exception in a sealed build into a
generic message, so a CI log cannot leak a plaintext, a book id or a key.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit" / "p32"))
sys.path.insert(0, str(ROOT / "r118"))
import grammar as G  # noqa: E402
import masks118 as M118  # noqa: E402
import sealing as S  # noqa: E402

N = 97
AZ = G.AZ
KA = G.keyed_alphabet("KRYPTOS")
MODES = ("VIG", "VARB", "BEAU")
# Constructions with an English plaintext (they take text and error conditions). Which of them are *scored* as
# recoverable families and which as confusers is the menu's "strata" (menu 2 moves O1/O2 to the confusers).
RECOVERABLE = ("D1", "D2", "D3", "D4", "O1", "O2", "O3")
NEGATIVE = ("N1", "N2", "N3")
FAMILIES = RECOVERABLE + NEGATIVE
N3_TYPES = ("columnar", "porta", "bifid", "hill2", "playfair", "progressive")
WORDS_FILE = ROOT / "k4kit" / "data" / "word_model_orth.tsv"

# Registered ranges of the development menu. PREREGISTRATION.md freezes a menu version before acceptance.
MENU_V1 = {
    "id": "p33-dev-menu-1",
    "keyword_len": (4, 12),            # D1/D3/D4 periodic keyword (K1 PALIMPSEST 10, K2 ABSCISSA 8)
    "sheet_width": (4, 24),            # D2/D3/D4 sheet widths (K3 used 42 and 14 on 336 letters)
    "o3_lags": tuple(range(24, 34)) + tuple(range(48, 73)),   # L188 weak/OPEN lags for one tier alphabet
    "n3_keyword_len": (5, 10),
    "condition_rates": {"plain": 2, "masked": 1, "error": 1},  # out of 4
    "errors": {
        "D1": ("slip", "misspell", "omit"), "D2": ("misspell",), "D3": ("slip", "misspell", "omit"),
        "D4": ("slip", "misspell", "omit"), "O1": ("misspell", "omit"), "O2": ("misspell", "omit"),
        "O3": ("slip", "misspell", "omit"),
    },
    "omit_range": (5, 92),             # carving omission index range in the 98-letter ciphertext
    "strata": {"recoverable": RECOVERABLE, "negative": NEGATIVE},
}
# Menu 2 (DESIGN 9.7, pilot findings): O3 only at lags 24-33 (48-72 are not identifiable at 97 letters);
# O1/O2 are built exactly as in menu 1 but scored as confusers (no solver recovers them exactly at 97 letters:
# R59 holdout 0/20 exact; O2 has no solver), so the right answer on them is OTHER or ABSTAIN.
# N3's progressive key with step 13 repeats every 2m letters: it is a periodic Vigenere (D1) with a non-word key,
# not an out-of-menu cipher, so menu 2 redraws that step (other draws are unchanged).
MENU_V2 = dict(MENU_V1, id="p33-dev-menu-2", o3_lags=tuple(range(24, 34)), progressive_exclude=(13,),
               strata={"recoverable": ("D1", "D2", "D3", "D4", "O3"), "negative": ("N1", "N2", "N3", "O1", "O2")})
MENUS = {m["id"]: m for m in (MENU_V1, MENU_V2)}
MENU_VERSION = MENU_V2["id"]
MENU = MENUS[MENU_VERSION]
DEV_COUNTS = {"D1": 8, "D2": 8, "D3": 8, "D4": 8, "O1": 8, "O2": 8, "O3": 8, "N1": 8, "N2": 8, "N3": 12}


# ---------------------------------------------------------------- word list and pool
def keyword_list(path=WORDS_FILE, top=30000):
    """Words of 4-12 letters among the `top` most frequent standard spellings of the registered word model."""
    rows = []
    for line in Path(path).read_text().splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].isalpha():
            lp = float(parts[1])
            if lp > -1e99:
                rows.append((-lp, parts[0]))
    rows.sort()
    words = [w for _, w in rows[:top]]
    by_len = {}
    for w in words:
        if 2 <= len(w) <= 12:
            by_len.setdefault(len(w), []).append(w)
    for L in by_len:
        by_len[L].sort()
    return by_len


GUT_START = re.compile(r"\*\*\*\s*START OF (THE|THIS) PROJECT GUTENBERG[^\n]*\n", re.I)
GUT_END = re.compile(r"\*\*\*\s*END OF (THE|THIS) PROJECT GUTENBERG", re.I)


def strip_gutenberg(text):
    m = GUT_START.search(text)
    if m:
        text = text[m.end():]
    m = GUT_END.search(text)
    if m:
        text = text[:m.start()]
    return text


def load_pool(path):
    """[(doc_id, text)] sorted by id: a directory of *.txt files (id = file stem) or a JSONL file {id, text}."""
    p = Path(path)
    docs = []
    if p.is_dir():
        for f in sorted(p.glob("*.txt")):
            docs.append((f.stem, strip_gutenberg(f.read_text(encoding="utf-8", errors="replace"))))
    else:
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                docs.append((str(r["id"]), strip_gutenberg(r["text"])))
    docs.sort()
    return docs


def pool_manifest(docs):
    return [{"id": d, "sha256": hashlib.sha256(t.encode("utf-8")).hexdigest(),
             "letters": sum(c.isascii() and c.isalpha() for c in t)} for d, t in docs]


class Pool:
    """Word-aligned letter windows of each document in form U (as written), G or T (R118 masks)."""

    def __init__(self, docs):
        self.docs = docs
        self._cache = {}

    def _form(self, k, kind):
        key = (k, kind)
        if key not in self._cache:
            pieces = []
            for t in M118.tokens(self.docs[k][1]):
                w = M118.form([t], kind)
                if w:
                    pieces.append(w)
            starts, pos = [], 0
            for w in pieces:
                starts.append(pos)
                pos += len(w)
            self._cache[key] = ("".join(pieces), starts)
        return self._cache[key]

    def window(self, rng, n, kind="U", avoid=None):
        """(doc index, start letter, n letters) from a random document != avoid, starting at a word."""
        for _ in range(1000):
            k = rng.randbelow(len(self.docs))
            if k == avoid:
                continue
            letters, starts = self._form(k, kind)
            ok = [s for s in starts if s + n <= len(letters)]
            if not ok:
                continue
            s = ok[rng.randbelow(len(ok))]
            return k, s, letters[s:s + n]
        raise RuntimeError("pool has no usable window")


# ---------------------------------------------------------------- helpers
def pick_word(rng, words, lo, hi):
    L = rng.randint(lo, hi)
    return rng.choice(words[L])


def pick_alphabet(rng, words, allow_word):
    kinds = ("AZ", "KA", "WORD") if allow_word else ("AZ", "KA")
    k = rng.choice(kinds)
    if k == "AZ":
        return {"kind": "AZ", "alphabet": AZ}
    if k == "KA":
        return {"kind": "KA", "alphabet": KA}
    w = pick_word(rng, words, 5, 10)
    return {"kind": "WORD", "word": w, "alphabet": G.keyed_alphabet(w)}


def turn_route(n, widths, cw):
    idx = list(range(n))
    for w in widths:
        perm = G.irregular_turn_perm(n, w, cw)
        idx = [idx[p] for p in perm]
    return idx


def phrase(rng, words, L):
    out = ""
    while len(out) < L:
        out += rng.choice(words[rng.randint(2, 9)])
    return out[:L]


# ---------------------------------------------------------------- out-of-menu ciphers (N3), builder side
def square25(word):
    a = G.keyed_alphabet(word.replace("J", "I")).replace("J", "")
    assert len(a) == 25
    return a


def porta(pt, key):
    out = []
    for i, p in enumerate(pt):
        t = AZ.index(key[i % len(key)]) // 2
        x = AZ.index(p)
        out.append(AZ[13 + (x + t) % 13] if x < 13 else AZ[(x - 13 - t) % 13])
    return "".join(out)


def bifid(pt, sq, period):
    pt = pt.replace("J", "I")
    out = []
    for b in range(0, len(pt), period):
        blk = pt[b:b + period]
        rows = [sq.index(c) // 5 for c in blk]
        cols = [sq.index(c) % 5 for c in blk]
        seq = rows + cols
        out.extend(sq[seq[2 * i] * 5 + seq[2 * i + 1]] for i in range(len(blk)))
    return "".join(out)


def hill2(pt, m):
    a, b, c, d = m
    out = []
    for i in range(0, len(pt) - 1, 2):
        x, y = AZ.index(pt[i]), AZ.index(pt[i + 1])
        out.append(AZ[(a * x + b * y) % 26])
        out.append(AZ[(c * x + d * y) % 26])
    return "".join(out)


def playfair_prepare(pt, n):
    s = pt.replace("J", "I")
    out, i = [], 0
    while len(out) < n and i < len(s):
        a = s[i]
        b = s[i + 1] if i + 1 < len(s) else "X"
        if a == b:
            out += [a, "X" if a != "X" else "Q"]
            i += 1
        else:
            out += [a, b]
            i += 2
    return "".join(out)[:n]


def playfair(prepared, sq):
    out = []
    for i in range(0, len(prepared), 2):
        a, b = prepared[i], prepared[i + 1]
        ra, ca = divmod(sq.index(a), 5)
        rb, cb = divmod(sq.index(b), 5)
        if ra == rb:
            out += [sq[ra * 5 + (ca + 1) % 5], sq[rb * 5 + (cb + 1) % 5]]
        elif ca == cb:
            out += [sq[((ra + 1) % 5) * 5 + ca], sq[((rb + 1) % 5) * 5 + cb]]
        else:
            out += [sq[ra * 5 + cb], sq[rb * 5 + ca]]
    return "".join(out)


def columnar_irregular(pt, keyword):
    w = len(keyword)
    order = sorted(range(w), key=lambda i: (keyword[i], i))
    return "".join(pt[c::w] for c in order)


def progressive(pt, word, step):
    m = len(word)
    return "".join(AZ[(AZ.index(p) + AZ.index(word[i % m]) + step * (i // m)) % 26] for i, p in enumerate(pt))


# ---------------------------------------------------------------- one challenge
def choose_condition(rng, fam, menu=MENU):
    if fam not in RECOVERABLE:
        return "plain"
    r = menu["condition_rates"]
    x = rng.randbelow(sum(r.values()))
    if x < r["plain"]:
        return "plain"
    if x < r["plain"] + r["masked"]:
        return "masked:" + rng.choice(("G", "T"))
    return "error:" + rng.choice(menu["errors"][fam])


def tableau_stage(sched, alph, mode, slips=None, pa=None):
    a = alph["alphabet"]
    return G.Tableau(sched, pa or a, a, a, mode, slips)


def build_one(rng, fam, pool, words, menu=MENU):
    MENU = menu  # noqa: N806 (the registered ranges of this build's menu)
    cond = choose_condition(rng, fam, menu)
    err = cond.split(":")[1] if cond.startswith("error:") else None
    kind = cond.split(":")[1] if cond.startswith("masked:") else "U"
    n_pt = N + 1 if err == "omit" else N
    rec = {"family": fam, "condition": cond, "menu": menu["id"]}

    if fam == "N2":
        ct = rng.letters(N)
        rec.update({"params": {}, "plaintext": None, "ciphertext": ct, "source": None})
        return rec

    k, start, pt = pool.window(rng, n_pt, kind)
    rec["source"] = {"doc": pool.docs[k][0], "start": start, "form": kind}
    intended = pt
    params = {}
    if err == "misspell":
        pos = rng.randbelow(n_pt)
        new = rng.choice([c for c in AZ if c != pt[pos]])
        pt = pt[:pos] + new + pt[pos + 1:]
        params["misspell"] = {"index": pos, "letter": new, "intended": intended[pos]}
    slips = None
    if err == "slip":
        pos = rng.randbelow(n_pt)
        slips = {pos: None}            # letter filled in once the scheduled key letter is known

    stages = []
    if fam == "N3":
        sub = rng.choice(N3_TYPES)
        params["n3_type"] = sub
        word = pick_word(rng, words, *MENU["n3_keyword_len"])
        if sub == "columnar":
            ct = columnar_irregular(pt, word)
            params["keyword"] = word
        elif sub == "porta":
            word = pick_word(rng, words, *MENU["keyword_len"])
            ct = porta(pt, word)
            params["keyword"] = word
        elif sub == "bifid":
            per = rng.randint(5, 9)
            ct = bifid(pt, square25(word), per)
            params.update({"keyword": word, "period": per})
        elif sub == "hill2":
            while True:
                m = tuple(rng.randbelow(26) for _ in range(4))
                det = (m[0] * m[3] - m[1] * m[2]) % 26
                if det % 2 and det % 13:
                    break
            null = rng.choice(AZ)
            ct = hill2(pt[:96], m) + null
            params.update({"matrix": list(m), "null": null})
        elif sub == "playfair":
            prep = playfair_prepare(pt, 96)
            null = rng.choice(AZ)
            ct = playfair(prep, square25(word)) + null
            params.update({"keyword": word, "prepared": prep, "null": null})
        else:
            word = pick_word(rng, words, *MENU["keyword_len"])
            step = rng.randint(1, 25)
            while step in MENU.get("progressive_exclude", ()):     # menu 2: step 13 gives a periodic key (D1)
                step = rng.randint(1, 25)
            ct = progressive(pt, word, step)
            params.update({"keyword": word, "step": step})
        rec.update({"params": params, "plaintext": pt, "ciphertext": ct})
        return rec

    if fam in ("D2", "D3"):
        widths = (rng.randint(*MENU["sheet_width"]), rng.randint(*MENU["sheet_width"]))
        cw = rng.randbelow(2) == 0
        stages.append(G.IrregularSheetTurns(widths, cw))
        params.update({"widths": list(widths), "clockwise": cw})

    if fam in ("D1", "D3", "D4", "O1", "O2", "O3", "N1"):
        alph = pick_alphabet(rng, words, allow_word=(fam == "D1"))
        mode = rng.choice(MODES)
        params.update({"alphabet": alph["kind"], "mode": mode})
        if alph["kind"] == "WORD":
            params["alphabet_word"] = alph["word"]
        pa = None
        if fam in ("D1", "D3"):
            word = pick_word(rng, words, *MENU["keyword_len"])
            sched = G.Periodic(word)
            params["keyword"] = word
        elif fam == "D4":
            word = pick_word(rng, words, *MENU["keyword_len"])
            turns = 1 + rng.randbelow(2)
            widths = tuple(rng.randint(*MENU["sheet_width"]) for _ in range(turns))
            cw = rng.randbelow(2) == 0
            route = turn_route(n_pt, widths, cw)
            sched = G.Routed(word, tuple(route))
            params.update({"keyword": word, "route_widths": list(widths), "route_clockwise": cw})
        elif fam in ("O1", "O2"):
            kk, ks, key_text = pool.window(rng, n_pt, "U", avoid=k)
            sched = G.Running(key_text)
            params["key_text"] = key_text
            rec["key_source"] = {"doc": pool.docs[kk][0], "start": ks}
            if fam == "O2":
                pa = "".join(rng.shuffle(list(AZ)))
                params["plain_alphabet"] = pa
        elif fam == "O3":
            L = rng.choice(MENU["o3_lags"])
            primer = phrase(rng, words, L)
            sched = G.Autokey(primer, "pt")
            params.update({"lag": L, "primer": primer})
        else:  # N1
            sched = G.Explicit(rng.letters(n_pt))
            params["pad"] = sched.letters
        if slips is not None:
            pos = next(iter(slips))
            # the key letter the schedule would use at pos (pt prefix only matters for autokey)
            st_pt = pt
            if fam == "D3":
                st_pt = stages[0].forward(pt, [])
            sk = sched.key(pos, st_pt, None)
            slips = {pos: rng.choice([c for c in AZ if c != sk])}
            params["slip"] = {"index": pos, "letter": slips[pos], "scheduled": sk}
        stages.append(tableau_stage(sched, alph, mode, slips, pa))

    if err == "omit":
        x = rng.randint(*MENU["omit_range"])
        stages.append(G.Omit(x))
        params["omit_index"] = x

    wf = G.Workflow(fam, stages)
    ct, trail = wf.encrypt(pt)
    assert wf.decrypt(ct, trail) == pt
    assert len(ct) == N, (fam, cond, len(ct))
    if err == "slip":
        # the reading of the ciphertext under the scheduled key (no slip): indistinguishable from a one-letter
        # misspelling (K1's IQLUSION), so the evaluator accepts it as well as the true plaintext (DESIGN 9.7)
        tab = stages[-1]
        tab.slips = {}
        rec["plaintext_scheduled"] = wf.decrypt(ct, trail)
        tab.slips = slips
    if err == "omit":
        rec["plaintext_full"] = pt
        params["omitted_letter"] = trail[-1]["letter"]
        pt = pt[:params["omit_index"]] + pt[params["omit_index"] + 1:]
    rec.update({"params": params, "plaintext": pt, "ciphertext": ct})
    if err == "misspell":
        rec["intended"] = intended
    return rec


# ---------------------------------------------------------------- whole build
def parse_counts(text):
    if not text:
        return dict(DEV_COUNTS)
    out = {}
    for part in text.split(","):
        f, v = part.split("=")
        f = f.strip().upper()
        if f not in FAMILIES:
            raise SystemExit(f"unknown family {f}")
        out[f] = int(v)
    return out


def build(seed, docs, counts, seed_kind, dev_name=None, menu=MENU_VERSION):
    m = MENUS[menu]
    words = keyword_list()
    pool = Pool(docs)
    fams = [f for f in FAMILIES for _ in range(counts.get(f, 0))]
    S.DRBG(seed, "order").shuffle(fams)
    width = max(4, len(str(len(fams))))
    truths, public = [], []
    for i, fam in enumerate(fams):
        cid = f"C{i + 1:0{width}d}"
        rec = build_one(S.DRBG(seed, f"challenge/{i}"), fam, pool, words, m)
        rec["id"] = cid
        truths.append(rec)
        public.append({"id": cid, "ciphertext": rec["ciphertext"], "commitment": S.commitment(seed, cid, rec)})
    manifest = pool_manifest(docs)
    head = {
        "schema": "p33-challenges-v1", "menu": menu, "seed_kind": seed_kind,
        "dev_seed_name": dev_name, "seed_commitment": S.seed_commitment(seed),
        "pool_commitment": hashlib.sha256(S.derive(seed, "salt/pool") + S.canonical(manifest)).hexdigest(),
        "pool_documents": len(docs), "counts": {f: counts.get(f, 0) for f in FAMILIES}, "n": len(public),
    }
    challenges = dict(head, challenges=public)
    truth = dict(head, schema="p33-truth-v1", pool_manifest=manifest, truths=truths)
    return challenges, truth


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dev-seed")
    g.add_argument("--seed-env")
    g.add_argument("--seed-file")
    ap.add_argument("--pool", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--counts", default="")
    ap.add_argument("--menu", default=MENU_VERSION, choices=sorted(MENUS))
    a = ap.parse_args(argv)
    sealed = a.seed_env is not None or a.seed_file is not None
    try:
        if a.seed_env:
            seed = S.seed_from_hex(os.environ.get(a.seed_env, ""))
        elif a.seed_file:
            seed = S.seed_from_hex(Path(a.seed_file).expanduser().read_text())
        else:
            if not a.dev_seed.startswith("P33_DEV_SEED_"):
                raise SystemExit("development seed names must start with P33_DEV_SEED_")
            seed = S.dev_seed(a.dev_seed)
        docs = load_pool(Path(a.pool).expanduser())
        counts = parse_counts(a.counts)
        challenges, truth = build(seed, docs, counts, "sealed" if sealed else "dev", None if sealed else a.dev_seed,
                                  a.menu)
        out = Path(a.out).expanduser()
        out.mkdir(parents=True, exist_ok=True)
        write_json(out / "challenges.json", challenges)
        if sealed:
            (out / "truth.sealed").write_bytes(S.seal(seed, S.canonical(truth)))
        else:
            write_json(out / "truth.json", truth)
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        if sealed:
            print("P33 sealed build failed (details suppressed to protect the seal)", file=sys.stderr)
            return 2
        raise e
    h = hashlib.sha256((out / "challenges.json").read_bytes()).hexdigest()
    print(f"P33 build {'sealed' if sealed else 'dev'}: {challenges['n']} challenges, menu {challenges['menu']}, "
          f"seed commitment {challenges['seed_commitment']}, challenges.json sha256 {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
