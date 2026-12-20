"""Tests for the G3a quick early reject (audit/crib_gate.py). The texts are built from the canonical reference, so this
file holds no clue words. Synthetic only; no K4 output is read."""
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import crib_gate as G  # noqa: E402

POS = G.published_positions()


def text_with(matches, seed=0):
    rng = random.Random(seed)
    letters = [rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(97)]
    keep = sorted(POS)[:matches]
    for at, ch in POS.items():
        letters[at] = ch if at in keep else ("A" if ch != "A" else "B")
    return "".join(letters)


class CribGate(unittest.TestCase):
    def test_reference_is_24_positions_in_range(self):
        self.assertEqual(len(POS), 24)
        self.assertTrue(all(0 <= at < 97 for at in POS))

    def test_verdict_thresholds(self):
        for matches, verdict in ((24, "PROCEED_24_OF_24"), (23, "REJECT_D3_FLAG"), (20, "REJECT_D3_FLAG"),
                                 (19, "REJECT"), (0, "REJECT")):
            row = G.check(text_with(matches), POS)
            self.assertEqual((row["matches"], row["verdict"]), (matches, verdict))
            self.assertEqual(len(row["mismatched_positions"]), 24 - matches)

    def test_invalid_candidates(self):
        self.assertEqual(G.check("ABC", POS)["verdict"], "INVALID_CANDIDATE")
        self.assertEqual(G.check(text_with(24)[:-1] + "1", POS)["verdict"], "INVALID_CANDIDATE")

    def test_report_from_features_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            feats = Path(tmp) / "features.jsonl"
            rows = [{"id": "X%03d" % i, "cands": {"O3": {"plaintext": text_with(m, i)}}} for i, m in enumerate((24, 21, 3))]
            feats.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            out = Path(tmp) / "report.json"
            self.assertEqual(G.main(["--candidates", str(feats), "--family", "O3", "--report", str(out)]), 0)
            report = json.loads(out.read_text())
            self.assertEqual(report["counts"], {"PROCEED_24_OF_24": 1, "REJECT_D3_FLAG": 1, "REJECT": 1})
            self.assertTrue(report["any_proceed"])
            self.assertEqual(report["max_matches"], 24)
            with self.assertRaises(FileExistsError):  # reports are create-only
                G.main(["--candidates", str(feats), "--family", "O3", "--report", str(out)])


if __name__ == "__main__":
    unittest.main()
