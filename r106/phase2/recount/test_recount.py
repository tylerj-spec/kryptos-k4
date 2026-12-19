#!/usr/bin/env python3
"""Bounded artificial-only recount checks: no registered Git/data/model reads."""
from array import array
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("independent_recount_under_test", HERE / "recount.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


class ArtificialRecountTests(unittest.TestCase):
    def test_analytic_witness_and_corruptions(self):
        result = r.artificial_controls()
        self.assertEqual(result["corrupt_witnesses_rejected"], 7)
        self.assertEqual(result["registered_data_reads"], 0)

    def test_all_lag_sign_boundaries_against_constant_rank_equation(self):
        for lag in range(1, 6):
            for s1, s2 in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
                primer = list(range(5, 5 + lag))
                # Every plaintext rank is one; both segments have known ranks.
                expected = "".join(r.AZ[(s1 + k) % 26] for k in primer) + r.AZ[(s1 + s2 + 3) % 26] * (97 - lag)
                self.assertEqual(r.encrypt("B" * 97, r.AZ, r.AZ, lag, s1, s2, 3, primer), expected)
                plaintext, ranks = r.decrypt(expected, r.AZ, r.AZ, lag, s1, s2, 3, primer)
                self.assertEqual(plaintext, "B" * 97)
                self.assertEqual(ranks, [1] * 97)

    def test_reset_boundary_is_not_ordinary_feedback(self):
        primer, lag, s1, s2, constant = [2, 7, 11], 3, -1, 1, 5
        resets = {48: 3, 49: 8, 50: 12}
        expected = "".join(r.AZ[(-1 + k) % 26] for k in primer) + "F" * 45
        expected += "".join(r.AZ[(-1 + resets[i]) % 26] for i in (48, 49, 50)) + "F" * 46
        self.assertEqual(len(expected), 97)
        cipher = r.encrypt("B" * 97, r.AZ, r.AZ, lag, s1, s2, constant, primer, resets)
        self.assertEqual(cipher, expected)
        self.assertNotEqual(cipher, r.encrypt("B" * 97, r.AZ, r.AZ, lag, s1, s2, constant, primer))
        self.assertEqual(r.decrypt(cipher, r.AZ, r.AZ, lag, s1, s2, constant, primer, resets)[0], "B" * 97)

    def test_float32_ties_even_size_digest_and_nonfinite(self):
        raw = bytearray(struct.pack("<f", -1.0) * (26**4))
        for index, value in enumerate((0.03125, 0.09375, -0.03125, -0.09375)):
            struct.pack_into("<f", raw, 4 * index, value)
        scores = r.load_scores(raw, hashlib.sha256(raw).hexdigest())
        self.assertEqual(list(scores[:4]), [312, 938, -312, -938])
        self.assertEqual(r.score("A" * 97, scores), 94 * 312)
        self.assertEqual(r.score("Z" * 97, scores), -940000)
        with self.assertRaises(r.AuditFailure):
            r.load_scores(raw, "0" * 64)
        with self.assertRaises(r.AuditFailure):
            r.load_scores(raw[:-1], hashlib.sha256(raw[:-1]).hexdigest())
        for value in (math.inf, -math.inf, math.nan):
            struct.pack_into("<f", raw, 16, value)
            with self.assertRaises(r.AuditFailure):
                r.load_scores(raw, hashlib.sha256(raw).hexdigest())

    def test_separate_counter_block_boundaries_and_rejection(self):
        domain = "artificial-only/counter-vector"
        rng = r.Stream(domain)
        expected = []
        for counter in range(3):
            block = hashlib.sha256(b"R106-P2-DEV-v1\x00artificial-only/counter-vector\x00" + counter.to_bytes(8, "big")).digest()
            expected.extend(struct.unpack(">8I", block))
        self.assertEqual([rng.word() for _ in range(17)], expected[:17])
        self.assertEqual(rng.record(), {"domain": domain, "words_consumed": 17, "blocks_generated": 3, "buffer_position": 1})
        rng = r.Stream("artificial-only/rejection")
        with mock.patch.object(rng, "word", side_effect=[2**32 - 1, 7]) as draw:
            self.assertEqual(rng.below(26), 7)
            self.assertEqual(draw.call_count, 2)
        zero = r.Stream("artificial-only/zero")
        self.assertEqual(zero.record()["buffer_position"], 0)
        [zero.word() for _ in range(8)]
        self.assertEqual(zero.record()["buffer_position"], 8)

    def test_json_and_manifest_corruption(self):
        for raw in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}', '{"x":1e999}'):
            with self.assertRaises(r.AuditFailure):
                r.parse(raw)
        with self.assertRaises(r.AuditFailure):
            r.same(True, 1, "boolean/int")
        with self.assertRaises(r.AuditFailure):
            r.same(1.0, 1, "float/int")
        good = ("a" * 64 + "  artificial/source.py\n").encode()
        self.assertEqual(r.manifest(good), {"artificial/source.py": "a" * 64})
        for bad in (good + good, ("a" * 64 + "  ../outside\n").encode(), ("a" * 64 + "  /absolute\n").encode()):
            with self.assertRaises(r.AuditFailure):
                r.manifest(bad)
        with self.assertRaises(r.AuditFailure):
            r.manifest(good, {"artificial/missing.py"})

    def test_output_file_sets_and_partial_failure_structure(self):
        self.assertEqual(len(r.expected_output_paths("joint")), 208)
        self.assertEqual(len(r.expected_output_paths("baseline")), 18)
        self.assertEqual(len(r.expected_output_paths("evaluation")), 6)
        self.assertIn("r106/phase2/joint_v1/D024/IMPROVEMENTS.jsonl", r.expected_output_paths("joint"))
        with self.assertRaises(r.Incomplete):
            r.Bundle(None, None, "evaluation")

    def test_relative_and_absolute_wrapper_paths(self):
        relative = ["python3", "-B", "-I", "audit/run_bounded_agg.py", "--manifest",
                    "r106/phase2/recount/QA_MANIFEST.json", "--log", "r106/phase2/recount/RECOUNT_RESOURCES.json", "--"]
        r.check_wrapper_paths(relative)
        absolute = relative.copy()
        for index in (3, 5, 7):
            absolute[index] = str(r.ROOT / absolute[index])
        r.check_wrapper_paths(absolute)
        absolute[5] = str(r.HERE / "ENGINEERING_QA.json")
        with self.assertRaises(r.AuditFailure):
            r.check_wrapper_paths(absolute)
        with self.assertRaises(r.AuditFailure):
            r.check_wrapper_paths(relative + ["--manifest", relative[5]])

    def test_resource_failure_overrides_success_claim(self):
        row = {"status": "COMPLETE", "reason": None, "exit_code": 0, "wall_seconds": 10.0, "cpu_seconds": 9.0,
               "max_rss_mb": 80.0, "aggregate_peak_rss_mb": 80.0, "per_process_peak_rss_mb": 82.0,
               "samples": 40, "sample_interval_s": 0.25,
               "budget": {"max_wall_seconds": 1800, "max_cpu_seconds": 1800, "max_ram_mb": 2048},
               "wrapper": "audit/run_bounded_agg.py", "command": ["ARTIFICIAL_ONLY"],
               "semantics": "aggregate over the job's process group: sampled resident memory and CPU time; "
                            "per-process RLIMIT_AS = max_ram_mb; wall clock of the whole job"}
        self.assertTrue(r.resource_complete(row, "joint"))
        row["wall_seconds"] = 1800.1
        self.assertFalse(r.resource_complete(row, "joint"))
        row.update(status="INCOMPLETE", reason="exit code 1", exit_code=1, samples=0)
        self.assertFalse(r.resource_complete(row, "joint"))
        row["cpu_seconds"] = math.nan
        with self.assertRaises(r.AuditFailure):
            r.resource_complete(row, "joint")

    def test_recovery_nomination_and_rival_disposition_rules(self):
        positives = [{"case": f"X{i}", "name": f"P{i}", "class": "positive", "L": i // 2 + 1,
                      "top_matches": 97 if i in (0, 2) else 90 if i in (4, 6, 8, 9) else 0,
                      "nominated": i in (0, 2, 4, 6)} for i in range(10)]
        decoys = [{"case": f"U{i}", "name": f"U{i}", "class": "uniform", "top_matches": None, "nominated": False} for i in range(10)]
        rivals = [{"case": f"R{i}", "name": f"R{i}", "class": "reset_rival", "top_matches": 0, "nominated": False} for i in range(5)]
        rows = positives + decoys + rivals
        self.assertEqual(r.outcome(rows)["development_verdict"], "DEV_PASS")
        decoys[0]["nominated"] = True
        self.assertEqual(r.outcome(rows)["development_verdict"], "RECOVERY_PASS_VALIDATION_BLOCKED")
        decoys[0]["nominated"] = False
        rivals[0].update(top_matches=97, nominated=True)
        result = r.outcome(rows)
        self.assertEqual(result["wrong_positive_nominations_below90"], 0)
        self.assertEqual(result["rivals_requiring_disposition"][0]["interpretation"], "EXACT_EQUIVALENT_PLAINTEXT")
        self.assertEqual(result["development_verdict"], "RECOVERY_PASS_VALIDATION_BLOCKED")
        positives[0]["top_matches"] = 89
        self.assertEqual(r.outcome(rows)["development_verdict"], "DEV_NO_POWER_V1")

    def test_complete_artificial_saved_bundle_contract_and_corruption(self):
        # Synthetic saved records exercise the full retention/baseline adapters.
        # Stream generation is tested separately; no registered-domain draws,
        # registered files, proposal construction, or optimizer call occurs here.
        class FakeBundle:
            def __init__(self, mode):
                self.mode = mode
                self.start = {"pid": 91001, "pgid": 91001}
                self.revision = ("1" if mode == "joint" else "2") * 40
                self.manifest_sha = "3" * 64
                self.documents = {}
            def read(self, path):
                return r.parse(r.canonical(self.documents[path]))
            def lines(self, path):
                yield from self.read(path)
        class ToyScores:
            def __getitem__(self, _):
                return 12
        table = ToyScores()
        execution = ("/artificial/repo", "/artificial/python")
        def worker_receipts(bundle, ident, worker):
            bundle.documents[ident + "/CASE_STARTED.json"] = {"case": ident, "worker_pid": worker,
                "controller_pid": 91001, "pgid": 91001, "retries_allowed": 0}
            bundle.documents[ident + "/RESOURCES.json"] = {"schema": "r106-phase2-case-resources-v1",
                "status": "COMPLETE", "reason": None, "exit_code": 0, "wall_seconds": 1.0, "cpu_seconds": .1,
                "aggregate_peak_rss_mb": 2.0, "wait4_peak_rss_mb": 2.0, "samples": 5, "sample_interval_s": .02,
                "worker_pid": worker, "expected_pgid": 91001, "observed_pgids": [91001], "unexpected_descendants": [],
                "cleanup": "DIRECT_CHILD_REAPED_NO_EXPECTED_DESCENDANTS", "workers": 1, "numerical_threads": 1, "retries": 0,
                "budget": {"max_wall_seconds": 60.0, "max_cpu_seconds": 60, "max_ram_mb": 2048},
                "command": [execution[1], "-I", execution[0] + "/" + r.BASE + "jobs2.py", "--worker", bundle.mode,
                            "--case", ident, "--parent-pid", "91001", "--parent-pgid", "91001"]}
        joint, baselines = FakeBundle("joint"), FakeBundle("baseline")
        challenges, truth, all_finals, all_results = [], {}, [], []
        for i in range(25):
            ident = f"D{i:03d}"
            row = {"id": ident, "ciphertext": "FG" + "D" * 95, "L": 2, "s1": 1, "s2": -1}
            challenges.append(row)
            truth[ident] = {**row, "name": f"P{i:02d}" if i < 10 else f"U{i}" if i < 20 else f"R{i}",
                            "class": "positive" if i < 10 else "uniform" if i < 20 else "reset_rival",
                            "plaintext": None if 10 <= i < 20 else "A" * 97, "B": r.AZ}
            worker_receipts(joint, ident, 92000 + i)
            history, finals, starts = [], [], []
            for s in range(4):
                state = {"A": r.AZ, "B": r.AZ, "b": list(range(26)), "c": 3, "starts": [0, 0], "primer": [5, 6],
                         "ranks": [0] * 97, "plaintext": "A" * 97, "integer_score": 1128, "L": 2, "s1": 1, "s2": -1,
                         "case": ident, "start": s, "proposal": -1, "event": "initial_best", "nomination": r.NOM_NONE}
                history.append(state)
                finals += [{**state, "event": "final_start_best"}, {**state, "event": "final_start_state", "proposal": 24999}]
                starts.append({"start": s, "T0": r.T0[s], "proposals": 25000, "proposal_types": [20000, 2500, 1250, 1250],
                               "accepted": 0, "accepted_types": [0, 0, 0, 0], "strict_improvements": 0, "best_proposal": -1,
                               "best_integer_score": 1128, "final_integer_score": 1128, "streams": {}})
            finals.append({**finals[0], "event": "best_across_four_starts", "nomination": "NOMINATED_FOR_DEVELOPMENT_REVIEW"})
            counters = {"schema": "r106-phase2-case-progress-v1", "case": ident, "status": "COMPLETE", "completed_starts": 4,
                        "completed_proposals": 100000, "proposal_types": [80000, 10000, 5000, 5000], "accepted": 0,
                        "retained_states": 4, "final_states": 9, "active_start": 3, "local_proposal": 24999, "streams": {}}
            result = {"schema": "r106-phase2-case-result-v1", "case": ident, "status": "COMPLETE", "starts": starts,
                      "nomination": {"nominated": True, "winner_start": 0, "agreements_to_winner": [97] * 4,
                                     "score_threshold_integer": -4300000, "agreement_threshold": 90},
                      "counters": counters, "worker_solve_seconds": .5, "resource_status": "PENDING_EXTERNAL_CASE_WATCHDOG",
                      "S105_calls": 0, "model_sha256": r.MODEL_SHA}
            joint.documents.update({ident + "/IMPROVEMENTS.jsonl": history, ident + "/FINAL_STATES.json": finals,
                                    ident + "/PROGRESS.json": counters, ident + "/CASE_RESULT.json": result})
            all_finals += finals
            all_results.append(result)
        controls = {"schema": "r106-phase2-controls-v1", "status": "PASS", "counts": r.CONTROL_COUNTS,
                    "proposal_types": [1280, 160, 80, 80], "scope": "ARTIFICIAL_ALGEBRA_AND_ADAPTER_CONTROLS_ONLY",
                    "reference_sha256": r.REFERENCE_SHA, "kernel_sha256": r.KERNEL_SHA, "model_sha256": r.MODEL_SHA}
        counts = {"status": "COMPLETE", "completed_cases": 25, "completed_starts": 100, "completed_proposals": 2500000,
                  "retained_states": 100, "final_states": 225, "proposal_types": [2000000, 250000, 125000, 125000], "S105_calls": 0}
        joint.documents.update({"CONTROLS.json": controls, "ANSWERS.json": all_finals, "CASE_RESULTS.json": all_results, "PROGRESS.json": counts})
        joint.result = {"schema": "r106-phase2-joint-result-v1", "status": "COMPLETE", "counters": counts, "controls": controls,
                        "candidate_count": 25, "retained_final_state_count": 225, "resource_status": "PENDING_AGGREGATE_WRAPPER",
                        "recovery_verdict": "NOT_EVALUATED_BEFORE_FREEZE", "truth_access": "PROCEDURAL_SEPARATION_ONLY_NO_TRUTH_FILE_READ_BY_SEARCH"}
        with mock.patch.object(r, "recount_streams", return_value=(r.AZ, r.AZ, 3, [0, 0])):
            reports, count = r.check_joint(joint, challenges, truth, table, execution)
            self.assertEqual(count, 100)
            self.assertEqual(len(reports), 25)
            joint.documents["D024/FINAL_STATES.json"][-1]["nomination"] = "NOT_NOMINATED"
            with self.assertRaises(r.AuditFailure):
                r.check_joint(joint, challenges, truth, table, execution)
            joint.documents["D024/FINAL_STATES.json"][-1]["nomination"] = "NOMINATED_FOR_DEVELOPMENT_REVIEW"
        results = []
        for i, name in ((0, "P00"), (9, "P09")):
            planted = truth[f"D{i:03d}"]
            worker_receipts(baselines, name, 93000 + i)
            state = {field: all_finals[9 * i][field] for field in r.STATE_FIELDS}
            state.update(case=planted["id"], baseline_name=name)
            seed = int.from_bytes(hashlib.sha256(r.PREFIX + b"/baseline/" + name.encode()).digest(), "big")
            supplied = {field: planted[field] for field in ("id", "ciphertext", "B", "L", "s1", "s2")}
            supplied.update(baseline_name=name, seed=seed)
            result = {"schema": "r106-phase2-S105-baseline-v1", "status": "COMPLETE", "S105_calls": 1, "trace_argument": None,
                      "seed": seed, "state": state, "witness": {"forward_ciphertext": planted["ciphertext"], "inverse_plaintext": "A" * 97,
                      "positions": 97, "valid": True}, "solver_return": {"score": .1128, "plaintext": "A" * 97, "A": r.AZ,
                      "c": 3, "offsets": [0, 0], "grid_size": 676}, "solver_sha256": r.S105_SHA}
            baselines.documents.update({name + "/BASELINE_INPUT.json": supplied, name + "/BASELINE_RESULT.json": result})
            results.append(result)
        baselines.documents.update({"RESULTS.json": results, "PROGRESS.json": {"status": "COMPLETE", "completed_baselines": 2, "S105_calls": 2}})
        baselines.result = {"schema": "r106-phase2-baseline-result-v1", "status": "COMPLETE", "S105_calls": 2,
                            "joint_answer_freeze": joint.revision, "joint_manifest_sha256": joint.manifest_sha,
                            "recovery_verdict": "NOT_EVALUATED_BEFORE_BASELINE_FREEZE", "resource_status": "PENDING_AGGREGATE_WRAPPER"}
        actual = r.check_baselines(baselines, joint, list(truth.values()), table, reports, execution)
        self.assertEqual([row["matches"] for row in actual], [97, 97])
        baselines.documents["P09/BASELINE_INPUT.json"]["seed"] += 1
        with self.assertRaises(r.AuditFailure):
            r.check_baselines(baselines, joint, list(truth.values()), table, reports, execution)


if __name__ == "__main__":
    print("ARTIFICIAL_ONLY: registered inputs/results/model reads=0; solver calls=0", flush=True)
    unittest.main(verbosity=2)
