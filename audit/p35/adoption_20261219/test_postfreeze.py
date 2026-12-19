#!/usr/bin/env python3
"""Artificial source tests only; do not execute before the common bounded QA.

No real target/model/features/answers/custody/clues are opened. All candidate
scores, reader judgments, Git objects and published-position stand-ins below
are fabricated test data. No solver or score-recount subprocess is invoked.
"""
import copy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import postfreeze as F

P, R, A = F.P, F.R, F.A


def artificial_menu():
    text = "A" * 97
    base = {"alphabet": "AZ", "mode": "VIG", "keyword": "AAAA"}
    claims = {
        "D1": {"family": "D1", **base},
        "D1W": {"family": "D1", **base, "alphabet": "WORD", "alphabet_word": "AB"},
        "D1O": {"family": "D1", **base, "omit_index": 47, "plaintext_full": "A" * 98},
        "D2": {"family": "D2", "widths": [7, 9], "clockwise": True},
        "D3": {"family": "D3", **base, "widths": [7, 9], "clockwise": False},
        "D4": {"family": "D4", **base, "route_widths": [7], "route_clockwise": True},
        "D4O": {"family": "D4", **base, "route_widths": [7], "route_clockwise": False,
                "omit_index": 96, "plaintext_full": "A" * 98},
        "O3": {"family": "O3", "alphabet": "AZ", "mode": "VIG", "lag": 24, "primer": "A" * 24},
    }
    inputs = {"menu": P.MENU, "challenges": [{"id": f"X{i:03d}", "ciphertext": text} for i in range(201)]}
    features = []
    for i in range(201):
        candidates = {name: {"family": claim["family"], "plaintext": text, "claim": copy.deepcopy(claim), "score": -8.0}
                      for name, claim in claims.items()}
        candidates["O3"]["lm6"] = 10.0 if i == 0 else -3.0
        features.append({"id": f"X{i:03d}", "cands": candidates, "secs": {name: .01 for name in R.FEATURE_NAMES}})
    cal = {"omit_penalty": {"D1": 1., "D4": 1.}, "o3_max_lag_fraction": .4, "nested": [], "nest_eps": 0.,
           "feature": {"O3": "lm6"}, "null": {name: {"mean": -10., "sd": 1.} for name in R.SIMPLER},
           "null_shuffled": {name: {"mean": -10., "sd": 1.} for name in R.SIMPLER}, "z_min": 0., "margin": 1.}
    answers = {"schema": "p33-answers-v1", "solver": "p33-solver-v2", "c_star": .5,
               "answers": [R.classifier_reference(row, cal) for row in features]}
    return inputs, features, answers, cal


def roster():
    return {"schema": "p35-reader-roster-v1",
            "builder": {"kind": "model", "identity": "ARTIFICIAL_BUILDER", "version": "TEST_ONLY"},
            "reviewers": [{"reader_id": name, "identity": {"kind": "model", "identity": name, "version": "TEST_ONLY"},
                           "independence_basis": "Artificial test data, not an actual independent review", "access_receipt": {}}
                          for name in ("ARTIFICIAL_R1", "ARTIFICIAL_R2")]}


def initial_case(cid, fixed_roster):
    return {"id": cid, "reviews": [{"reader_id": person["reader_id"], "identity": person["identity"],
             "prior_exposure": "Only this fabricated all-A test fixture", "target_recognized": False, "access_breach": False,
             "verdict": "PASS", "reason": "Artificial control; not a real readability judgment",
             "segmentation": " ".join("A" * 97), "unexplained_positions": []} for person in fixed_roster["reviewers"]]}


