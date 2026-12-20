#!/usr/bin/env python3
"""G3a quick early reject for produced K4 plaintexts (Tyler McGovern's rule, 20 Dec 2026).

Run ONLY on candidates that are already frozen and pushed (G3). The check never feeds candidate generation, scoring,
selection or reruns. That is why this file's name keeps it out of every blind solver allowlist.

Each frozen 97-letter plaintext is compared with the 24 published K4 letters at their 0-based positions. The letters
come from the canonical reference `r42/sealed/reveal.py` `CLUES`, which is parsed as a literal, never imported, and
pinned by SHA-256. F3 showed it equals the strictblind and r53 sources.

Verdicts:
  PROCEED_24_OF_24  all 24 letters in place. Continue to the registered readers, forward re-encryption and independent
                    re-derivation. This is necessary but never sufficient (R53 rules 4 and 6).
  REJECT_D3_FLAG    20-23 of 24. Rejected as a claim; Tyler is told under D-3.
  REJECT            fewer than 20. Rejected at once; no reader or other evaluation is spent on it.

Usage:
  crib_gate.py --candidates FILE.jsonl [--family O3] --report OUT.json
      Each line is {"id": ..., "plaintext": ...}, or a P35/P33 features row {"id": ..., "cands": {FAMILY: {"plaintext"}}}.
  crib_gate.py --text 97LETTERS
      Checks one string and prints its row.
"""
import argparse
import ast
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = "r42/sealed/reveal.py"
REFERENCE_SHA256 = "40668b05508a6311db6f170bb000dd14cf790fc4942a7c982fac3308a2181d1a"
SYMBOL, INDEX_BASE, LENGTH = "CLUES", 0, 97
RULE_ID = "k4-crib-gate-g3a-v1-20261220"
AZ = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")


def published_positions(root=ROOT):
    raw = (root / REFERENCE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != REFERENCE_SHA256:
        raise ValueError("canonical reference changed: " + REFERENCE)
    values = [ast.literal_eval(node.value) for node in ast.parse(raw.decode("utf-8")).body
              if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == SYMBOL for t in node.targets)]
    if len(values) != 1 or not isinstance(values[0], dict):
        raise ValueError("canonical CLUES literal missing or ambiguous")
    positions = {}
    for start, letters in values[0].items():
        if type(start) is not int or not isinstance(letters, str) or not letters or not set(letters) <= AZ:
            raise ValueError("invalid canonical entry")
        for offset, ch in enumerate(letters):
            at = start - INDEX_BASE + offset
            if not 0 <= at < LENGTH or at in positions:
                raise ValueError("canonical position out of range or overlapping")
            positions[at] = ch
    if len(positions) != 24:
        raise ValueError("exactly 24 published positions required")
    return positions


def check(plaintext, positions):
    text = plaintext.strip().upper()
    if len(text) != LENGTH or not set(text) <= AZ:
        return {"matches": None, "mismatched_positions": None, "verdict": "INVALID_CANDIDATE",
                "reason": "not a 97-letter A-Z plaintext"}
    missed = sorted(at for at, ch in positions.items() if text[at] != ch)
    matches = len(positions) - len(missed)
    verdict = "PROCEED_24_OF_24" if matches == 24 else "REJECT_D3_FLAG" if matches >= 20 else "REJECT"
    return {"matches": matches, "mismatched_positions": missed, "verdict": verdict}


def candidates(raw, family):
    for number, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        cid = row.get("id")
        text = row.get("plaintext") if family is None else (row.get("cands", {}).get(family) or {}).get("plaintext")
        if not isinstance(cid, str) or not isinstance(text, str):
            raise ValueError("line %d lacks an id or a plaintext%s" % (number, "" if family is None else " for " + family))
        yield cid, text


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--candidates")
    group.add_argument("--text")
    ap.add_argument("--family")
    ap.add_argument("--report")
    a = ap.parse_args(argv)
    positions = published_positions()
    if a.text is not None:
        print(json.dumps(check(a.text, positions), sort_keys=True))
        return 0
    if not a.report:
        ap.error("--report is required with --candidates")
    raw = Path(a.candidates).read_bytes()
    rows = {}
    for cid, text in candidates(raw.decode("utf-8"), a.family):
        if cid in rows:
            raise ValueError("duplicate candidate id " + cid)
        rows[cid] = check(text, positions)
    counts = {}
    for row in rows.values():
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    report = {"schema": "k4-crib-gate-v1", "rule_id": RULE_ID, "runs_after": "frozen and pushed outputs only (G3/G3a)",
              "reference": {"path": REFERENCE, "sha256": REFERENCE_SHA256, "symbol": SYMBOL, "index_base": INDEX_BASE},
              "input": {"path": a.candidates, "sha256": hashlib.sha256(raw).hexdigest(), "family": a.family},
              "rows": rows, "counts": counts, "max_matches": max((r["matches"] or 0 for r in rows.values()), default=0),
              "any_proceed": counts.get("PROCEED_24_OF_24", 0) > 0}
    with open(a.report, "x") as f:
        f.write(json.dumps(report, sort_keys=True, indent=1) + "\n")
    print(json.dumps({"counts": counts, "max_matches": report["max_matches"], "any_proceed": report["any_proceed"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
