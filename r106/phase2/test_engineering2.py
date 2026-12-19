#!/usr/bin/env python3
"""Bounded artificial-only checks. Never loads registered cases/model or S105."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import protocol2 as p
from controls2 import literal_state, literal_proposal, compare, scalar_accept
from jobs2 import supervised_worker
from freeze2 import resource_complete
import freeze2
from search2 import nomination
sys.path.insert(0, str(p.PHASE1))
import kernel106 as kernel
import reference106 as ref
import numpy as np


class ArtificialEngineering(unittest.TestCase):
    def test_counter_stream_and_rejection(self):
        rng = p.CounterStream("artificial-only/stream")
        expected = []
        for counter in range(2):
            raw = hashlib.sha256(b"R106-P2-DEV-v1\0artificial-only/stream\0" + counter.to_bytes(8, "big")).digest()
            expected.extend(int.from_bytes(raw[i:i + 4], "big") for i in range(0, 32, 4))
        self.assertEqual([rng.word() for _ in range(16)], expected)
        self.assertEqual(rng.record()["words_consumed"], 16)
        rng = p.CounterStream("artificial-only/rejection")
        rng.words = (2 ** 32 - 1, 7)
        self.assertEqual(rng.randbelow(26), 7)
        self.assertEqual(rng.words_consumed, 2)

    def test_schedule_temperature_and_acceptance_edges(self):
        for start, t0 in enumerate((3.5, 10, 30, 100)):
            self.assertAlmostEqual(p.temperature(start, 0), t0)
            self.assertEqual(p.temperature(start, 24999), .05)
            for word in (0, 2 ** 32 - 1):
                for old, new in ((0, 0), (0, 100), (0, -1), (0, -100000000)):
                    self.assertEqual(p.accepted(old, new, word, p.temperature(start, 24999)),
                                     scalar_accept(old, new, word, start, 24999))
        rng, counts = p.CounterStream("artificial-only/schedule"), [0] * 4
        for t in range(40):
            kind, u, v = p.proposal_args(t, 5, rng)
            counts[kind] += 1
            if kind < 2:
                self.assertNotEqual(u, v)
        self.assertEqual(counts, [32, 4, 2, 2])
        self.assertEqual(rng.words_consumed, 78)
        with self.assertRaises(ValueError):
            p.temperature(0, 25000)

    def test_tiny_artificial_kernel_adapter_and_primer(self):
        # Eighty artificial proposals, not registered controls, cases or a model.
        artificial_scores = [-(i % 997) for i in range(26 ** 4)]
        model = np.array(artificial_scores, dtype=np.int64)
        ct = "".join(p.AZ[(i * 11 + i // 7) % 26] for i in range(97))
        L, s1, s2 = 2, -1, -1
        context = kernel.Context.create(ct, L, s1, s2)
        for start in range(4):
            rng = p.CounterStream(f"artificial-only/keys/{start}")
            A, B, c = rng.alphabet(), rng.alphabet(), rng.randbelow(26)
            starts = [rng.randbelow(26) for _ in range(L)]
            b = [B.index(ch) for ch in p.AZ]
            current = kernel.make_state(context, A, b, c, starts, model)
            scalar = literal_state(ct, A, b, c, starts, L, s1, s2, artificial_scores)
            compare(current, scalar, context)
            for t in range(20):
                kind, u, v = p.proposal_args(t, L, rng)
                proposal = kernel.propose(context, current, kind, u, v, model)
                literal = literal_proposal(ct, scalar, kind, u, v, artificial_scores)
                compare(proposal, literal, context)
                word = rng.word()
                self.assertEqual(p.accepted(current.integer_score, proposal.integer_score, word, p.temperature(start, t)),
                                 scalar_accept(scalar["integer_score"], literal["integer_score"], word, start, t))
                current, scalar = proposal, literal
                ref.witness(ct, proposal.record(context), artificial_scores)
            bad = current.record(context)
            bad["primer"][0] = (bad["primer"][0] + 1) % 26
            with self.assertRaises(AssertionError):
                ref.witness(ct, bad, artificial_scores)

    def test_nomination_boundary_and_tie(self):
        text = "A" * 97
        states = [{"integer_score": -4300000, "plaintext": text},
                  {"integer_score": -4300000, "plaintext": "B" * 7 + "A" * 90},
                  {"integer_score": -5000000, "plaintext": "C" * 97},
                  {"integer_score": -5000000, "plaintext": "D" * 97}]
        result = nomination(states)
        self.assertTrue(result["nominated"])
        self.assertEqual(result["winner_start"], 0)
        states[1]["plaintext"] = "B" * 8 + "A" * 89
        self.assertFalse(nomination(states)["nominated"])
        states[1]["plaintext"] = text
        states[0]["integer_score"] = states[1]["integer_score"] = -4300001
        self.assertFalse(nomination(states)["nominated"])

    def test_changed_input_and_truth_field_rejection(self):
        cases = [{"id": f"D{i:03d}", "ciphertext": "A" * 97, "L": 1, "s1": 1, "s2": -1,
                  "streams": [p.domains(f"D{i:03d}", s) for s in range(4)]} for i in range(25)]
        bundle = {"schema": "r106-phase2-challenges-v1", "cases": cases}
        p.validate_challenges(bundle)
        cases[0]["plaintext"] = "B" * 97
        with self.assertRaises(p.GateFailure):
            p.validate_challenges(bundle)
        del cases[0]["plaintext"]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            here = root / "r106/phase2"
            (here / "inputs").mkdir(parents=True)
            raw = p.json_bytes(bundle)
            pins = f"{p.sha(raw)}  r106/phase2/inputs/challenges.json\n{p.MODEL_SHA256}  k4kit/data/quad_log10.f32\n"
            (here / "INPUTS.sha256").write_text(pins)
            cases[0]["ciphertext"] = "B" + "A" * 96
            (here / "inputs/challenges.json").write_bytes(p.json_bytes(bundle))
            with mock.patch.object(p, "ROOT", root), mock.patch.object(p, "HERE", here):
                with self.assertRaises(p.GateFailure):
                    p.load_challenges()

    def test_same_group_watchdog_and_timeout_cleanup(self):
        with tempfile.TemporaryDirectory() as temp:
            complete = Path(temp) / "complete"
            complete.mkdir()
            result = supervised_worker([sys.executable, "-I", "-c", "import os; print(os.getpgrp())"], complete, wall=2.0, cpu=2)
            self.assertEqual(result["status"], "COMPLETE")
            self.assertEqual(result["observed_pgids"], [os.getpgrp()])
            self.assertEqual(int((complete / "STDOUT.txt").read_text()), os.getpgrp())
            timeout = Path(temp) / "timeout"
            timeout.mkdir()
            result = supervised_worker([sys.executable, "-I", "-c", "import time; time.sleep(5)"], timeout, wall=.15, cpu=2)
            self.assertEqual(result["status"], "INCOMPLETE")
            self.assertEqual(result["reason"], "case wall ceiling reached")
            self.assertLess(result["wall_seconds"], 1.5)
            with self.assertRaises(ChildProcessError):
                os.waitpid(result["worker_pid"], os.WNOHANG)
            with self.assertRaises(ProcessLookupError):
                os.kill(result["worker_pid"], 0)

    def test_missing_readiness_and_exclusive_write(self):
        with self.assertRaises(p.GateFailure):
            p.check_readiness(HERE / "NO_READINESS.json", None, "joint")
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "once.json"
            p.write_once(dest, b"first")
            with self.assertRaises(FileExistsError):
                p.write_once(dest, b"replacement")
            self.assertEqual(dest.read_bytes(), b"first")

    def test_resource_failure_overrides_result(self):
        row = {"wrapper": "audit/run_bounded_agg.py", "budget": {"max_wall_seconds": 1800, "max_cpu_seconds": 1800, "max_ram_mb": 2048},
               "wall_seconds": 5., "cpu_seconds": 4., "aggregate_peak_rss_mb": 80., "samples": 2,
               "status": "COMPLETE", "exit_code": 0, "reason": None}
        self.assertTrue(resource_complete(row, "joint"))
        row["status"] = "INCOMPLETE"
        self.assertFalse(resource_complete(row, "joint"))
        row.update(status="COMPLETE", wall_seconds=1800.1)
        self.assertFalse(resource_complete(row, "joint"))

    def test_preflight_failure_can_be_frozen_without_outputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            here = root / "r106/phase2"
            here.mkdir(parents=True)
            (here / "joint_ATTEMPT.json").write_text('{"retry_allowed":false}')
            (here / "joint_resources.json").write_text('{"status":"INCOMPLETE"}')
            with mock.patch.object(freeze2, "HERE", here), mock.patch.object(p, "ROOT", root):
                paths = freeze2.output_paths("joint")
                self.assertEqual(paths, {"r106/phase2/joint_ATTEMPT.json", "r106/phase2/joint_resources.json"})
                (here / "joint_resources.json").write_text('{"status":"COMPLETE"}')
                with self.assertRaises(p.GateFailure):
                    freeze2.output_paths("joint")


if __name__ == "__main__":
    print("ARTIFICIAL_ENGINEERING_ONLY: registered cases=0, registered control calls=0, S105 calls=0", flush=True)
    unittest.main(verbosity=2)
