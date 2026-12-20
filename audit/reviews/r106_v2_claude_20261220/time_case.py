"""Reviewer timing probe: one production-schedule V2 case on an ARTIFICIAL S3b ciphertext (not a registered case)."""
import sys, time, json, random, re
from pathlib import Path
V2 = Path(sys.argv[1]); out = Path(sys.argv[2]); book = Path(sys.argv[3])
sys.path.insert(0, str(V2))
import protocol3 as p, search3 as s, kernel106 as k
from retention3 import CaseWriter
AZ = p.AZ
rng = random.Random(20261220)
text = re.sub(r"[^A-Z]", "", book.read_text(errors="replace").upper())
off = rng.randrange(20000, len(text) - 200); P = text[off:off+97]
L, s1, s2 = 4, 1, -1
A = list(AZ); rng.shuffle(A); B = list(AZ); rng.shuffle(B)
b = {ch: B.index(ch) for ch in AZ}; c = rng.randrange(26)
x = [A.index(ch) for ch in P]
binv = {v: kk for kk, v in b.items()}
C = []
for i in range(97):
    C.append(AZ[rng.randrange(26)] if i < L else binv[(s1*x[i] + s2*x[i-L] + c) % 26])
ct = "".join(C)
ctx = k.Context.create(ct, L, s1, s2)
model = k.load_model(V2.parent.parent / "k4kit/data/quad_log10.f32")
chk = k.make_state(ctx, "".join(A), [b[ch] for ch in AZ], c, x[:L], model)
assert "".join(AZ[int(v)] for v in chk.plaintext) == P, "artificial encryption check failed"
out.mkdir(parents=True, exist_ok=True)
row = {"id": "D999", "ciphertext": ct, "L": L, "s1": s1, "s2": s2}
ev = CaseWriter(out, row["id"], ctx)
t0, c0 = time.monotonic(), time.process_time()
eng = s.Engine(row, model, ev)
res = eng.run(); ev.finish(res); ev.close()
wall, cpu = time.monotonic() - t0, time.process_time() - c0
arms = {a: {kk: res["arms"][a][kk] for kk in ("winner_start", "agreements_to_winner", "nominated")} for a in res["arms"]}
best = {a: res["arms"][a]["best_state"]["integer_score"] for a in res["arms"]}
print(json.dumps({"wall_s": round(wall, 2), "cpu_s": round(cpu, 2), "counts": res["counts"], "rows": ev.rows,
                  "bytes": ev.worker_bytes, "writes": ev.writes, "true_score": chk.integer_score, "arm_best_scores": best, "arms": arms}, indent=1))
