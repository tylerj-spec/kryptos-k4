#!/usr/bin/env python3
"""P35 whole-text block diagnostic W (Claude amendment A1; disposition F1). Standard library only.

DIAGNOSTIC ONLY. It never selects, re-ranks, repairs or replaces a primary, never enters a reader packet and never
decides an outcome. It reports, for each input's saved O3 primary, how English-like each lag-block reads under R59's
pinned order-6 letter model, so a reader PASS that the numbers contradict can be shown to Tyler.

Rule (calibrated before any target contact on development data only; audit/p35/claude_review_20261219/CALIBRATION.md):
cut the 97 plaintext letters at multiples of the primary's lag; a final block shorter than 12 letters joins the block
before it; score each letter in context as log10 P(x_i | up to 5 previous letters); a block's score is its mean.
W passes when the lowest block score is >= T_BLOCK = -1.10.

  python3 -I w_diagnostic.py --features FEATURES.jsonl --model LM6.bin --report OUT.json --expected-count 201
"""
import argparse
import hashlib
import json
import mmap
import struct
import sys
from pathlib import Path

RULE_ID = "p35-w-block-diagnostic-v1-20261219"
T_BLOCK = -1.10
MIN_BLOCK = 12
MODEL_SHA = "b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a"
MODEL_SIZE = 1285089632
ORDER = 6


class Model:
    def __init__(self, path):
        with open(path, "rb") as f:
            self.mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        if self.mm[:5] != b"R59LM" or self.mm[5] != ORDER or len(self.mm) != MODEL_SIZE:
            raise ValueError("not the pinned order-6 R59 model")
        self.offsets, off = [], 8
        for k in range(1, ORDER + 1):
            self.offsets.append(off)
            off += 4 * 26 ** k
        if off != MODEL_SIZE:
            raise ValueError("model size mismatch")

    def lp(self, x, i):
        k = min(i, ORDER - 1)
        idx = 0
        for j in range(i - k, i + 1):
            idx = idx * 26 + x[j]
        return struct.unpack_from("<f", self.mm, self.offsets[k] + 4 * idx)[0]


def blocks(n, lag):
    b = [(s, min(s + lag, n)) for s in range(0, n, lag)]
    if len(b) > 1 and b[-1][1] - b[-1][0] < MIN_BLOCK:
        b[-2:] = [(b[-2][0], b[-1][1])]
    return b


def score(model, text, lag):
    if len(text) != 97 or not text.isascii() or not text.isalpha() or not text.isupper():
        raise ValueError("primary must be 97 letters A-Z")
    if type(lag) is not int or not 24 <= lag <= 33:
        raise ValueError("lag outside the frozen O3 scope")
    x = [ord(c) - 65 for c in text]
    lp = [model.lp(x, i) for i in range(97)]
    bs = [sum(lp[s:e]) / (e - s) for s, e in blocks(97, lag)]
    return {"lag": lag, "blocks": bs, "min_block": min(bs), "whole": sum(lp) / 97, "pass": min(bs) >= T_BLOCK}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for name in ("--features", "--model", "--report"):
        ap.add_argument(name, required=True)
    ap.add_argument("--expected-count", type=int, required=True)
    a = ap.parse_args()
    report = {"schema": "p35-w-diagnostic-v1", "rule_id": RULE_ID, "status": "FAIL", "t_block": T_BLOCK,
              "min_block_letters": MIN_BLOCK, "diagnostic_only": True, "rows": {}, "errors": []}
    try:
        raw = Path(a.features).read_bytes()
        report["input"] = {"sha256": hashlib.sha256(raw).hexdigest()}
        if sha256(a.model) != MODEL_SHA:
            raise ValueError("model digest differs from the pinned R59 model")
        model = Model(a.model)
        for line in raw.splitlines():
            if line.strip():
                row = json.loads(line)
                cid, cand = row["id"], row["cands"]["O3"]
                if cid in report["rows"]:
                    raise ValueError("duplicate id " + cid)
                report["rows"][cid] = score(model, cand["plaintext"], cand["claim"]["lag"])
        if len(report["rows"]) != a.expected_count:
            raise ValueError("expected %d rows, found %d" % (a.expected_count, len(report["rows"])))
        report["status"] = "PASS"
        report["counts"] = {"rows": len(report["rows"]), "w_pass": sum(r["pass"] for r in report["rows"].values())}
    except Exception as exc:  # recorded, never hidden
        report["errors"].append(type(exc).__name__ + ": " + str(exc))
    with open(a.report, "x") as f:
        f.write(json.dumps(report, sort_keys=True, indent=1) + "\n")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
