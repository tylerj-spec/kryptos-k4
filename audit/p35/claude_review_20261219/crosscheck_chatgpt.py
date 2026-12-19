#!/usr/bin/env python3
"""Claude's independent checks of ChatGPT's P35 draft implementation (development data only; no K4 input).

  python3 -I audit/p35/claude_review_20261219/crosscheck_chatgpt.py LM6.bin OUT.json

1. Cipher: p35_reference.forward_witness / o3_decrypt against Claude's separately written forward_o3
   (evaluate35.py) on every saved O3 candidate in P33 dev sets 3-4, the shuffled-English nulls, rehearsal-1,
   P38-dev, x2 and the two dress-rehearsal runs; against the actual ciphertext where it is committed; and a
   round trip over all 60 O3 settings on random text.
2. Classifier: p35_reference.classifier_reference against the frozen classify33.answer_one on every saved feature
   row (both read the frozen CAL.json).
3. LM6 recount (ChatGPT's adoption checklist item 2): an order-6 reader written here, not lm33, recomputes each
   saved O3 lm6 = (score(plaintext) + score(primer)) / (97 + lag). Comparison rule, fixed before running:
   |recomputed - saved| <= 1e-9 for every candidate. RESULT: that rule FAILED (574/582 over, max 1.6e-7), because
   the frozen lm33.score adds positions 6..n in one float32 numpy sum. Amendment, after that result: a second
   recount that emulates that float32 sum must equal the saved value bit for bit (it does, 582/582). The float64
   recount is kept and reported unchanged.
"""
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit/p35/draft_implementation"))
sys.path.insert(0, str(ROOT / "audit/p33/solver"))
import evaluate35 as MINE  # noqa: E402
import p35_reference as REF  # noqa: E402
import classify33 as FROZEN  # noqa: E402

TOL = 1e-9
FEATURE_FILES = ["audit/p33/pilot/dev3/features.jsonl", "audit/p33/pilot/dev4/features.jsonl",
                 "audit/p33/pilot/shuffled_features.jsonl",
                 "audit/p35/claude_review_20261219/dress/pos/features.jsonl",
                 "audit/p35/claude_review_20261219/dress/neg/features.jsonl"]
ANSWER_DIRS = ["audit/p33/acceptance/rehearsal-1", "audit/p38/dev", "audit/p38/external/x2", "audit/p33/acceptance/a1"]


class Order6:
    """Separate reader for r59/blind/lm_build.cpp output: b'R59LM', order byte, 2 pad bytes, then float32 tables
    log10 P(x_i | previous k-1 letters) for k = 1..K, each 26^k long, row-major over the context letters."""

    def __init__(self, path):
        head = Path(path).open("rb").read(8)
        assert head[:5] == b"R59LM", "not an R59 model"
        self.K = head[5]
        data = np.memmap(path, dtype="<f4", mode="r", offset=8)
        self.tables, off = [], 0
        for k in range(1, self.K + 1):
            self.tables.append(data[off:off + 26 ** k])
            off += 26 ** k
        assert off == data.size, "model size mismatch"

    def total32(self, text):
        """Emulates frozen lm33.score: float64 accumulation for the first K-1 positions, then ONE float32 numpy sum
        over the full-order positions, added in float64."""
        x = [ord(c) - 65 for c in text]
        z = np.zeros(1)
        for i in range(min(self.K - 1, len(x))):
            idx = 0
            for j in range(i + 1):
                idx = idx * 26 + x[j]
            z = z + self.tables[i][idx]
        if len(x) >= self.K:
            idx = np.array([[sum(x[i + k] * 26 ** (self.K - 1 - k) for k in range(self.K))
                             for i in range(len(x) - self.K + 1)]])
            z = z + self.tables[self.K - 1][idx].sum(-1)
        return z

    def total(self, text):
        x = [ord(c) - 65 for c in text]
        s = 0.0
        for i in range(len(x)):
            k = min(i, self.K - 1)
            idx = 0
            for j in range(i - k, i + 1):
                idx = idx * 26 + x[j]
            s += float(self.tables[k][idx])
        return s


def rows():
    for f in FEATURE_FILES:
        p = ROOT / f
        if p.exists():
            for line in p.read_text().splitlines():
                if line.strip():
                    yield f, json.loads(line)


