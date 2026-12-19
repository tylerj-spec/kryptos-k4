#!/usr/bin/env python3
"""P35 checks on development data only (no K4 input).
1. evaluate35.forward_o3 reproduces every rehearsal-1 O3 ciphertext from its revealed truth (conditions whose
   plaintext is exactly what was encrypted: plain, masked, misspell).
2. It reproduces the ciphertext from every confident O3 answer in rehearsal-1 and P38-dev that the reveal scored as a
   valid witness, and rejects a one-letter change.
3. make_inputs35 refuses a wrong hash and builds 1 + 200 distinct letter-preserving inputs from a dummy text.
4. wholetext.blocks merges a short final block.
   python3 -I audit/p35/claude_review_20261219/test_p35.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit" / "p33"))
sys.path.insert(0, str(ROOT / "audit" / "p33" / "solver"))
import evaluate35 as E  # noqa: E402
import make_inputs35 as M  # noqa: E402
import sealing as S  # noqa: E402
import wholetext as W  # noqa: E402


def test_truths():
    r = ROOT / "audit/p33/acceptance/rehearsal-1"
    seed = S.seed_from_hex((r / "SEED_REVEAL.txt").read_text())
    tr = json.loads(S.unseal(seed, (r / "truth.sealed").read_bytes()))["truths"]
    n = 0
    for t in tr:
        if t["family"] != "O3" or t["condition"] in ("error:omit", "error:slip"):
            continue
        p = t["params"]
        assert E.forward_o3(t["plaintext"], p["alphabet"], p["mode"], p["lag"], p["primer"]) == t["ciphertext"], t["id"]
        n += 1
    assert n >= 30, n
    return n


def test_answers():
    n = 0
    for d in ("audit/p33/acceptance/rehearsal-1", "audit/p38/dev"):
        ct = {x["id"]: x["ciphertext"] for x in json.loads((ROOT / d / "challenges.json").read_text())["challenges"]}
        for a in json.loads((ROOT / d / "answers.json").read_text())["answers"]:
            if a.get("family") != "O3":
                continue
            cl = a["claim"]
            assert E.forward_o3(a["plaintext"], cl["alphabet"], cl["mode"], cl["lag"], cl["primer"]) == ct[a["id"]]
            bad = ("B" if a["plaintext"][50] == "A" else "A")
            p2 = a["plaintext"][:50] + bad + a["plaintext"][51:]
            assert E.forward_o3(p2, cl["alphabet"], cl["mode"], cl["lag"], cl["primer"]) != ct[a["id"]]
            n += 1
    assert n >= 30, n
    return n


def test_inputs():
    dummy = "THISISONLYADUMMYCIPHERTEXTFORTESTINGTHEBUILDERANDNOTKFOURATALLXXQZJVWKBMPGYFHLDCRNESAOUTIQZEXAMPLE"[:97]
    assert len(dummy) == 97
    try:
        M.build(dummy)
        raise AssertionError("wrong hash accepted")
    except SystemExit:
        pass
    import hashlib
    doc = M.build(dummy, expected=hashlib.sha256(dummy.encode()).hexdigest())
    ch = doc["challenges"]
    assert len(ch) == 201 and len({x["ciphertext"] for x in ch}) == 201 and ch[0]["id"] == "K4"
    assert all(Counter(x["ciphertext"]) == Counter(dummy) for x in ch)
    doc2 = M.build(dummy, expected=hashlib.sha256(dummy.encode()).hexdigest())
    assert doc2 == doc
    return len(ch)


def test_blocks():
    assert W.blocks(97, 24) == [(0, 24), (24, 48), (48, 72), (72, 97)]
    assert W.blocks(97, 33) == [(0, 33), (33, 66), (66, 97)]
    assert W.blocks(97, 30) == [(0, 30), (30, 60), (60, 97)]
    return 3


if __name__ == "__main__":
    print("truths", test_truths(), "answers", test_answers(), "inputs", test_inputs(), "blocks", test_blocks(), "OK")
