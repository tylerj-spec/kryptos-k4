"""Analytic bound for a feedback-only O3 lag statistic (synthetic; no K4). English unigrams from the three R124 books."""
import sys, math, collections
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KA = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
txt = "".join(open(p, encoding="utf-8", errors="ignore").read().upper() for p in sys.argv[1:])
cnt = collections.Counter(c for c in txt if c in AZ); tot = sum(cnt.values())
f = {c: cnt[c] / tot for c in AZ}
for name, A in (("AZ", AZ), ("KA", KA)):
    q = [0.0] * 26
    for x in AZ:
        for y in AZ:
            q[(A.index(x) - A.index(y)) % 26] += f[x] * f[y]
    kl = sum(v * math.log(v * 26) for v in q if v > 0)
    p0 = q[0]
    print(f"{name}: P(D=0) {p0:.4f} vs 1/26 {1/26:.4f}; KL(Q||U) {kl:.4f} nats per pair")
    for L in (5, 12, 24, 28, 33, 40):
        m = 97 - 2 * L
        print(f"   lag {L}: feedback pairs {m}, expected LLR {m * kl:.2f} nats (all-pairs dilution: {97 - L} pairs)")
