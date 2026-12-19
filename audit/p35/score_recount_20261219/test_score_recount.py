#!/usr/bin/env python3
"""Synthetic-only tests.  No stored feature, truth, clue, or target file is read."""

from __future__ import annotations

import argparse
import ast
import contextlib
from fractions import Fraction
import hashlib
import io
import json
import math
import os
from pathlib import Path
import random
import resource
import struct
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_recount as audit


def digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def header(order: int) -> bytes:
    return b"R59LM" + bytes([order, 0, 0])


def byte_offset(word: str) -> int:
    index = 0
    for letter in word:
        index = 26 * index + ord(letter) - 65
    return 8 + 4 * (sum(26**k for k in range(1, len(word))) + index)


def write_small(path: Path, order: int = 2, *, replacements=None) -> str:
    values = []
    for k in range(1, order + 1):
        values.extend(-(k + (i % 101) / 31.0) for i in range(26**k))
    with path.open("wb") as handle:
        handle.write(header(order))
        handle.write(struct.pack(f"<{len(values)}f", *values))
        for word, value in (replacements or {}).items():
            handle.seek(byte_offset(word))
            handle.write(struct.pack("<f", value))
    return digest(path)


def synthetic_reader(path: Path, order: int = 2, sha: str | None = None):
    # The only configurable headers/orders/digests are explicit test calls to
    # the private reader.  The production CLI exposes none of these controls.
    return audit._CheckedTable(path, required_header=header(order),
                               required_sha256=sha or digest(path))


def candidate(plaintext: str = "ABC" * 32 + "A", primer: str = "BCA" * 8,
              saved: float = -1.0) -> dict:
    return {"family": "O3", "plaintext": plaintext,
            "claim": {"family": "O3", "alphabet": "AZ", "mode": "VIG",
                      "lag": len(primer), "primer": primer}, "lm6": saved}


def feature(row_id: str = "SYN000", cand: dict | None = None) -> dict:
    return {"id": row_id, "cands": {"O3": cand or candidate()}}


class SmallModelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="synthetic-small-", dir=HERE)
        self.root = Path(self.temp.name)
        self.path = self.root / "synthetic_order2.bin"
        self.sha = write_small(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_model_shape_digest_and_direct_base26_lookup(self):
        with synthetic_reader(self.path, sha=self.sha) as model:
            self.assertEqual(model.entries_checked, 26 + 26**2)
            self.assertEqual(model.receipt["sha256"], self.sha)
            got = model.terms("ABCA")
            expected_indices = [(1, 0), (2, 1), (2, 28), (2, 52)]
            expected = [struct.unpack("<f", struct.pack("<f", -(k + (i % 101) / 31.0)))[0]
                        for k, i in expected_indices]
            self.assertEqual(got, expected)

    def test_header_magic_order_and_padding_rejected(self):
        for offset, byte in ((0, ord("X")), (5, 3), (6, 1), (7, 1)):
            with self.subTest(offset=offset):
                write_small(self.path)
                with self.path.open("r+b") as handle:
                    handle.seek(offset)
                    handle.write(bytes([byte]))
                with self.assertRaisesRegex(audit.AuditError, "header"):
                    synthetic_reader(self.path)

    def test_truncation_and_extra_bytes_rejected(self):
        original = self.path.read_bytes()
        for body in (original[:-4], original + b"\0\0\0\0"):
            with self.subTest(length=len(body)):
                self.path.write_bytes(body)
                with self.assertRaisesRegex(audit.AuditError, "size"):
                    synthetic_reader(self.path)

    def test_body_corruption_rejected_by_digest(self):
        with self.path.open("r+b") as handle:
            handle.seek(8)
            handle.write(struct.pack("<f", -9.0))
        with self.assertRaisesRegex(audit.AuditError, "SHA-256"):
            synthetic_reader(self.path, sha=self.sha)

    def test_nonfinite_unaccessed_entries_rejected(self):
        for number in (math.nan, math.inf, -math.inf):
            with self.subTest(number=repr(number)):
                write_small(self.path, replacements={"ZZ": number})
                with self.assertRaisesRegex(audit.AuditError, "nonfinite model entry"):
                    synthetic_reader(self.path)

    def test_model_mutation_detected(self):
        with synthetic_reader(self.path) as model:
            with self.path.open("r+b") as handle:
                handle.seek(8)
                handle.write(struct.pack("<f", -10.0))
            with self.assertRaisesRegex(audit.AuditError, "changed"):
                model.assert_unchanged()

    def test_production_reader_has_no_small_order_escape(self):
        with self.assertRaisesRegex(audit.AuditError, "header"):
            audit.open_pinned_model(self.path)

    def test_stream_context_resets_at_primer(self):
        with synthetic_reader(self.path) as model:
            p, q = "A" * 97, "B" * 24
            separate = math.fsum(model.terms(p) + model.terms(q)) / 121
            concatenated = math.fsum(model.terms(p + q)) / 121
            cand = candidate(p, q, separate)
            result = audit.recount_candidate(model, cand)
            self.assertEqual(result["scalar_lm6"], separate)
            self.assertNotEqual(separate, concatenated)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual([s["positions"] for s in result["streams"]], [97, 24])

    def test_tampered_saved_score_rejected(self):
        with synthetic_reader(self.path) as model:
            cand = candidate()
            ref = audit.recount_candidate(model, cand)
            cand["lm6"] = ref["scalar_lm6"]
            self.assertEqual(audit.recount_candidate(model, cand)["status"], "PASS")
            cand["lm6"] += max(0.01, 2 * ref["allowed_absolute_error_upper"])
            self.assertEqual(audit.recount_candidate(model, cand)["status"], "FAIL")

    def test_gamma_and_displayed_bounds_are_conservative(self):
        self.assertEqual(audit._gamma(92, audit.U32), Fraction(92, 2**24 - 92))
        for exact in (Fraction(1, 3), Fraction(1, 2**1100), Fraction(1234567, 123456789)):
            self.assertGreaterEqual(Fraction.from_float(audit._upper_float(exact)), exact)

    def test_extreme_tail_overflow_risk_fails_closed(self):
        write_small(self.path, replacements={"AA": float(audit.F32_MAX)})
        with synthetic_reader(self.path) as model:
            with self.assertRaisesRegex(audit.AuditError, "overflow"):
                audit.recount_candidate(model, candidate("A" * 97, "B" * 24))

    def test_candidate_text_lengths_alphabet_and_nonfinite_rejected(self):
        changes = [
            lambda c: c.update(plaintext="A" * 96),
            lambda c: c.update(plaintext="a" * 97),
            lambda c: c.update(plaintext="A" * 96 + "É"),
            lambda c: c["claim"].update(primer="B" * 23),
            lambda c: c["claim"].update(lag=23),
            lambda c: c["claim"].update(lag=34),
            lambda c: c["claim"].update(lag=True),
            lambda c: c["claim"].update(alphabet="OTHER"),
            lambda c: c["claim"].update(mode="OTHER"),
            lambda c: c.update(lm6=math.nan),
            lambda c: c.update(lm6=math.inf),
            lambda c: c.update(lm6=True),
            lambda c: c.update(lm6="-1"),
            lambda c: c.update(family="D1"),
            lambda c: c["claim"].update(family="D1"),
        ]
        for i, mutate in enumerate(changes):
            with self.subTest(case=i):
                cand = candidate()
                mutate(cand)
                with self.assertRaises(audit.AuditError):
                    audit.validate_candidate(cand)


class FeatureAndCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="synthetic-cli-", dir=HERE)
        self.root = Path(self.temp.name)
        self.path = self.root / "synthetic_order2.bin"
        write_small(self.path)
        self.features = self.root / "synthetic_features.jsonl"
        with synthetic_reader(self.path) as model:
            self.cand = candidate()
            self.cand["lm6"] = audit.recount_candidate(model, self.cand)["scalar_lm6"]

    def tearDown(self):
        self.temp.cleanup()

    def run_rows(self, rows: list[str | dict], expected: int | None = None):
        self.features.write_text("".join(
            (row if isinstance(row, str) else json.dumps(row)) + "\n" for row in rows),
            encoding="utf-8")
        with mock.patch.object(audit, "open_pinned_model", side_effect=lambda path: synthetic_reader(path)):
            return audit.run_audit(self.features, self.path, len(rows) if expected is None else expected)

    def test_complete_rows_preserve_order_and_hashes(self):
        rows = [feature("SYN_B", self.cand), feature("SYN_A", self.cand)]
        report = self.run_rows(rows)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual([r["id"] for r in report["rows"]], ["SYN_B", "SYN_A"])
        self.assertEqual(report["counts"], {
            "expected_rows": 2, "physical_rows": 2, "unique_ids": 2,
            "validated_candidates": 2, "scores_within_bound": 2,
            "failed_rows": 0, "skipped_rows": 0})
        self.assertEqual(report["input"]["sha256"], digest(self.features))
        self.assertEqual(report["model"]["sha256"], digest(self.path))
        self.assertEqual(report["sources"][0]["sha256"], digest(Path(audit.__file__)))
        self.assertIn("rank stability", report["not_certified"])

    def test_duplicate_ids_missing_o3_and_count_mismatch_rejected(self):
        cases = [([feature("SYN", self.cand), feature("SYN", self.cand)], 2),
                 ([{"id": "SYN", "cands": {}}], 1),
                 ([feature("SYN", self.cand)], 2)]
        for rows, expected in cases:
            with self.subTest(rows=rows, expected=expected):
                report = self.run_rows(rows, expected)
                self.assertEqual(report["status"], "FAIL")
                self.assertEqual(report["counts"]["physical_rows"], len(rows))
                self.assertEqual(report["counts"]["skipped_rows"], 0)

    def test_blank_malformed_duplicate_keys_and_nonfinite_rows_rejected(self):
        for row in ("", "{", "[]", '{"id":"a","id":"b"}',
                    '{"x":NaN}', '{"x":Infinity}', '{"x":1e999}'):
            with self.subTest(row=row):
                report = self.run_rows([row])
                self.assertEqual(report["status"], "FAIL")
                self.assertEqual(report["counts"]["failed_rows"], 1)
                self.assertEqual(report["input"]["sha256"], digest(self.features))

    def test_tampering_fails_entire_report(self):
        self.cand["lm6"] += 0.1
        report = self.run_rows([feature("SYN", self.cand)])
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(report["counts"]["validated_candidates"], 1)
        self.assertEqual(report["counts"]["scores_within_bound"], 0)

    def test_cli_writes_failure_report_before_feature_access(self):
        output = self.root / "failure.json"
        missing_features = self.root / "must_not_be_opened.jsonl"
        with contextlib.redirect_stderr(io.StringIO()):
            code = audit.main(["--model", str(self.path), "--features", str(missing_features),
                               "--expected-count", "1", "--report", str(output)])
        self.assertEqual(code, 2)
        report = json.loads(output.read_text())
        self.assertEqual(report["status"], "FAIL")
        self.assertTrue(any("header" in error for error in report["errors"]))
        self.assertNotIn("input", report)

    def test_cli_refuses_to_overwrite_any_existing_path(self):
        output = self.root / "existing.json"
        original = b"frozen synthetic sentinel\n"
        output.write_bytes(original)
        with mock.patch.object(audit, "run_audit") as run, contextlib.redirect_stderr(io.StringIO()):
            code = audit.main(["--model", "missing", "--features", "missing",
                               "--expected-count", "1", "--report", str(output)])
        self.assertEqual(code, 2)
        self.assertEqual(output.read_bytes(), original)
        run.assert_not_called()

    def test_cli_complete_synthetic_run_does_not_modify_inputs(self):
        self.features.write_text(json.dumps(feature("SYN", self.cand)) + "\n")
        before = (digest(self.features), digest(self.path))
        output = self.root / "success.json"
        with mock.patch.object(audit, "open_pinned_model", side_effect=lambda path: synthetic_reader(path)), \
                contextlib.redirect_stderr(io.StringIO()):
            code = audit.main(["--model", str(self.path), "--features", str(self.features),
                               "--expected-count", "1", "--report", str(output)])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output.read_text())["status"], "PASS")
        self.assertEqual(before, (digest(self.features), digest(self.path)))


