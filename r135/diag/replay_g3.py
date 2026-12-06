#!/usr/bin/env python3
"""R135 post-gate diagnostic (synthetic only; reads no K4 file and no published letter). The gate's G3 PA EXACT plant
reported one other DROP hit in its full-corpus scan. This script regenerates that plant by replaying the gate's random
stream (seed 1350901: G1's draws, G2's 300 plants, then G3's first plant), checks that it matches the frozen gate
record, rescans the full corpus in mode PA with the kernel, and describes every hit other than the planted setting.
Descriptive; changes no verdict. Usage:
  python3 -I r135/diag/replay_g3.py --raw132 DIR --raw134 DIR --work DIR > r135/diag/REPLAY_G3.txt"""
import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "r135"))
import corpus135 as C  # noqa: E402
import gate135 as G  # noqa: E402
import scan135 as K  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw132", type=Path, required=True)
    ap.add_argument("--raw134", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    a = ap.parse_args()
    a.work.mkdir(parents=True, exist_ok=True)
    docs = C.load(a.raw132, a.raw134)
    corpus = a.work / "corpus135_diag.bin"
    C.write_bin([t for _, t in docs], corpus)
    cum, c = [], 0
    for _, t in docs:
        c += len(t)
        cum.append(c)
    rng = random.Random(G.SEED)
    for _mode in ("PA", "CA"):                       # G1's draws, in the gate's order
        for _a in G.ALPHABETS:
            for _op in ("VIG", "VARB", "BEAU"):
                for _num in ("AZ", "KRY"):
                    for _ in range(2):
                        G.rand_text(rng, G.N)
                        G.rand_alphabet(rng)
                        G.rand_text(rng, G.N)
    sched = [("PA", "EXACT")] * 100 + [("CA", "EXACT")] * 100 + [("PA", "DROP")] * 50 + [("CA", "DROP")] * 50
    for n, (mode, kind) in enumerate(sched):         # G2's plants
        G.make_plant(rng, docs, cum, mode, kind, n)
    p = G.make_plant(rng, docs, cum, "PA", "EXACT", 0)  # G3's first plant
    rec = json.loads((ROOT / "r135/holdout/GATE.json").read_text())["G3_end_to_end"]["plants"][0]
    keys = ("mode", "kind", "doc_id", "dir", "offset", "num", "alphabet", "op")
    same = all(p[k] == rec[k] for k in keys)
    print("replayed plant matches the frozen G3 record:", same, {k: p[k] for k in keys})
    if not same:
        raise SystemExit("replay does not match the gate record")
    binary, _ = K.build(a.work)
    r = K.scan(binary, "PA", p["ct"], p["want"], corpus)
    print("planted setting:", p["expected"])
    labels = [ch for ch in p["want"] if ch != "?"]
    print("letter groups among the plant's 24 checked plaintext letters:", len(set(labels)),
          "(K4's published letters form 13)")
    others = [h for h in r["hits"] if h != p["expected"]]
    print("other hits:", len(others))
    for h in others:
        kind, d, direction, num, alph, op, off = h[:7]
        d, off = int(d), int(off)
        print("  hit:", h)
        print("    document:", docs[d][0], "| same document as the plant:", d == p["doc"],
              "| offset difference:", off - p["offset"] if d == p["doc"] else None)
        print("    differs from the plant in:",
              [n for n, x, y in (("direction", direction, p["dir"]), ("numbering", num, p["num"]),
                                 ("alphabet", alph, p["alphabet"]), ("operation class", op, p["expected"][5]))
               if x != y])


if __name__ == "__main__":
    main()