def main():
    lm, out = Order6(sys.argv[1]), Path(sys.argv[2])
    res = {"cipher": {"checked": 0, "disagree": [], "vs_ciphertext": 0, "ct_mismatch": []},
           "roundtrip": 0, "classifier": {"checked": 0, "disagree": []},
           "lm6": {"checked": 0, "max_abs_diff": 0.0, "over_tol": []},
           "lm6_float32_emulation": {"checked": 0, "bit_exact": 0, "mismatch": []}}
    cal = json.loads((ROOT / "audit/p33/solver/CAL.json").read_text())
    # 1 + 3: every saved O3 candidate in feature files
    for f, r in rows():
        c = r["cands"].get("O3")
        if c:
            cl = c["claim"]
            ref, _ = REF.forward_witness(c)
            mine = MINE.forward_o3(c["plaintext"], cl["alphabet"], cl["mode"], cl["lag"], cl["primer"])
            res["cipher"]["checked"] += 1
            if ref != mine or REF.o3_decrypt(ref, cl) != c["plaintext"]:
                res["cipher"]["disagree"].append([f, r["id"]])
            z = (lm.total(c["plaintext"]) + lm.total(cl["primer"])) / (len(c["plaintext"]) + cl["lag"])
            d = abs(z - c["lm6"])
            res["lm6"]["checked"] += 1
            res["lm6"]["max_abs_diff"] = max(res["lm6"]["max_abs_diff"], d)
            if d > TOL:
                res["lm6"]["over_tol"].append([f, r["id"], z, c["lm6"]])
            z32 = float(((lm.total32(c["plaintext"]) + lm.total32(cl["primer"])) / (len(c["plaintext"]) + cl["lag"]))[0])
            res["lm6_float32_emulation"]["checked"] += 1
            if z32 == c["lm6"]:
                res["lm6_float32_emulation"]["bit_exact"] += 1
            else:
                res["lm6_float32_emulation"]["mismatch"].append([f, r["id"], z32, c["lm6"]])
        # 2: classifier reference against the frozen classifier
        if set(r["cands"]) == REF.FEATURE_NAMES:
            a, b = REF.classifier_reference(r, cal), FROZEN.answer_one(r, cal)
            res["classifier"]["checked"] += 1
            if a != b:
                res["classifier"]["disagree"].append([f, r["id"]])
    # 1: confident O3 answers against their committed ciphertexts
    for d in ANSWER_DIRS:
        ch = ROOT / d / "challenges.json"
        if not ch.exists():
            continue
        ct = {x["id"]: x["ciphertext"] for x in json.loads(ch.read_text())["challenges"]}
        for a in json.loads((ROOT / d / "answers.json").read_text())["answers"]:
            if a.get("family") == "O3":
                cl = a["claim"]
                ref, _ = REF.forward_witness({"family": "O3", "plaintext": a["plaintext"], "claim": cl})
                mine = MINE.forward_o3(a["plaintext"], cl["alphabet"], cl["mode"], cl["lag"], cl["primer"])
                res["cipher"]["vs_ciphertext"] += 1
                if not (ref == mine == ct[a["id"]]):
                    res["cipher"]["ct_mismatch"].append([d, a["id"]])
    # 1: round trip over all 60 settings on random text
    rng = random.Random(20261219)
    for alpha in ("AZ", "KA"):
        for mode in ("VIG", "VARB", "BEAU"):
            for lag in range(24, 34):
                p = "".join(rng.choice(REF.AZ) for _ in range(97))
                k = "".join(rng.choice(REF.AZ) for _ in range(lag))
                cl = {"family": "O3", "alphabet": alpha, "mode": mode, "lag": lag, "primer": k}
                ct, _ = REF.forward_witness({"family": "O3", "plaintext": p, "claim": cl})
                assert ct == MINE.forward_o3(p, alpha, mode, lag, k) and REF.o3_decrypt(ct, cl) == p
                res["roundtrip"] += 1
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: (v if not isinstance(v, dict) else {kk: (len(vv) if isinstance(vv, list) else vv)
                                                              for kk, vv in v.items()}) for k, v in res.items()}))


if __name__ == "__main__":
    main()
