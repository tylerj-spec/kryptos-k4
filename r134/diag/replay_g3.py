"""R134 note (RESULT.md, Notes). Diagnostic only (synthetic gate plants, no K4): replay R134's gate RNG to G3 and locate the
extra run hits of the two G3 plants with many of them. Reads no K4 file.
Usage: python3 -I r134/diag/replay_g3.py RAW_DIR > r134/diag/REPLAY_G3.txt"""
import random, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "r134"))
import numpy as np
import gate134 as G
docs = G.C.documents(sys.argv[1])
cum = np.cumsum([len(t) for _, t in docs])
rng = random.Random(G.SEED)
G.g1_conventions(rng)
n = 0
for kind in ("EXACT", "DROP", "SHIFT"):
    for _ in range(100):
        G.make_plant(rng, docs, cum, kind, n); n += 1
cp = G.P.Corpus(docs)
for i, kind in enumerate(("EXACT", "EXACT", "DROP", "DROP", "SHIFT", "SHIFT")):
    pl = G.make_plant(rng, docs, cum, kind, n); n += 1
    if i not in (1, 5):
        continue
    r = G.P.scan(cp, pl["ct"], pl["crib"])
    ok, ew, er = G.found(r, pl)
    print("plant", i, kind, pl["doc"], pl["dir"], pl["conv"], "offset", pl["offset"], "found", ok, "extra runs", er)
    c = collections.Counter((h["doc"], h["dir"], h["run"], h["count"], tuple(h["conventions"]) == (pl["conv"],) or pl["conv"] in h["conventions"]) for h in r["run_hits"])
    for k, v in c.most_common(12):
        print("   ", v, k)
