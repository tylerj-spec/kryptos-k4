"""Oracle power of the feedback-only LLR statistic (true lag, mode, alphabet given). Synthetic; no K4.
Usage: python3 -I oracle_power.py POOL_DIR OUT.json"""
import sys, json, math, collections
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "audit/p33"))
import builder as B, grammar as G, sealing as S
AZ, KA = G.AZ, G.keyed_alphabet("KRYPTOS")
docs = B.load_pool(Path(sys.argv[1])); pool = B.Pool(docs); words = B.keyword_list()
txt = "".join(d[1].upper() for d in docs)
cnt = collections.Counter(c for c in txt if c in AZ); tot = sum(cnt.values()); f = {c: cnt[c] / tot for c in AZ}
def qtab(A):
    q = [0.0] * 26
    for x in AZ:
        for y in AZ:
            q[(A.index(x) - A.index(y)) % 26] += f[x] * f[y]
    return [math.log(v * 26) for v in q]
LQ = {"AZ": qtab(AZ), "KA": qtab(KA)}
def stat(ct, L, mode, a):
    A = AZ if a == "AZ" else KA; lq = LQ[a]; s = 0.0
    for i in range(L, len(ct) - L):
        x, y = A.index(ct[i + L]), A.index(ct[i])
        d = (x - y) % 26 if mode == "VIG" else (x + y) % 26
        s += lq[d]
    return s
rng = S.DRBG(S.dev_seed("P34A2_ORACLE"), "x")
res = {}
for L in (24, 28, 33):
    pos, neg = [], []
    for r in range(300):
        _, _, pt = pool.window(rng, 97)
        a = rng.choice(("AZ", "KA")); mode = rng.choice(("VIG", "VARB", "BEAU")); A = AZ if a == "AZ" else KA
        ct, _ = G.Workflow("o3", [G.Tableau(G.Autokey(B.phrase(rng, words, L), "pt"), A, A, A, mode)]).encrypt(pt)
        pos.append(stat(ct, L, mode, a))
        neg.append(stat(rng.letters(97), L, mode, a))
    thr = sorted(neg)[int(0.95 * len(neg))]
    res[L] = {"detect_at_null95": sum(p > thr for p in pos) / len(pos), "median_llr_o3": sorted(pos)[150],
              "median_llr_null": sorted(neg)[150]}
    print(L, res[L])
Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n")