class FakeGit:
    """In-memory objects only; no filesystem, Git, network or actual commits."""
    main = "f" * 40

    def __init__(self):
        self.data, self.read_calls = {}, []
        self.order = [ch * 40 for ch in "123456f"]

    def ancestor(self, old, new):
        R.require(old in self.order and new in self.order and self.order.index(old) <= self.order.index(new), "wrong fake chronology")

    def read_at(self, revision, path):
        self.read_calls.append((revision, path))
        return self.data[revision, path]

    def absent_in_history(self, path, through):
        R.require(not any(p == path and self.order.index(revision) <= self.order.index(through)
                          for revision, p in self.data), "fake reveal already published")

    def add(self, revision, path, value, raw=False):
        content = value if raw else P.encode(value)
        self.data[revision, path] = content
        return {"commit": revision, "path": path, "sha256": P.digest(content)}


def artificial_reviews(verified):
    reader, fixed_roster = FakeGit(), roster()
    roster_raw, verified_raw = P.encode(fixed_roster), P.encode(verified)
    paths = {key: "r999/" + key + ".json" for key in ("whole_text_packet", "whole_text_reviews", "lag_block_packet", "lag_block_reviews", "custody_reveal")}
    plan = {"evaluation": {"paths": paths}}
    freeze_ref = {"commit": "1" * 40, "path": "r999/OUTPUT_FREEZE.json", "sha256": "0" * 64}
    first_packet = F.whole_packet(verified, roster_raw)
    packet_ref = reader.add("2" * 40, paths["whole_text_packet"], first_packet)
    whole = {"schema": "p35-adopted-readability-reviews-v1", "scope": A.SCOPE, "phase": "WHOLE_TEXT",
             "instructions_sha256": P.digest(F.INITIAL_INSTRUCTIONS.encode()), "roster_sha256": P.digest(roster_raw),
             "primary_record_sha256": P.digest(verified_raw), "packet_ref": packet_ref,
             "records": [initial_case(cid, fixed_roster) for cid in sorted(F.IDS)]}
    whole_ref = reader.add("3" * 40, paths["whole_text_reviews"], whole)
    second_packet = F.lag_packet(verified, roster_raw, whole_ref, whole)
    lag_packet_ref = reader.add("4" * 40, paths["lag_block_packet"], second_packet)
    blocks = {"schema": "p35-adopted-readability-reviews-v1", "scope": A.SCOPE, "phase": "LAG_BLOCKS",
              "instructions_sha256": P.digest(F.BLOCK_INSTRUCTIONS.encode()), "roster_sha256": P.digest(roster_raw),
              "primary_record_sha256": P.digest(verified_raw), "packet_ref": lag_packet_ref, "whole_text_reviews_ref": whole_ref,
              "records": copy.deepcopy(whole["records"])}
    spans = [[i, min(i + 24, 97)] for i in range(0, 97, 24)]
    for row in blocks["records"]:
        for review in row["reviews"]:
            review["lag_blocks"] = spans
            review["unexplained_counts"] = [0] * len(spans)
    blocks_ref = reader.add("5" * 40, paths["lag_block_reviews"], blocks)
    parameters = {"output_freeze_ref": freeze_ref, "whole_text_reviews_ref": whole_ref, "lag_block_reviews_ref": blocks_ref}
    blobs = {"verified": verified_raw, "review_roster": roster_raw}
    return reader, plan, parameters, blobs, fixed_roster, blocks


class PostfreezeArtificialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs, cls.features, cls.answers, cls.cal = artificial_menu()
        cls.verified = F.verify_records(cls.inputs, cls.features, cls.answers, cls.cal)

    def test_complete_menu_and_exact_o3_selection(self):
        self.assertEqual(self.verified["total_witnesses"], 1608)
        self.assertEqual(len(self.verified["auxiliary_witnesses"]), 1407)
        self.assertEqual(self.verified["primaries"][0]["candidate"], self.features[0]["cands"]["O3"])
        features, answers = copy.deepcopy(self.features), copy.deepcopy(self.answers)
        features[0]["cands"]["D1"]["score"] = 1000.
        answers["answers"][0] = R.classifier_reference(features[0], self.cal)
        result = F.verify_records(self.inputs, features, answers, self.cal)
        self.assertEqual(result["primaries"][0]["candidate"], self.features[0]["cands"]["O3"])
        self.assertEqual(result["primaries"][0]["label"], "D1")

    def test_missing_duplicate_cpu_and_witness_errors(self):
        with self.assertRaises(ValueError):
            F.verify_records(self.inputs, self.features[:-1], self.answers, self.cal)
        duplicate = self.features[:-1] + [self.features[0]]
        with self.assertRaises(ValueError):
            F.verify_records(self.inputs, duplicate, self.answers, self.cal)
        features, answers = copy.deepcopy(self.features), copy.deepcopy(self.answers)
        features[0]["secs"]["O3"] = 300.
        with self.assertRaises(ValueError):
            F.verify_records(self.inputs, features, answers, self.cal)
        features[0]["secs"]["O3"] = .01
        features[0]["cands"]["O3"]["plaintext"] = "A" * 96 + "B"
        answers["answers"][0] = R.classifier_reference(features[0], self.cal)
        with self.assertRaises(ValueError):
            F.verify_records(self.inputs, features, answers, self.cal)

    def test_packet_contains_raw_text_and_no_scores_keys_or_lag(self):
        packet = F.whole_packet(self.verified, P.encode(roster()))
        self.assertEqual(len(packet["records"]), 201)
        self.assertTrue(all(set(row) == {"id", "plaintext"} and row["plaintext"] == "A" * 97 for row in packet["records"]))
        self.assertNotIn("source_id", packet)

    def test_reader_identity_and_no_text_repair(self):
        r = roster()
        case = initial_case("X000", r)
        F.reviewer_rows(case, r)
        F.check_segmentation(case["reviews"][0], "A" * 97)
        case["reviews"][0]["segmentation"] = "A" * 96
        with self.assertRaises(ValueError):
            F.check_segmentation(case["reviews"][0], "A" * 97)
        case["reviews"][0]["identity"] = {"kind": "model", "identity": "OTHER", "version": "TEST_ONLY"}
        with self.assertRaises(ValueError):
            F.reviewer_rows(case, r)

    def test_ordered_reviews_include_last_partial_block(self):
        reader, plan, parameters, blobs, r, blocks = artificial_reviews(self.verified)
        _, _, outcomes = F.all_reviews(reader, plan, parameters, self.verified, blobs, r)
        self.assertTrue(all(row["whole_text_and_blocks_pass"] for row in outcomes.values()))
        blocks["records"][0]["reviews"][0]["lag_blocks"] = [[0, 24], [24, 48], [48, 72], [72, 96]]
        parameters["lag_block_reviews_ref"] = reader.add("5" * 40, plan["evaluation"]["paths"]["lag_block_reviews"], blocks)
        with self.assertRaises(ValueError):
            F.all_reviews(reader, plan, parameters, self.verified, blobs, r)

    def test_block_failure_or_recognition_cannot_be_positive(self):
        reader, plan, parameters, blobs, r, blocks = artificial_reviews(self.verified)
        blocks["records"][0]["reviews"][0]["unexplained_counts"][-1] = 1
        parameters["lag_block_reviews_ref"] = reader.add("5" * 40, plan["evaluation"]["paths"]["lag_block_reviews"], blocks)
        with self.assertRaises(ValueError):
            F.all_reviews(reader, plan, parameters, self.verified, blobs, r)
        blocks["records"][0]["reviews"][0]["unexplained_counts"][-1] = 0
        # F5: recognising Kryptos content is disclosed and reported but does not invalidate the review.
        blocks["records"][0]["reviews"][0]["target_recognized"] = True
        parameters["lag_block_reviews_ref"] = reader.add("5" * 40, plan["evaluation"]["paths"]["lag_block_reviews"], blocks)
        _, _, outcomes = F.all_reviews(reader, plan, parameters, self.verified, blobs, r)
        self.assertTrue(outcomes["X000"]["whole_text_and_blocks_pass"])
        self.assertTrue(outcomes["X000"]["target_recognized"])
        report = F.blind_result(self.verified, "X000", outcomes, {})
        self.assertTrue(report["review_access_clean"])
        self.assertTrue(report["source_recognized_by_a_reader"])
        # An actual access breach still invalidates.
        blocks["records"][0]["reviews"][0]["access_breach"] = True
        parameters["lag_block_reviews_ref"] = reader.add("5" * 40, plan["evaluation"]["paths"]["lag_block_reviews"], blocks)
        _, _, outcomes = F.all_reviews(reader, plan, parameters, self.verified, blobs, r)
        self.assertFalse(outcomes["X000"]["whole_text_and_blocks_pass"])
        report = F.blind_result(self.verified, "X000", outcomes, {})
        self.assertEqual(report["disposition"], "INVALID_REVIEW_ACCESS")
        self.assertFalse(report["candidate_for_independent_verification"])

    def test_saved_score_all_nulls_and_ge_ties(self):
        outcomes = {cid: {"whole_text_and_blocks_pass": True, "access_breach": False, "target_recognized": False} for cid in F.IDS}
        result = F.blind_result(self.verified, "X000", outcomes, {})
        self.assertEqual(result["p_score"], 1 / 201)
        altered = copy.deepcopy(self.verified)
        altered["primaries"][1]["candidate"]["lm6"] = 10.
        altered["primaries"][1]["label"] = "ABSTAIN"
        result = F.blind_result(altered, "X000", outcomes, {})
        self.assertEqual(result["p_score"], 2 / 201)
        self.assertEqual(result["score_tail_count_ge"], 1)
        self.assertEqual(result["score_rank_strict"], 1)
        self.assertEqual(len(result["null_records"]), 200)

    def test_reconstruction_binds_map_seed_and_identity(self):
        from production import construct_records
        text, seed = "A" * 97, bytes.fromhex("a5" * 32)
        identity = {"path": "ARTIFICIAL_ONLY.txt", "file_sha256": P.digest(text.encode()), "normalized_sha256": P.digest(text.encode())}
        ready = {"commit": "1" * 40, "path": "artificial_ready.json", "sha256": "0" * 64}
        provenance = {"source_commit_checked": "2" * 40, "readiness_ref": ready}
        inputs, private, commitment = construct_records(text, seed, identity, provenance)
        source_id = F.reconstruct_custody(inputs, private, commitment, identity, ready)
        self.assertEqual(next(row["id"] for row in private["mapping"] if row["role"] == "source"), source_id)
        changed = copy.deepcopy(private)
        changed["mapping"][0]["permutation"][0], changed["mapping"][0]["permutation"][1] = changed["mapping"][0]["permutation"][1], changed["mapping"][0]["permutation"][0]
        with self.assertRaises(ValueError):
            F.reconstruct_custody(inputs, changed, commitment, identity, ready)

    def test_premature_reveal_refused_before_read(self):
        reader = FakeGit()
        reveal = {"commit": "5" * 40, "path": "r999/reveal.json", "sha256": "0" * 64}
        parameters = {"lag_block_reviews_ref": dict(reveal, path="r999/blocks.json"), "custody_reveal_ref": reveal}
        plan = {"evaluation": {"paths": {"custody_reveal": "r999/reveal.json"}}}
        with self.assertRaises(ValueError):
            F.reveal_source(reader, plan, parameters, {}, b"{}", {}, {})
        self.assertEqual(reader.read_calls, [])

    def test_f2_adopted_instructions_carry_the_respelling_rule(self):
        packet = F.whole_packet(self.verified, P.encode(roster()))
        self.assertIn("no letter is changed", packet["instructions"])
        self.assertTrue(packet["instructions"].startswith(P.INITIAL_INSTRUCTIONS))
        self.assertNotEqual(packet["instructions_sha256"], P.digest(P.INITIAL_INSTRUCTIONS.encode()))

    def test_f1_w_is_reported_and_never_decides(self):
        outcomes = {cid: {"whole_text_and_blocks_pass": True, "access_breach": False, "target_recognized": False} for cid in F.IDS}
        rows = {cid: {"lag": 24, "blocks": [-1.5], "min_block": -1.5, "whole": -1.5, "pass": False} for cid in F.IDS}
        without = F.blind_result(self.verified, "X000", outcomes, {})
        with_w = F.blind_result(self.verified, "X000", outcomes, {}, {"rows": rows})
        self.assertFalse(without["w_diagnostic_available"])
        self.assertTrue(with_w["w_reader_disagreement"])
        self.assertFalse(with_w["w_decides_outcome"])
        for key in ("disposition", "p_score", "classifier_and_score_signal", "whole_text_and_blocks_pass"):
            self.assertEqual(with_w[key], without[key])

    def test_f4_rejected_configuration_and_owner_flag(self):
        good = {"classifier_and_score_signal": True, "whole_text_and_blocks_pass": True, "review_access_clean": True}
        self.assertEqual(F.clue_disposition(good, 24), ("CANDIDATE_FOR_INDEPENDENT_VERIFICATION", True, False))
        self.assertEqual(F.clue_disposition(good, 23), ("REJECTED_CONFIGURATION", False, True))
        self.assertEqual(F.clue_disposition(good, 20), ("REJECTED_CONFIGURATION", False, True))
        self.assertEqual(F.clue_disposition(good, 19), ("REJECTED_CONFIGURATION", False, False))
        self.assertEqual(F.clue_disposition({**good, "whole_text_and_blocks_pass": False}, 24),
                         ("NO_SIGNAL_WITH_THIS_SEARCH", False, False))
        self.assertEqual(F.clue_disposition({**good, "review_access_clean": False}, 24), ("INVALID_REVIEW_ACCESS", False, False))
        with self.assertRaises(ValueError):
            F.clue_disposition(good, 25)

    def test_literal_reference_standin_no_module_execution(self):
        reader = FakeGit()
        raw = b'TOY_POSITIONS = {1: "AAAAAAAAAAAAAAAAAAAAAAAA"}\nraise RuntimeError("MUST_NOT_EXECUTE")\n'
        ref = reader.add("6" * 40, "artificial_positions.py", raw, raw=True)
        metadata = {**ref, "format": "python_literal_positions", "symbol": "TOY_POSITIONS", "index_base": 1}
        positions = F.load_published_positions(reader, metadata)
        self.assertEqual(positions, [(i, "A") for i in range(24)])
        bad = dict(metadata, sha256="0" * 64)
        with self.assertRaises(ValueError):
            F.load_published_positions(reader, bad)

    def test_artificial_verification_to_freeze_binds_every_original_role(self):
        # All files, commits, claim, model marker and auditor output in this
        # joined adapter check are fabricated. The real auditor is never run.
        reader = FakeGit()
        ready_ref = reader.add("1" * 40, "r999/READY.json", {"artificial": True})
        plan_ref = reader.add("1" * 40, "r999/PLAN.json", {"artificial": True})
        prep_ref = reader.add("2" * 40, "r999/prepare/PHASE_RESULT.json", {"artificial": True})
        fixed_roster = roster()
        roster_raw = P.encode(fixed_roster)
        roster_ref = reader.add("1" * 40, "r999/ROSTER.json", roster_raw, raw=True)
        raw_inputs, raw_cal = P.encode(self.inputs), P.encode(self.cal)
        raw_features = b"".join(P.encode(row).replace(b"\n", b"") + b"\n" for row in self.features)
        cal_sha = P.digest(raw_cal)
        reader.add("1" * 40, "audit/p33/solver/CAL.json", raw_cal, raw=True)
        answers = {**copy.deepcopy(self.answers), "challenges_sha256": P.digest(raw_inputs),
                   "features_sha256": P.digest(raw_features), "cal_sha256": cal_sha, "protocol_sha256": P.PROTOCOL_SHA}
        commitment = {"schema": "ARTIFICIAL_CUSTODY_STANDIN", "inputs_sha256": P.digest(raw_inputs),
                      "private_custody_sha256": "0" * 64}
        custody_ref = reader.add("2" * 40, "r999/CUSTODY.json", commitment)
        job = {"provider": "github_actions", "repository": "ARTIFICIAL/ONLY", "run_id": "1",
               "run_attempt": 1, "source_commit": "1" * 40}
        image_id = "sha256:" + "9" * 64
        claim_commit = "a" * 40
        claim = {"schema": "p35-attempt-claim-v1", "round": "r999", "job": job,
                 "readiness_ref": ready_ref, "custody_ref": custody_ref, "inputs_sha256": P.digest(raw_inputs),
                 "image_id": image_id, "retry_allowed": False}
        claim_hash = P.digest(P.encode(claim))
        dispatch = {"schema": "p35-production-dispatch-v1", "status": "STARTED", "job": job,
                    "image_id": image_id, "claim_commit": claim_commit, "bounded_container_started": True, "retries": 0}
        preflight = {"schema": "p35-production-phase-result-v1", "phase": "preflight", "status": "COMPLETE",
                     "readiness_ref": ready_ref, "plan_ref": plan_ref,
                     "result": {"status": "COMPLETE", "phase": "preflight", "dispatch": dispatch,
                                "bounded_container_started": True, "image_id": image_id, "inputs_sha256": P.digest(raw_inputs)}}
        preflight_ref = reader.add("3" * 40, "r999/preflight/PHASE_RESULT.json", preflight)
        resources = {"status": "COMPLETE", "exit_code": 0, "reason": None, "budget": P.BUDGET,
                     "wall_seconds": 1., "cpu_seconds": 1., "aggregate_peak_rss_mb": 1.,
                     "wrapper": "audit/run_bounded_agg.py", "semantics": "ARTIFICIAL aggregate fixture"}
        launch = {"schema": "p35-production-launch-v1", "status": "SOLVE_COMPLETE_UNVERIFIED", "job": job,
                  "readiness_ref": ready_ref, "plan_ref": plan_ref, "custody_ref": custody_ref,
                  "dispatch": dispatch, "preflight_receipt_sha256": preflight_ref["sha256"], "image_id": image_id,
                  "retries": 0, "solver_resources": resources, "cleanup": {"exit_code": 0}, "container_log_exit_code": 0}
        launch_ref = reader.add("4" * 40, "r999/LAUNCH.json", launch)
        stdout_ref = reader.add("4" * 40, "r999/container.stdout.txt", b"ARTIFICIAL STDOUT\n", raw=True)
        stderr_ref = reader.add("4" * 40, "r999/container.stderr.txt", b"ARTIFICIAL STDERR\n", raw=True)
        with tempfile.TemporaryDirectory(prefix="p35-artificial-postfreeze-") as temporary:
            root = Path(temporary)
            inputs_path, model_path = root / "inputs.json", root / "artificial_model.bin"
            inputs_path.write_bytes(raw_inputs)
            model_path.write_bytes(b"ARTIFICIAL MODEL MARKER; NEVER LOADED")
            output, control = root / "solver_output", root / "verify_control"
            (output / "run").mkdir(parents=True)
            control.mkdir()
            (output / "resources.json").write_bytes(P.encode(resources))
            for name, raw in {"features.jsonl": raw_features, "answers.json": P.encode(answers),
                              "features.log": b"ARTIFICIAL FEATURE LOG\n", "solver_log.txt": b"ARTIFICIAL SOLVER LOG\n"}.items():
                (output / "run" / name).write_bytes(raw)
            auditor_path = "audit/p35/score_recount_20261219/score_recount.py"
            auditor = root / auditor_path
            auditor.parent.mkdir(parents=True)
            auditor.write_bytes(b'raise RuntimeError("ARTIFICIAL SOURCE MUST NEVER EXECUTE")\n')
            w_script = root / F.W_SOURCE
            w_script.parent.mkdir(parents=True)
            w_script.write_bytes(b'raise RuntimeError("ARTIFICIAL W SOURCE MUST NEVER EXECUTE")\n')
            plan = {"round": "r999", "phases": {"preflight": {"receipt_path": preflight_ref["path"]}},
                    "evaluation": {"paths": {"output_freeze": "r999/OUTPUT_FREEZE.json", "verified": "r999/frozen/VERIFIED.json",
                                              "score_recount": "r999/frozen/LM6_RECOUNT.json"},
                                   "score_recount_source": {"path": auditor_path, "sha256": P.file_sha(auditor)},
                                   "w_diagnostic_source": {"path": F.W_SOURCE, "sha256": P.file_sha(w_script)}}}
            checked = {"readiness_ref": ready_ref, "runtime": {"image_id": image_id},
                       "sources": {"adapter_files": {auditor_path: P.file_sha(auditor), F.W_SOURCE: P.file_sha(w_script)}}}
            parameters = {"inputs_path": str(inputs_path), "solver_output": str(output), "model_path": str(model_path),
                          "launch_receipt_ref": launch_ref, "launch_stdout_ref": stdout_ref, "launch_stderr_ref": stderr_ref,
                          "custody_ref": custody_ref}
            request = {"readiness_ref": ready_ref, "plan_ref": plan_ref, "predecessors": [prep_ref, preflight_ref]}
            auditor_calls, w_calls = [], []

            def fake_recount(command, **kwargs):
                if command[2] == str(w_script):
                    self.assertEqual(command[command.index("--model") + 1], str(model_path))
                    w_calls.append(command)
                    rows = {f"X{i:03d}": {"lag": 24, "blocks": [-1.0] * 4, "min_block": -1.0, "whole": -1.0, "pass": i == 0}
                            for i in range(201)}
                    report = {"schema": "p35-w-diagnostic-v1", "rule_id": F.W_RULE_ID, "status": "PASS", "diagnostic_only": True,
                              "test_fixture": "ARTIFICIAL MOCK; NO MODEL OR W SOURCE EXECUTED",
                              "input": {"sha256": P.digest(raw_features)}, "rows": rows, "errors": []}
                    with Path(command[command.index("--report") + 1]).open("xb") as stream:
                        stream.write(P.encode(report))
                    return F.subprocess.CompletedProcess(command, 0)
                self.assertEqual(command[2], str(auditor))
                self.assertEqual(command[command.index("--model") + 1], str(model_path))
                self.assertEqual(command[-2:], ["--expected-count", "201"])
                auditor_calls.append(command)
                report = {"status": "PASS", "rule_id": "p35-independent-lm6-recount-v1-20261219",
                          "test_fixture": "ARTIFICIAL MOCK; NO MODEL OR AUDITOR EXECUTED", "saved_scores_preserved": True,
                          "rows_reordered": False, "counts": {key: 201 for key in
                          ("expected_rows", "physical_rows", "unique_ids", "validated_candidates", "scores_within_bound")},
                          "production_model_pin": {"sha256": P.MODEL_SHA}, "input": {"sha256": P.digest(raw_features)}, "errors": []}
                report["counts"].update(failed_rows=0, skipped_rows=0)
                with Path(command[command.index("--report") + 1]).open("xb") as stream:
                    stream.write(P.encode(report))
                return F.subprocess.CompletedProcess(command, 0)

            def fake_custody(git, ref, raw):
                self.assertIs(git, reader)
                self.assertEqual(ref, custody_ref)
                self.assertEqual(raw, raw_inputs)
                return copy.deepcopy(commitment)

            with mock.patch.object(F, "ROOT", root), mock.patch.object(P, "CAL_SHA", cal_sha), \
                    mock.patch.object(F.C, "read_claim", return_value=(claim_commit, claim, claim_hash)) as read_claim, \
                    mock.patch.object(A, "check_custody", side_effect=fake_custody), \
                    mock.patch.object(F, "checked_roster", return_value=(fixed_roster, roster_raw, roster_ref)), \
                    mock.patch.object(F.subprocess, "run", side_effect=fake_recount):
                result = F.verification_phase(parameters, control, object(), reader, checked, plan, request)
                self.assertEqual(len(auditor_calls), 1)
                self.assertEqual(len(w_calls), 1)
                self.assertEqual(result["witnesses"], 1608)
                self.assertEqual(set(result["files_to_freeze"]) | set(result["merged_files_to_freeze"]), F.FREEZE_ROLES)
                verify_ref = reader.add("5" * 40, "r999/verify/PHASE_RESULT.json",
                                        {"phase": "verify", "status": "COMPLETE", "result": result})
                later_request = {**request, "predecessors": [prep_ref, preflight_ref, verify_ref]}
                frozen = {"schema": "p35-adopted-output-freeze-v1", "scope": A.SCOPE,
                          "readiness_ref": ready_ref, "plan_ref": plan_ref, "source_protocol_sha256": P.PROTOCOL_SHA, "files": {}}
                for role in sorted(F.FREEZE_ROLES):
                    if role in result["files_to_freeze"]:
                        raw = Path(result["files_to_freeze"][role]["local_path"]).read_bytes()
                    else:
                        original = result["merged_files_to_freeze"][role]
                        raw = reader.read_at(original["commit"], original["path"])
                    path = plan["evaluation"]["paths"].get(role, "r999/frozen/" + role + ".json")
                    ref = reader.add("6" * 40, path, raw, raw=True)
                    frozen["files"][role] = {"path": path, "sha256": ref["sha256"]}
                freeze_ref = reader.add("6" * 40, plan["evaluation"]["paths"]["output_freeze"], frozen)
                _, blobs, verified, returned_roster = F.load_freeze(reader, checked, plan, later_request, freeze_ref)
                self.assertEqual(verified["total_witnesses"], 1608)
                self.assertEqual(returned_roster, fixed_roster)
                # Each replacement is itself correctly hashed by its new fake
                # output manifest; the earlier verification receipt must reject it.
                for role in ("verified", "w_diagnostic", "solver_log", "features_log", "resources", "custody_commitment",
                             "prestart_claim", "container_stdout", "container_stderr"):
                    with self.subTest(replaced_role=role):
                        altered = copy.deepcopy(frozen)
                        path = altered["files"][role]["path"]
                        replacement = blobs[role] + b"\nARTIFICIAL SUBSTITUTION\n"
                        reader.add("6" * 40, path, replacement, raw=True)
                        altered["files"][role]["sha256"] = P.digest(replacement)
                        bad_ref = reader.add("6" * 40, freeze_ref["path"], altered)
                        with self.assertRaisesRegex(ValueError, "verification|bounded verification"):
                            F.load_freeze(reader, checked, plan, later_request, bad_ref)
                        reader.add("6" * 40, path, blobs[role], raw=True)
                reader.add("6" * 40, freeze_ref["path"], frozen)
                # Divergent preflight hash or dispatch cannot reach the auditor.
                for field, value in (("preflight_receipt_sha256", "0" * 64),
                                     ("dispatch", {**dispatch, "claim_commit": "b" * 40})):
                    with self.subTest(changed_launch_field=field):
                        changed = {**launch, field: value}
                        bad_parameters = {**parameters, "launch_receipt_ref": reader.add("4" * 40, launch_ref["path"], changed)}
                        with self.assertRaisesRegex(ValueError, "preflight"):
                            F.verification_phase(bad_parameters, control, object(), reader, checked, plan, request)
                reader.add("4" * 40, launch_ref["path"], launch)
                read_claim.return_value = ("b" * 40, claim, claim_hash)
                with self.assertRaisesRegex(ValueError, "sole durable pre-start claim"):
                    F.verification_phase(parameters, control, object(), reader, checked, plan, request)
                self.assertEqual(len(auditor_calls), 1)


if __name__ == "__main__":
    print("ARTIFICIAL_ONLY_SOURCE_TESTS: no actual target/model/feature/truth/clue reads; no solver/recount invocation", flush=True)
    unittest.main(verbosity=2)