class FrozenOrderSixParityTests(unittest.TestCase):
    """Exact frozen LM6.score, extracted by AST without importing its module.

    Importing lm33.py would load a real quadgram table.  We execute only the
    checked LM6 class body with NumPy and feed it a sparse synthetic model.
    Construction uses one explicit payload map: the original constructor briefly
    holds two full-file maps and exceeds a 2048 MiB address-space limit.  This
    fixture checks the exact frozen score method, not its model constructor.
    """

    @classmethod
    def setUpClass(cls):
        import numpy as np
        cls.np = np
        cls.temp = tempfile.TemporaryDirectory(prefix="synthetic-order6-", dir=HERE)
        cls.path = Path(cls.temp.name) / "sparse_artificial_order6.bin"
        rng_a, rng_b = random.Random(101), random.Random(202)
        cls.rank_a = "CDEFG" + "".join(rng_a.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(92))
        cls.rank_b = "LMNOP" + "".join(rng_b.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(92))
        all_words = [s[i:i + 6] for s in (cls.rank_a, cls.rank_b) for i in range(92)]
        assert len(all_words) == len(set(all_words))
        assert not set(all_words) & {"A" * 6, "B" * 6, "Z" * 6}
        with cls.path.open("wb") as handle:
            handle.write(header(6))
            handle.truncate(audit.MODEL_SIZE)
            for k in range(1, 7):
                for word, value in (("A" * k, -(k / 4 + k / 1000)),
                                    ("B" * k, -(1 + 3 * k / 10))):
                    handle.seek(byte_offset(word))
                    handle.write(struct.pack("<f", value))
            for j in range(1, 6):
                handle.seek(byte_offset("A" * (6 - j) + "B" * j))
                handle.write(struct.pack("<f", -20.0 - j))
            for text, values in ((cls.rank_a, [-1e8, -2.0] + [-1.0] * 90),
                                 (cls.rank_b, [-1.0] * 91 + [-1e8])):
                for i, value in enumerate(values):
                    handle.seek(byte_offset(text[i:i + 6]))
                    handle.write(struct.pack("<f", value))
        cls.sha = digest(cls.path)
        cls.reader = synthetic_reader(cls.path, order=6, sha=cls.sha)
        cls.source = HERE.parents[2] / "audit/p33/solver/lm33.py"
        source_bytes = cls.source.read_bytes()
        assert hashlib.sha256(source_bytes).hexdigest() == audit.SOURCE_PINS["audit/p33/solver/lm33.py"]
        tree = ast.parse(source_bytes, filename=str(cls.source))
        frozen_class = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "LM6")
        namespace = {"np": np}
        exec(compile(ast.Module(body=[frozen_class], type_ignores=[]), str(cls.source), "exec"), namespace)
        cls.frozen = object.__new__(namespace["LM6"])
        cls.frozen.K = 6
        cls.frozen.T = {}
        cls.payload = np.memmap(cls.path, dtype=np.float32, mode="r", offset=8)
        offset = 0
        for order in range(1, 7):
            cls.frozen.T[order] = cls.payload[offset:offset + 26**order]
            offset += 26**order
        assert offset == cls.payload.size

    @classmethod
    def tearDownClass(cls):
        cls.reader.close()
        # Release all NumPy memmaps before removing the synthetic sparse file.
        cls.frozen.T.clear()
        del cls.frozen
        cls.payload._mmap.close()
        del cls.payload
        cls.temp.cleanup()

    def saved_score(self, text: str, primer: str) -> float:
        np = self.np
        p = np.array([[ord(c) - 65 for c in text]], dtype=np.int64)
        q = np.array([[ord(c) - 65 for c in primer]], dtype=np.int64)
        return float(((self.frozen.score(p) + self.frozen.score(q)) / (len(text) + len(primer)))[0])

    def test_full_model_size_finiteness_and_all_allowed_lags(self):
        self.assertEqual(self.reader.size, 1_285_089_632)
        self.assertEqual(self.reader.entries_checked, 321_272_406)
        nonzero_deltas = 0
        for lag in range(24, 34):
            with self.subTest(lag=lag):
                text, primer = "A" * 97, "B" * lag
                saved = self.saved_score(text, primer)
                result = audit.recount_candidate(self.reader, candidate(text, primer, saved))
                self.assertEqual(result["status"], "PASS")
                self.assertEqual([s["prefix_float64_terms"] for s in result["streams"]], [5, 5])
                self.assertEqual([s["tail_float32_terms"] for s in result["streams"]], [92, lag - 5])
                self.assertLessEqual(result["absolute_delta_upper"], result["allowed_absolute_error_upper"])
                nonzero_deltas += result["absolute_delta_upper"] > 0
        self.assertGreater(nonzero_deltas, 0)

    def test_rank_reversal_is_possible_inside_valid_rounding_envelopes(self):
        q = "Z" * 24
        results = [audit.recount_candidate(self.reader, candidate(p, q, self.saved_score(p, q)))
                   for p in (self.rank_a, self.rank_b)]
        a, b = results
        self.assertEqual([x["status"] for x in results], ["PASS", "PASS"])
        self.assertGreater(a["saved_lm6"], b["saved_lm6"])
        self.assertLess(a["scalar_lm6"], b["scalar_lm6"])
        # The fixture is arithmetic-only; it makes no statement about a real
        # candidate ranking.  The auditor deliberately never sorts either list.

    def test_full_order_six_stream_boundary_is_independent(self):
        p, q = "A" * 97, "B" * 24
        separate = audit.recount_candidate(self.reader, candidate(p, q, self.saved_score(p, q)))
        joined = math.fsum(self.reader.terms(p + q)) / 121
        self.assertNotEqual(separate["scalar_lm6"], joined)
        self.assertGreater(abs(separate["scalar_lm6"] - joined),
                           separate["allowed_absolute_error_upper"])

    def test_full_order_tampered_score_rejected(self):
        p, q = "A" * 97, "B" * 33
        good = candidate(p, q, self.saved_score(p, q))
        bound = audit.recount_candidate(self.reader, good)["allowed_absolute_error_upper"]
        good["lm6"] += 3 * bound
        self.assertEqual(audit.recount_candidate(self.reader, good)["status"], "FAIL")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--small", action="store_true", help="omit the sparse order-six NumPy parity fixture")
    parser.add_argument("--receipt", required=True, type=Path)
    args = parser.parse_args()
    if os.path.lexists(args.receipt):
        parser.error("refusing to overwrite test receipt")
    classes = [SmallModelTests, FeatureAndCliTests]
    if not args.small:
        classes.append(FrozenOrderSixParityTests)
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls) for cls in classes)
    wall_start, cpu_start = time.monotonic(), time.process_time()
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    receipt = {
        "status": "PASS" if result.wasSuccessful() else "FAIL",
        "scope": "synthetic code/model fixtures only; no stored features or target data accessed",
        "suite": "small" if args.small else "full_with_frozen_order6_parity",
        "tests_run": result.testsRun, "failures": len(result.failures),
        "errors": len(result.errors), "skipped": len(result.skipped),
        "failure_details": [(str(case), detail) for case, detail in result.failures + result.errors],
        "wall_seconds": time.monotonic() - wall_start,
        "cpu_seconds": time.process_time() - cpu_start,
        "process_peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
        "auditor_sha256": digest(Path(audit.__file__)),
        "tests_sha256": digest(Path(__file__)),
        "frozen_lm33_source_sha256": audit.SOURCE_PINS["audit/p33/solver/lm33.py"],
        "numpy_version": None if args.small else FrozenOrderSixParityTests.np.__version__,
        "sparse_fixture_size_bytes": None if args.small else audit.MODEL_SIZE,
        "sparse_fixture_sha256": None if args.small else getattr(FrozenOrderSixParityTests, "sha", None),
        "frozen_parity_boundary": None if args.small else
            "unmodified AST-extracted LM6.score; test-only construction from one NumPy payload mapping",
        "production_model_read": False,
    }
    with args.receipt.open("x", encoding="utf-8") as output:
        json.dump(receipt, output, sort_keys=True, indent=2)
        output.write("\n")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
