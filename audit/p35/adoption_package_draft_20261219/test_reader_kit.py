#!/usr/bin/env python3
"""Artificial end-to-end test of reader_kit.py against the real postfreeze validators (no K4, no model, no clues).
Builds the artificial all-A verified record from test_postfreeze, renders both packets as reader prompts, simulates
two readers' plain-text replies, converts them with reader_kit, and requires initial_reviews/all_reviews to accept them.
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "adoption_20261219"))
import reader_kit as K  # noqa: E402
import test_postfreeze as T  # noqa: E402

F, P, A = T.F, T.P, T.A


def whole_reply(packet, pass_ids):
    lines = ["Here are my judgments:"]
    for rec in packet["records"]:
        if rec["id"] in pass_ids:
            lines.append(f"{rec['id']} | PASS | Artificial all-A control | {' '.join(rec['plaintext'])} | - | NO")
        else:
            lines.append(f"{rec['id']} | FAIL | Artificial control judged unreadable | - | 0-96 | NO")
    return "\n".join(lines)


def block_reply(packet, pass_ids):
    out = []
    for rec in packet["records"]:
        n = len(rec["blocks"])
        if rec["id"] in pass_ids:
            out.append(f"{rec['id']} | PASS | Every block explained | {','.join(['0'] * n)} | NO")
        else:
            out.append(f"{rec['id']} | FAIL | Unreadable | {','.join(str(b['end'] - b['start']) for b in rec['blocks'])} | NO")
    return "\n".join(out)


class ReaderKitTests(unittest.TestCase):
    def test_round_trip_through_the_real_validators(self):
        inputs, features, answers, cal = T.artificial_menu()
        verified = F.verify_records(inputs, features, answers, cal)
        reader, fixed_roster = T.FakeGit(), T.roster()
        roster_raw, verified_raw = P.encode(fixed_roster), P.encode(verified)
        paths = {k: "r999/" + k + ".json" for k in ("whole_text_packet", "whole_text_reviews", "lag_block_packet",
                                                    "lag_block_reviews", "custody_reveal")}
        plan = {"evaluation": {"paths": paths}}
        freeze_ref = {"commit": "1" * 40, "path": "r999/OUTPUT_FREEZE.json", "sha256": "0" * 64}
        packet1 = F.whole_packet(verified, roster_raw)
        text1 = K.prompt(packet1)
        self.assertIn(F.INITIAL_INSTRUCTIONS, text1)
        self.assertNotIn("lm6", text1)
        self.assertNotIn("primer", text1)
        ref1 = reader.add("2" * 40, paths["whole_text_packet"], packet1)
        ids = [r["reader_id"] for r in fixed_roster["reviewers"]]
        passing = {"X000"}
        replies = [K.collect(packet1, whole_reply(packet1, passing), fixed_roster, rid) for rid in ids]
        whole = K.merge(packet1, ref1, roster_raw, replies)
        whole_ref = reader.add("3" * 40, paths["whole_text_reviews"], whole)
        blobs = {"verified": verified_raw, "review_roster": roster_raw}
        F.initial_reviews(reader, plan, freeze_ref, whole_ref, verified, blobs, fixed_roster)
        packet2 = F.lag_packet(verified, roster_raw, whole_ref, whole)
        self.assertIn("[0-23]", K.prompt(packet2))
        ref2 = reader.add("4" * 40, paths["lag_block_packet"], packet2)
        replies2 = [K.collect(packet2, block_reply(packet2, passing), fixed_roster, rid) for rid in ids]
        blocks = K.merge(packet2, ref2, roster_raw, replies2, whole_ref)
        blocks_ref = reader.add("5" * 40, paths["lag_block_reviews"], blocks)
        parameters = {"output_freeze_ref": freeze_ref, "whole_text_reviews_ref": whole_ref, "lag_block_reviews_ref": blocks_ref}
        _, _, outcomes = F.all_reviews(reader, plan, parameters, verified, blobs, fixed_roster)
        self.assertTrue(outcomes["X000"]["whole_text_and_blocks_pass"])
        self.assertFalse(outcomes["X001"]["whole_text_and_blocks_pass"])
        self.assertFalse(any(o["access_breach"] for o in outcomes.values()))

    def test_bad_replies_are_refused(self):
        inputs, features, answers, cal = T.artificial_menu()
        verified = F.verify_records(inputs, features, answers, cal)
        packet = F.whole_packet(verified, P.encode(T.roster()))
        rid = T.roster()["reviewers"][0]["reader_id"]
        short = "\n".join(whole_reply(packet, set()).splitlines()[:50])
        with self.assertRaisesRegex(ValueError, "missing"):
            K.collect(packet, short, T.roster(), rid)
        with self.assertRaisesRegex(ValueError, "verdict"):
            K.collect(packet, whole_reply(packet, set()).replace("| FAIL |", "| MAYBE |", 1), T.roster(), rid)
        with self.assertRaisesRegex(ValueError, "out of bounds"):
            K.collect(packet, whole_reply(packet, set()).replace("0-96", "0-97", 1), T.roster(), rid)


if __name__ == "__main__":
    unittest.main(verbosity=1)
