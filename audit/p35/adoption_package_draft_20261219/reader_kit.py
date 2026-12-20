#!/usr/bin/env python3
"""P35 reader kit (Claude, 19 Dec 2026): turn a frozen reader packet into the text Tyler pastes into a fresh,
tool-less reader chat, and turn each reader's plain-text reply into the exact review records postfreeze.py checks.

Readers never see scores, keys, lags (phase 1), custody, the ciphertext or the published letters. The kit adds only a
fixed answer format; the packet's own instructions are reproduced verbatim and bound by hash.

  reader_kit.py prompt  PACKET.json OUT.txt
  reader_kit.py collect PACKET.json REPLY.txt ROSTER.json READER_ID OUT.json      (one reader's records)
  reader_kit.py merge   PACKET.json PACKET_REF.json ROSTER.json OUT.json A.json B.json [WHOLE_REF.json]
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "adoption_20261219"))
import postfreeze as F  # noqa: E402

P = F.P
FORMAT_WHOLE = (
    "ANSWER FORMAT. Reply with exactly one line per string, in ID order, nothing else:\n"
    "ID | VERDICT | REASON | READING | UNEXPLAINED | RECOGNIZED\n"
    "VERDICT is PASS, FAIL or NOT_ESTABLISHED. REASON is one short sentence (list any respelled words here). "
    "READING is your segmentation using exactly the given letters in order (spaces, punctuation and case only), or - "
    "if you have none. UNEXPLAINED lists unexplained 0-based positions as ranges like 0-96 or 3-7,40-45, or - for none "
    "(a PASS must be -). RECOGNIZED is YES if you recognise the text as a known source, otherwise NO.")
FORMAT_BLOCKS = (
    "ANSWER FORMAT. Reply with exactly one line per string, in ID order, nothing else:\n"
    "ID | VERDICT | REASON | COUNTS | RECOGNIZED\n"
    "Keep your earlier reading unchanged. COUNTS gives the number of unexplained characters in each listed block, "
    "comma-separated in block order (a PASS must be all zeros). RECOGNIZED is YES or NO.")


def prompt(packet):
    lines = [packet["instructions"], "", FORMAT_WHOLE if packet["phase"] == "WHOLE_TEXT" else FORMAT_BLOCKS, ""]
    for rec in packet["records"]:
        if packet["phase"] == "WHOLE_TEXT":
            lines.append(f"{rec['id']} {rec['plaintext']}")
        else:
            blocks = " / ".join(f"[{b['start']}-{b['end'] - 1}] {b['text']}" for b in rec["blocks"])
            lines.append(f"{rec['id']} {blocks}")
    return "\n".join(lines) + "\n"


def ranges(text):
    if text.strip() in ("-", ""):
        return []
    out = set()
    for part in text.split(","):
        a, _, b = part.strip().partition("-")
        lo, hi = int(a), int(b or a)
        if not 0 <= lo <= hi < 97:
            raise ValueError("position range out of bounds: " + part)
        out.update(range(lo, hi + 1))
    return sorted(out)


def collect(packet, reply, roster, reader_id):
    person = next(r for r in roster["reviewers"] if r["reader_id"] == reader_id)
    exposure = ("Disclosed in the reader access receipt: model training includes public Kryptos material; "
                "no project history, tools, repository, target or custody access.")
    wanted = [r["id"] for r in packet["records"]]
    rows = {}
    for line in reply.splitlines():
        # Tolerate a reply copied as a Markdown table ("| X000 | ... |") or inside a code fence.
        line = line.strip().strip("`").strip()
        if line.startswith("|") and line.endswith("|") and len(line) > 1:
            line = line[1:-1]
        if not re.match(r"^\s*X\d{3}\s*\|", line):
            continue
        parts = [p.strip() for p in line.split("|")]
        cid = parts[0]
        if cid in rows:
            raise ValueError("duplicate reply line for " + cid)
        verdict = parts[1].upper()
        if verdict not in ("PASS", "FAIL", "NOT_ESTABLISHED"):
            raise ValueError(f"{cid}: bad verdict {parts[1]!r}")
        review = {"reader_id": reader_id, "identity": person["identity"], "verdict": verdict,
                  "reason": parts[2] or "(no reason given)", "prior_exposure": exposure, "access_breach": False}
        if packet["phase"] == "WHOLE_TEXT":
            review.update(segmentation=None if parts[3] in ("-", "") else parts[3],
                          unexplained_positions=ranges(parts[4]), target_recognized=parts[5].upper().startswith("Y"))
        else:
            rec = next(r for r in packet["records"] if r["id"] == cid)
            mine = next(x for x in rec["frozen_initial_reviews"] if x["reader_id"] == reader_id)
            review.update(segmentation=mine.get("segmentation"), unexplained_positions=mine["unexplained_positions"],
                          lag_blocks=[[b["start"], b["end"]] for b in rec["blocks"]],
                          unexplained_counts=[int(x) for x in parts[3].split(",")],
                          target_recognized=parts[4].upper().startswith("Y"))
        rows[cid] = review
    missing = [cid for cid in wanted if cid not in rows]
    if missing:
        raise ValueError(f"{len(missing)} IDs missing from the reply, first {missing[:5]}")
    return {cid: rows[cid] for cid in wanted}


def merge(packet, packet_ref, roster_raw, readers, whole_ref=None):
    records = [{"id": rec["id"], "reviews": [r[rec["id"]] for r in readers]} for rec in packet["records"]]
    doc = {"schema": "p35-adopted-readability-reviews-v1", "scope": F.A.SCOPE, "phase": packet["phase"],
           "instructions_sha256": packet["instructions_sha256"], "roster_sha256": P.digest(roster_raw),
           "primary_record_sha256": packet["primary_record_sha256"], "packet_ref": packet_ref, "records": records}
    if whole_ref is not None:
        doc["whole_text_reviews_ref"] = whole_ref
    return doc


def main():
    cmd = sys.argv[1]
    if cmd == "prompt":
        Path(sys.argv[3]).write_text(prompt(json.loads(Path(sys.argv[2]).read_text())))
    elif cmd == "collect":
        packet, reply = json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3]).read_text()
        roster = json.loads(Path(sys.argv[4]).read_text())
        Path(sys.argv[6]).write_text(json.dumps(collect(packet, reply, roster, sys.argv[5]), indent=1) + "\n")
    elif cmd == "merge":
        packet, packet_ref = json.loads(Path(sys.argv[2]).read_text()), json.loads(Path(sys.argv[3]).read_text())
        roster_raw = Path(sys.argv[4]).read_bytes()
        readers = [json.loads(Path(p).read_text()) for p in sys.argv[6:8]]
        whole = json.loads(Path(sys.argv[8]).read_text()) if len(sys.argv) > 8 else None
        Path(sys.argv[5]).write_bytes(P.encode(merge(packet, packet_ref, roster_raw, readers, whole)))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
