"""Cross-implementation check: recount/core.py literal witness vs kernel-produced rows (artificial case only)."""
import sys, json, random, re
from pathlib import Path
V2 = Path(sys.argv[1]); out = Path(sys.argv[2]); book = Path(sys.argv[3]); model = Path(sys.argv[4])
sys.path.insert(0, str(V2 / "recount"))
import core
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
rng = random.Random(20261220)   # identical derivation to time_case.py
text = re.sub(r"[^A-Z]", "", book.read_text(errors="replace").upper())
off = rng.randrange(20000, len(text) - 200); P = text[off:off+97]
L, s1, s2 = 4, 1, -1
A = list(AZ); rng.shuffle(A); B = list(AZ); rng.shuffle(B)
b = {ch: B.index(ch) for ch in AZ}; c = rng.randrange(26)
x = [A.index(ch) for ch in P]; binv = {v: k for k, v in b.items()}
ct = "".join(AZ[rng.randrange(26)] if i < L else binv[(s1*x[i] + s2*x[i-L] + c) % 26] for i in range(97))
challenge = {"id": "D999", "ciphertext": ct, "L": L, "s1": s1, "s2": s2}
table = core.load_scores(model.read_bytes())
# truth itself through the recount's literal encrypt (independent of the kernel)
primer = [(b[ct[i]] - s1*x[i]) % 26 for i in range(L)]
assert core.encrypt(P, "".join(A), "".join(B), L, s1, s2, c, primer) == ct
n = bad = 0
for name in ("INITIAL_STATES.jsonl", "GLOBAL_IMPROVEMENTS.jsonl", "PRIMARY_STAGES.jsonl", "FINAL_STATES.jsonl"):
    for line in (out / name).read_text().splitlines():
        row = json.loads(line); n += 1
        try:
            core.witness(row, challenge, table)
        except Exception as e:
            bad += 1
            if bad <= 3: print("FAIL", name, row["state_id"], type(e).__name__, e)
blocks = [json.loads(l) for l in (out / "OUTER_BLOCKS.jsonl").read_text().splitlines()]
saved = {}
for name in ("INITIAL_STATES.jsonl", "GLOBAL_IMPROVEMENTS.jsonl", "PRIMARY_STAGES.jsonl", "FINAL_STATES.jsonl"):
    for line in (out / name).read_text().splitlines():
        r = json.loads(line); saved[r["state_id"]] = r
imm_bad = 0
for blk in blocks:   # literal immediate-B reconstruction from the recorded pre-current state
    pre = saved[blk["pre_current"]["state_id"]]
    got = core.immediate_b_state(pre, blk["swap"]["u"], blk["swap"]["v"], challenge, table)
    rec = saved[blk["immediate"]["state_id"]]
    if any(got[f] != rec[f] for f in ("A", "B", "b", "c", "starts", "primer", "ranks", "plaintext", "integer_score")):
        imm_bad += 1
print(json.dumps({"rows_checked": n, "witness_failures": bad, "outer_blocks": len(blocks), "immediate_B_mismatches": imm_bad,
                  "truth_score_recount": core.score(P, table)}))
