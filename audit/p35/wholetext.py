#!/usr/bin/env python3
"""P35 whole-text rule W (draft): every lag-block of a 97-letter decode must read as English under R59's pinned
order-6 letter model. Standard library + numpy; imports only lm33's model reader. Reads no K4 data.

Blocks: positions [kL, (k+1)L) for the decode's lag L. A final block shorter than MIN_BLOCK letters is merged into
the block before it. Each position is scored in context (log10 P(x_i | up to 5 previous letters)); a block's score is
its mean. W passes when the lowest block score >= T_BLOCK and the whole-text mean >= T_TEXT.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "p33" / "solver"))
import lm33 as L  # noqa: E402

MIN_BLOCK = 12


def per_position(lm, text):
    x = L.to_int(text)
    out = np.empty(len(x))
    for i in range(len(x)):
        k = min(i, lm.K - 1)
        idx = 0
        for j in range(i - k, i + 1):
            idx = idx * 26 + int(x[j])
        out[i] = lm.T[k + 1][idx]
    return out


def blocks(n, lag):
    b = [(s, min(s + lag, n)) for s in range(0, n, lag)]
    if len(b) > 1 and b[-1][1] - b[-1][0] < MIN_BLOCK:
        b[-2:] = [(b[-2][0], b[-1][1])]
    return b


def block_scores(lm, text, lag):
    lp = per_position(lm, text)
    return [float(lp[s:e].mean()) for s, e in blocks(len(text), lag)], float(lp.mean())


def verdict(lm, text, lag, t_block, t_text):
    bs, whole = block_scores(lm, text, lag)
    return {"lag": lag, "blocks": [round(v, 4) for v in bs], "min_block": round(min(bs), 4), "whole": round(whole, 4),
            "pass": bool(min(bs) >= t_block and whole >= t_text)}
