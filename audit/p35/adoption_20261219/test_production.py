#!/usr/bin/env python3
"""PUBLIC ARTIFICIAL SOURCE/INPUT/CLAIM FIXTURES ONLY.

No live API, remote write, Docker, solver, model or real target is used. The
production admission check and external services are explicit mocked seams in
component tests. The only generated batch uses fixed public repeated letters
and a literal public seed. No production override exists on the real CLI.
"""
import base64
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import production as D
import production_contract as C
import workflow_entry as W
from test_admission import FakeReader, MAIN, EVIDENCE, READY, CUSTODY, IMAGE

P, A = C.P, C.A
JOB = {"provider": "github_actions", "repository": A.REPOSITORY, "run_id": "12345",
       "run_attempt": 1, "source_commit": EVIDENCE}
PUBLIC_SEED = bytes.fromhex("2a" * 32)


class Reader(FakeReader):
    def run(self, *args):
        if args == ("rev-parse", "HEAD"):
            return (EVIDENCE + "\n").encode()
        if args == ("status", "--porcelain"):
            return b""
        return super().run(*args)


class Service:
    def __init__(self):
        self.refs, self.objects, self.calls = {}, {}, []
        self.main = MAIN
        self.race = False
        self.run = {"id": 12345, "run_attempt": 1, "head_sha": EVIDENCE, "head_branch": "main",
                    "event": "push", "status": "in_progress", "conclusion": None, "workflow_id": 42,
                    "path": ".github/workflows/p35-production.yml@main",
                    "repository": {"full_name": A.REPOSITORY, "id": 123},
                    "head_repository": {"full_name": A.REPOSITORY}}
        self.jobs = [{"id": 456, "run_id": 12345, "head_sha": EVIDENCE, "name": "P35 production",
                      "status": "in_progress", "conclusion": None}]

    def live_main(self):
        return self.main

    def request(self, method, suffix, body=None, allow_404=False):
        self.calls.append((method, suffix, copy.deepcopy(body)))
        if method == "GET":
            if suffix == "/actions/runs/12345/attempts/1":
                return copy.deepcopy(self.run)
            if suffix == "/actions/runs/12345/attempts/1/jobs?per_page=100&page=1":
                return {"total_count": len(self.jobs), "jobs": copy.deepcopy(self.jobs)}
            if suffix.startswith("/git/ref/"):
                result = self.refs.get(suffix)
                if result is None and not allow_404:
                    raise ValueError("missing artificial reference")
                return result
            return self.objects[suffix]
        sha = hashlib.sha1(P.encode(body)).hexdigest()  # Artificial object identifiers, not a Git implementation.
        if suffix == "/git/blobs":
            self.objects["/git/blobs/" + sha] = {"encoding": "base64", "content": base64.b64encode(body["content"].encode()).decode()}
        elif suffix == "/git/trees":
            self.objects["/git/trees/" + sha] = {"tree": body["tree"], "truncated": False}
        elif suffix == "/git/commits":
            self.objects["/git/commits/" + sha] = {"tree": {"sha": body["tree"]}}
        elif suffix == "/git/refs":
            endpoint = "/git/ref/" + body["ref"].removeprefix("refs/")
            if self.race or endpoint in self.refs:
                raise RuntimeError("artificial create-reference conflict")
            self.refs[endpoint] = {"ref": body["ref"], "object": {"sha": body["sha"], "type": "commit"}}
        else:
            raise AssertionError("unexpected service operation")
        return {"sha": sha}


def resource(budget):
    return {"status": "COMPLETE", "exit_code": 0, "reason": None, "budget": budget,
            "wrapper": "audit/run_bounded_agg.py", "semantics": "aggregate public artificial test",
            "wall_seconds": .1, "cpu_seconds": .1, "aggregate_peak_rss_mb": 1}


class ProductionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.reader, self.client = Reader(), Service()
        self.readiness_ref = {"path": D.READINESS_PATH, "commit": READY, "sha256": "a" * 64}
        self.plan = {"schema": "p35-production-plan-v1", "scope": A.SCOPE, "round": "r999",
                     "workflow": {"path": ".github/workflows/p35-production.yml", "id": 42,
                                  "repository_id": 123, "event": "push", "launch_job": {"id": "production", "name": "P35 production"}},
                     "phases": {}, "custody_commitment_path": "r999/custody_commitment.json",
                     "escrow_receipt_path": "r999/escrow.json"}
        self.environment = {"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": A.REPOSITORY,
                            "GITHUB_SERVER_URL": "https://github.com", "GITHUB_API_URL": "https://api.github.com",
                            "GITHUB_REF": "refs/heads/main", "GITHUB_EVENT_NAME": "push", "GITHUB_RUN_ATTEMPT": "1",
                            "GITHUB_RUN_ID": "12345", "GITHUB_SHA": EVIDENCE, "GITHUB_WORKFLOW_SHA": EVIDENCE,
                            "GITHUB_WORKFLOW_REF": A.REPOSITORY + "/.github/workflows/p35-production.yml@refs/heads/main",
                            "GITHUB_JOB": "production", "GITHUB_REPOSITORY_ID": "123"}
        for phase, limit in zip(C.PHASES, (120, 480, 600, 60, 60, 180, 300)):
            self.plan["phases"][phase] = {"resource_budget": {"max_wall_seconds": limit, "max_cpu_seconds": limit, "max_ram_mb": 2048},
                                           "workers": 1, "retries": 0, "adapter": D.SCRIPT_PATH if phase in {"prepare", "preflight"}
                                           else "audit/p35/adoption_20261219/postfreeze.py",
                                           "receipt_path": "r999/" + phase + "/PHASE_RESULT.json"}
        self.storage = {"schema": "p35-private-storage-arrangement-v1", "provider": "owner_chatgpt_library",
                        "retention_rule": "THROUGH_BOTH_REVIEW_FREEZES_AND_LATER_REVEAL",
                        "private_folder_receipt_sha256": "b" * 64,
                        "custodian": {"kind": "person", "identity": "PUBLIC_ARTIFICIAL_CUSTODIAN", "version": "TEST_ONLY"},
                        "operational_evidence": self.reader.add("public_fixture/storage.txt", b"ARTIFICIAL STORAGE ARRANGEMENT\n")}
        self.plan["custody_storage"] = self.reader.add("public_fixture/storage.json", self.storage)
        self.checked = {"round": "r999", "sources": {"adapter_files": {path: "c" * 64 for path in
                         C.SOURCE_PATHS | {self.plan["workflow"]["path"], "audit/p35/adoption_20261219/postfreeze.py",
                                           "audit/p35/score_recount_20261219/score_recount.py",
                                           "audit/p35/adoption_20261219/w_diagnostic.py"}}}}
        self.plan["evaluation"] = {"schema": "p35-postfreeze-contract-v1",
                                   "paths": {name: "r999/" + name.upper() + ".json" for name in C.EVALUATION_PATHS},
                                   "score_recount_source": {"path": "audit/p35/score_recount_20261219/score_recount.py", "sha256": "c" * 64},
                                   "w_diagnostic_source": {"path": "audit/p35/adoption_20261219/w_diagnostic.py", "sha256": "c" * 64},
                                   "clue_reference": {"path": "public_artificial/POSITIONS.py", "commit": EVIDENCE,
                                                      "sha256": "d" * 64, "format": "python_literal_positions",
                                                      "symbol": "PUBLIC_ARTIFICIAL_POSITIONS", "index_base": 0}}
        # No clue-reference blob exists in FakeReader. Admission must not read it.
        self.seal_plan()
        for target, name in ((A.urllib.request, "urlopen"), (C.urllib.request, "build_opener")):
            mocked = patch.object(target, name, side_effect=AssertionError("LIVE NETWORK FORBIDDEN"))
            mocked.start()
            self.addCleanup(mocked.stop)
        random = patch.object(D.secrets, "token_bytes", side_effect=AssertionError("REAL PLACEMENT SEED FORBIDDEN"))
        random.start()
        self.addCleanup(random.stop)

    def seal_plan(self):
        self.plan_ref = self.reader.add(D.PLAN_PATH, self.plan)
        self.checked["sources"]["adapter_files"][D.PLAN_PATH] = self.plan_ref["sha256"]

    def check_plan(self):
        with patch.object(A, "check_readiness", return_value=self.checked):
            return C.check_plan(self.reader, self.readiness_ref, self.plan_ref)

    def test_fixed_allocations_sum_once_and_overspend_is_rejected(self):
        self.check_plan()
        self.plan["phases"]["prepare"]["resource_budget"]["max_cpu_seconds"] += 1
        self.seal_plan()
        with self.assertRaisesRegex(ValueError, "combined contract"):
            self.check_plan()

    def test_unknown_missing_phase_and_unpinned_adapter_are_rejected(self):
        original = copy.deepcopy(self.plan)
        self.plan["phases"].pop("clue_evaluation")
        self.seal_plan()
        with self.assertRaisesRegex(ValueError, "complete fixed phase"):
            self.check_plan()
        self.plan = original
        self.plan["phases"]["verify"]["adapter"] = "missing.py"
        self.seal_plan()
        with self.assertRaisesRegex(ValueError, "not reviewed/pinned"):
            self.check_plan()

    def test_readiness_denial_precedes_target_read_or_randomness(self):
        with patch.object(D, "checked_context", side_effect=ValueError("adoption missing")), \
                patch.object(P, "safe_path", side_effect=AssertionError("TARGET READ BEFORE ADMISSION")):
            with self.assertRaisesRegex(ValueError, "adoption missing"):
                D.prepare_intent(self.readiness_ref, self.plan_ref, self.root / "control", self.root / "private")
        self.assertFalse((self.root / "control").exists())
        self.assertFalse((self.root / "private").exists())

    def test_clue_metadata_is_validated_without_reading_clue_bytes(self):
        self.check_plan()
        self.plan["evaluation"]["clue_reference"]["symbol"] = "call()"
        self.seal_plan()
        with self.assertRaisesRegex(ValueError, "clue-source metadata"):
            self.check_plan()

    def test_postsolve_qa_transition_is_distinct_from_pretarget_admission(self):
        registration = self.reader.add("r999/PREREGISTRATION.md", b"PUBLIC ARTIFICIAL REGISTRATION", EVIDENCE)
        qa = {"schema": "k4-qa-v2", "mode": "blind", "stage": "gate", "preregistration_path": registration["path"],
              "preregistration_sha256": registration["sha256"], "preregistration_commit": registration["commit"],
              "resource_budget": A.SOLVE_BUDGET, "gate_verdict": "GO"}
        ready = {"registration": registration, "qa": self.reader.add("r999/QA_MANIFEST.json", qa, EVIDENCE),
                 "source_manifest": self.reader.add("public_fixture/sources.json", {}),
                 "reader_roster": self.reader.add("public_fixture/roster.json", {}),
                 "independent_review": self.reader.add("public_fixture/review.json", {})}
        ready_ref = self.reader.add(D.READINESS_PATH, ready, READY)
        current_qa = {**qa, "stage": "frozen"}
        self.reader.files[MAIN, ready["qa"]["path"]] = P.encode(current_qa)
        checked = {**self.checked, "main_checked": READY}
        with patch.object(C, "check_plan", return_value=(checked, self.plan)) as historic, \
                patch.object(A, "check_source_manifest"), patch.object(A, "check_roster"):
            result, _ = C.check_plan_after_solve(self.reader, ready_ref, self.plan_ref)
            self.assertEqual(historic.call_args.args[0].main, READY)
            self.assertEqual(result["main_checked"], MAIN)
            self.assertEqual(result["current_qa_stage"], "frozen")
            self.reader.files[MAIN, ready["qa"]["path"]] = P.encode({**current_qa, "mode": "crib_assisted"})
            with self.assertRaisesRegex(ValueError, "current QA changed"):
                C.check_plan_after_solve(self.reader, ready_ref, self.plan_ref)

    def test_actual_actions_fields_are_cross_checked_with_api(self):
        job, evidence = C.authenticated_job(self.client, self.reader, self.plan, "preflight", self.environment)
        self.assertEqual(job, JOB)
        self.assertEqual(evidence["numeric_job_id"], 456)
        self.client.run["head_sha"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "does not authenticate"):
            C.authenticated_job(self.client, self.reader, self.plan, "preflight", self.environment)

    def test_actions_rerun_fork_ambiguous_job_and_wrong_checkout_refuse(self):
        for key, value in (("GITHUB_RUN_ATTEMPT", "2"), ("GITHUB_REF", "refs/heads/other"),
                           ("GITHUB_WORKFLOW_SHA", "0" * 40), ("GITHUB_REPOSITORY_ID", "456")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                C.authenticated_job(self.client, self.reader, self.plan, "preflight", {**self.environment, key: value})
        self.client.jobs.append({**self.client.jobs[0], "id": 999})
        with self.assertRaisesRegex(ValueError, "uniquely running"):
            C.authenticated_job(self.client, self.reader, self.plan, "preflight", self.environment)

    def test_preparation_claim_uses_actual_create_only_branch_and_conflicts(self):
        claim = C.claim_phase(self.client, self.reader, self.plan, self.plan_ref, self.readiness_ref,
                              "prepare", [], {"provider": "PUBLIC_ARTIFICIAL_WORKSPACE"}, "d" * 64)
        self.assertEqual(claim["claim_ref"], "refs/heads/" + C.PREPARATION_BRANCH)
        self.assertEqual(C.read_claim(self.client, C.PREPARATION_BRANCH, "heads")[1], claim["claim"])
        with self.assertRaisesRegex(ValueError, "already claimed"):
            C.claim_phase(self.client, self.reader, self.plan, self.plan_ref, self.readiness_ref,
                          "prepare", [], {}, "d" * 64)
        self.client = Service()
        self.client.race = True
        with self.assertRaisesRegex(RuntimeError, "conflict"):
            C.claim_phase(self.client, self.reader, self.plan, self.plan_ref, self.readiness_ref,
                          "prepare", [], {}, "d" * 64)

    def test_missing_predecessor_refuses_without_any_remote_write(self):
        with self.assertRaisesRegex(ValueError, "predecessor"):
            C.claim_phase(self.client, self.reader, self.plan, self.plan_ref, self.readiness_ref,
                          "preflight", [], JOB, "d" * 64)
        self.assertFalse([call for call in self.client.calls if call[0] == "POST"])

    def test_predecessor_binds_readiness_actual_claim_and_original_resource_bytes(self):
        claim = C.claim_phase(self.client, self.reader, self.plan, self.plan_ref, self.readiness_ref,
                              "prepare", [], {"provider": "PUBLIC_ARTIFICIAL_WORKSPACE"}, "d" * 64)
        receipt_path = self.plan["phases"]["prepare"]["receipt_path"]
        log = resource(self.plan["phases"]["prepare"]["resource_budget"])
        resource_path = str(Path(receipt_path).with_name("RESOURCES.json"))
        self.reader.add(resource_path, log, MAIN)
        receipt = {"schema": "p35-production-phase-result-v1", "status": "COMPLETE", "phase": "prepare",
                   "plan_ref": self.plan_ref, "readiness_ref": self.readiness_ref, "predecessors": [],
                   "retries": 0, "resources": log, "resource_log_sha256": P.digest(P.encode(log)),
                   "surviving_workers": [], "wrapper_stopped": True, "request_sha256": "d" * 64,
                   "claim_commit": claim["claim_commit"], "claim_sha256": claim["claim_sha256"]}
        reference = self.reader.add(receipt_path, receipt, MAIN)
        self.assertEqual(C.prior_phases(self.client, self.reader, self.plan, self.plan_ref, "preflight", [reference],
                                       readiness_ref=self.readiness_ref), [reference])
        with self.assertRaisesRegex(ValueError, "mismatched predecessor"):
            C.prior_phases(self.client, self.reader, self.plan, self.plan_ref, "preflight", [reference],
                           readiness_ref={**self.readiness_ref, "sha256": "f" * 64})
        self.reader.files[MAIN, resource_path] = P.encode({**log, "cpu_seconds": .2})
        with self.assertRaisesRegex(ValueError, "resource/cleanup"):
            C.prior_phases(self.client, self.reader, self.plan, self.plan_ref, "preflight", [reference],
                           readiness_ref=self.readiness_ref)

    def test_fixed_public_batch_preserves_all_duplicates_and_private_mapping(self):
        identity = {"path": "PUBLIC_ARTIFICIAL_INPUT", "file_sha256": "f" * 64, "normalized_sha256": "e" * 64}
        inputs, private, commitment = D.construct_records("A" * 97, PUBLIC_SEED, identity, "PUBLIC ARTIFICIAL")
        self.assertEqual(len(inputs["challenges"]), 201)
        self.assertEqual(len({row["ciphertext"] for row in inputs["challenges"]}), 1)
        self.assertEqual(sorted(row["null_index"] for row in private["mapping"]), list(range(201)))
        self.assertEqual(sum(row["role"] == "source" for row in private["mapping"]), 1)
        self.assertEqual(commitment["private_custody_sha256"], P.digest(P.encode(private)))
        self.assertEqual(commitment["inputs_sha256"], P.digest(P.encode(inputs)))
        self.assertNotIn("placement_seed_hex", commitment)
        self.assertNotIn("mapping", commitment)

    def test_artificial_preparer_one_fixed_seed_private_permissions_and_no_redraw(self):
        checkout, control, private = self.root / "checkout", self.root / "control", self.root / "private"
        control.mkdir()
        source = checkout / "PUBLIC_ARTIFICIAL.txt"
        source.parent.mkdir()
        raw = b"A" * 97 + b"\n"
        source.write_bytes(raw)
        identity = {"path": source.name, "file_sha256": P.digest(raw), "normalized_sha256": P.digest(b"A" * 97)}
        request = {"private_out": str(private), "readiness_ref": self.readiness_ref}
        with patch.object(D, "ROOT", checkout), patch.object(A, "TARGET_IDENTITY", identity), \
                patch.object(D.secrets, "token_bytes", return_value=PUBLIC_SEED) as random:
            result = D.prepare_worker(request, control, self.reader, self.plan)
            self.assertFalse(result["private_escrow_complete"])
            self.assertTrue(result["commitment_not_yet_merged"])
            self.assertEqual((private / "custody.json").stat().st_mode & 0o777, 0o600)
            self.assertEqual(private.stat().st_mode & 0o777, 0o700)
            with self.assertRaises(ValueError):
                D.prepare_worker(request, control, self.reader, self.plan)
            random.assert_called_once_with(32)

    def test_actual_library_receipt_requires_exact_bytes_readback_file_and_version(self):
        prepared = {"private_custody_sha256": "b" * 64, "private_custody_bytes": 500}
        custody = self.reader.add(self.plan["custody_commitment_path"], {"private_custody_sha256": "b" * 64}, CUSTODY)
        escrow = {"schema": "p35-private-library-escrow-v1", "provider": "owner_chatgpt_library",
                  "storage_arrangement": self.plan["custody_storage"], "private_custody_sha256": "b" * 64,
                  "saved_bytes": 500, "readback_sha256": "b" * 64, "private_save_receipt_sha256": "c" * 64,
                  "file_identity_sha256": "d" * 64, "version_identity_sha256": "e" * 64,
                  "custodian": self.storage["custodian"], "completed_utc": "PUBLIC_ARTIFICIAL_TIME"}
        ref = self.reader.add(self.plan["escrow_receipt_path"], escrow, CUSTODY)
        C.check_escrow(self.reader, self.plan, custody, ref, prepared)
        escrow["readback_sha256"] = "f" * 64
        ref = self.reader.add(self.plan["escrow_receipt_path"], escrow, CUSTODY)
        with self.assertRaisesRegex(ValueError, "saved and verified"):
            C.check_escrow(self.reader, self.plan, custody, ref, prepared)

    def test_device_folder_custody_needs_matching_provider_and_exact_readback(self):
        storage = dict(self.storage, provider="owner_device_folder")
        self.plan["custody_storage"] = self.reader.add("public_fixture/device_storage.json", storage)
        prepared = {"private_custody_sha256": "b" * 64, "private_custody_bytes": 500}
        custody = self.reader.add(self.plan["custody_commitment_path"], {"private_custody_sha256": "b" * 64}, CUSTODY)
        escrow = {"schema": "p35-private-device-escrow-v1", "provider": "owner_device_folder",
                  "storage_arrangement": self.plan["custody_storage"], "private_custody_sha256": "b" * 64,
                  "saved_bytes": 500, "readback_sha256": "b" * 64, "private_save_receipt_sha256": "c" * 64,
                  "file_identity_sha256": "d" * 64, "version_identity_sha256": "e" * 64,
                  "custodian": storage["custodian"], "completed_utc": "PUBLIC_ARTIFICIAL_TIME"}
        ref = self.reader.add(self.plan["escrow_receipt_path"], escrow, CUSTODY)
        C.check_escrow(self.reader, self.plan, custody, ref, prepared)
        for field, value in (("readback_sha256", "f" * 64), ("saved_bytes", 499),
                             ("schema", "p35-private-library-escrow-v1"), ("provider", "owner_chatgpt_library")):
            with self.subTest(field=field):
                bad = dict(escrow, **{field: value})
                ref = self.reader.add(self.plan["escrow_receipt_path"], bad, CUSTODY)
                with self.assertRaises(ValueError):
                    C.check_escrow(self.reader, self.plan, custody, ref, prepared)

    def test_direct_worker_call_requires_actual_bounded_parent(self):
        control = self.root / "control"
        control.mkdir()
        D.write(control / "REQUEST.json", {"schema": "p35-production-request-v1", "phase": "prepare",
                                          "control": str(control), "readiness_ref": self.readiness_ref, "plan_ref": self.plan_ref})
        D.write(control / "PHASE_BUDGET.json", {"resource_budget": self.plan["phases"]["prepare"]["resource_budget"]})
        with patch.object(D, "require_bounded_parent", side_effect=ValueError("not bounded")), \
                patch.object(D, "checked_context", side_effect=AssertionError("GATE AFTER INVALID PARENT")):
            with self.assertRaisesRegex(ValueError, "not bounded"):
                D.phase_worker(control)

    def test_preparation_entry_failure_cannot_be_retried_in_a_fresh_check(self):
        control = self.root / "control"
        control.mkdir()
        D.write(control / "REQUEST.json", {"readiness_ref": self.readiness_ref, "plan_ref": self.plan_ref})
        with patch.object(D, "checked_context", side_effect=ValueError("adoption denied")) as check:
            with self.assertRaisesRegex(ValueError, "adoption denied"):
                D.prepare(control)
            with self.assertRaises(FileExistsError):
                D.prepare(control)
            check.assert_called_once()
        self.assertFalse((control / "prepared").exists())

    def fake_phase_process(self, control, phase, *, cpu_over=False, omit_identity=False):
        budget = self.plan["phases"][phase]["resource_budget"]
        log = resource(budget)
        if cpu_over:
            log["cpu_seconds"] = budget["max_cpu_seconds"] + 1
        D.write(control / "RESOURCES.json", log)
        D.write(control / "WORKER_RESULT.json", {"status": "COMPLETE", "public_artificial": True})
        if not omit_identity:
            D.write(control / "WORKER_STARTED.json", {"pid": 9999999, "pgid": 9999999, "start_ticks": "1"})
        process = Mock()
        process.pid, process.returncode = 9999998, 0
        process.wait.return_value = process.poll.return_value = 0
        return process

    def test_bounded_phase_accounts_cleanup_and_cannot_repeat(self):
        control = self.root / "phase"
        control.mkdir()
        request = {"readiness_ref": self.readiness_ref, "plan_ref": self.plan_ref, "public_artificial": True}
        claim = {"claim_commit": "d" * 40, "claim_sha256": "e" * 64}
        def start(argv, **kwargs):
            self.assertIn(str(D.WRAPPER), argv)
            self.assertEqual(kwargs["env"]["GOMAXPROCS"], "1")
            return self.fake_phase_process(control, "verify")
        with patch.object(D.subprocess, "Popen", side_effect=start) as spawn, \
                patch.object(D.os, "killpg") as kill, patch.object(D, "group_survivors", return_value=[]):
            result = D.bounded_phase("verify", request, self.plan, claim, control, [])
            self.assertEqual(result["status"], "COMPLETE")
            self.assertEqual(result["surviving_workers"], [])
            self.assertEqual(result["resource_log_sha256"], P.file_sha(control / "RESOURCES.json"))
            kill.assert_called_once_with(9999999, D.signal.SIGKILL)
            with self.assertRaises(FileExistsError):
                D.bounded_phase("verify", request, self.plan, claim, control, [])
            spawn.assert_called_once()

    def test_bounded_phase_failure_retains_resources_and_stops_progress(self):
        for name, options in (("over", {"cpu_over": True}), ("missing_identity", {"omit_identity": True})):
            control = self.root / name
            control.mkdir()
            request = {"readiness_ref": self.readiness_ref, "plan_ref": self.plan_ref, "public_artificial": True}
            claim = {"claim_commit": "d" * 40, "claim_sha256": "e" * 64}
            with patch.object(D.subprocess, "Popen", side_effect=lambda *a, **k: self.fake_phase_process(control, "verify", **options)), \
                    patch.object(D.os, "killpg"), patch.object(D, "group_survivors", return_value=[]):
                with self.assertRaisesRegex(ValueError, "phase incomplete"):
                    D.bounded_phase("verify", request, self.plan, claim, control, [])
            retained = P.read(control / "PHASE_RESULT.json")
            self.assertEqual(retained["status"], "INCOMPLETE")
            self.assertTrue(retained["errors"])
            self.assertTrue((control / "RESOURCES.json").is_file())

    def test_missing_start_proof_cannot_skip_wrapper_cleanup(self):
        control = self.root / "missing_worker"
        control.mkdir()
        request = {"readiness_ref": self.readiness_ref, "plan_ref": self.plan_ref, "public_artificial": True}
        claim = {"claim_commit": "d" * 40, "claim_sha256": "e" * 64}
        process = Mock(pid=9999998)
        process.wait.side_effect = [subprocess.TimeoutExpired("PUBLIC_ARTIFICIAL", 1), 0]
        process.poll.side_effect = [None, None, 0]
        wrapper = {"pid": 9999998, "ppid": 1, "pgid": 1, "state": "T", "start_ticks": "1"}
        child = {"pid": 9999997, "ppid": 9999998, "pgid": 9999997, "state": "T", "start_ticks": "2"}
        with patch.object(D.subprocess, "Popen", return_value=process), patch.object(D.os, "kill"), \
                patch.object(D.os, "killpg") as kill_group, patch.object(D, "group_survivors", return_value=[]), \
                patch.object(D, "process_info", side_effect=[wrapper, child]), \
                patch.object(D, "direct_children_of", return_value=[child]):
            with self.assertRaisesRegex(ValueError, "phase incomplete"):
                D.bounded_phase("verify", request, self.plan, claim, control, [])
        process.kill.assert_called_once()
        kill_group.assert_called_once_with(child["pid"], D.signal.SIGKILL)
        retained = P.read(control / "PHASE_RESULT.json")
        self.assertEqual(retained["status"], "INCOMPLETE")
        self.assertTrue(retained["wrapper_stopped"])
        self.assertIsNone(retained["worker_identity"])
        self.assertNotIn("surviving_workers", retained)
        self.assertEqual(retained["wrapper_child_cleanup"]["children"][0]["survivors"], [])

    def test_presession_child_cleanup_never_signals_the_controller_group(self):
        process = Mock(pid=9999998)
        process.poll.return_value = None
        wrapper = {"pid": 9999998, "ppid": 1, "pgid": 50, "state": "T", "start_ticks": "1"}
        child = {"pid": 9999997, "ppid": 9999998, "pgid": 50, "state": "T", "start_ticks": "2"}
        with patch.object(D.os, "kill") as kill, patch.object(D.os, "killpg") as group, \
                patch.object(D, "process_info", side_effect=[wrapper, child, {**child, "state": "Z"}]), \
                patch.object(D, "direct_children_of", return_value=[child]):
            result = D.cleanup_owned_wrapper_children(process)
        group.assert_not_called()
        self.assertIn((child["pid"], D.signal.SIGKILL), [call.args for call in kill.call_args_list])
        self.assertEqual(result["children"][0]["survivors"], [])

    def test_runtime_transfer_has_its_own_deadline_and_no_daemon_accounting_claim(self):
        control = self.root / "runtime"
        control.mkdir()
        process = Mock(pid=9999998, returncode=0)
        process.wait.return_value = process.poll.return_value = 0
        material = {"schema": "PUBLIC_ARTIFICIAL_RUNTIME", "status": "COMPLETE"}
        def spawn(argv, **kwargs):
            self.assertIn("runtime-worker", argv)
            self.assertTrue(kwargs["start_new_session"])
            self.assertEqual(kwargs["env"]["GOMAXPROCS"], "1")
            path = control / "materialization/MATERIALIZATION_RECEIPT.json"
            D.write(path, material)
            D.write(control / "RUNTIME_WORKER_RESULT.json", {"status": "COMPLETE",
                    "materialization_receipt_sha256": P.file_sha(path)})
            return process
        with patch.object(D.subprocess, "Popen", side_effect=spawn), patch.object(D.os, "killpg"), \
                patch.object(D, "group_survivors", return_value=[]), patch.object(D, "materialization_matches"):
            self.assertEqual(D.runtime_prerequisite(self.reader, self.checked, control), material)
        process.wait.assert_called_once_with(timeout=900)
        receipt = P.read(control / "RUNTIME_TRANSFER_DEADLINE.json")
        self.assertEqual(receipt["status"], "COMPLETE")
        self.assertFalse(receipt["process_group_cpu_ram_accounted"])
        self.assertFalse(receipt["docker_daemon_cpu_ram_accounted"])
        self.assertFalse(receipt["solver_started"])

    def test_runtime_timeout_kills_group_and_retains_failed_prerequisite(self):
        control = self.root / "runtime_timeout"
        control.mkdir()
        process = Mock(pid=9999998)
        process.wait.side_effect = [subprocess.TimeoutExpired("PUBLIC_ARTIFICIAL", 900), 0]
        process.poll.return_value = None
        with patch.object(D.subprocess, "Popen", return_value=process), patch.object(D.os, "killpg") as kill, \
                patch.object(D, "group_survivors", return_value=[]), patch.object(A, "claim_once") as claim:
            with self.assertRaisesRegex(ValueError, "runtime prerequisite incomplete"):
                D.runtime_prerequisite(self.reader, self.checked, control)
        kill.assert_called_once_with(9999998, D.signal.SIGKILL)
        claim.assert_not_called()
        receipt = P.read(control / "RUNTIME_TRANSFER_DEADLINE.json")
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertTrue(receipt["docker_image_state_may_be_partial"])
        self.assertEqual(receipt["surviving_client_workers"], [])

    def test_main_entry_dispatches_only_pinned_current_metadata_and_fixed_paths(self):
        self.checked["sources"]["adapter_files"][W.SOURCE_PATH] = P.file_sha(W.__file__)
        predecessor = {"path": "r999/prepare/PHASE_RESULT.json", "commit": CUSTODY, "sha256": "e" * 64}
        doc = {"schema": "p35-main-phase-dispatch-v1", "phase": "preflight", "readiness_ref": self.readiness_ref,
               "plan_ref": self.plan_ref, "predecessors": [predecessor], "parameters": {
                   "custody_ref": {"path": self.plan["custody_commitment_path"], "commit": CUSTODY, "sha256": "d" * 64},
                   "escrow_ref": {"path": self.plan["escrow_receipt_path"], "commit": CUSTODY, "sha256": "f" * 64},
                   "prepared_path": "r999/prepared"}}
        raw = P.encode(doc)
        self.reader.add(W.EXECUTION_PATH, raw, MAIN)
        with patch.object(D, "checked_context", return_value=(self.client, self.reader, self.checked, self.plan)), \
                patch.object(C, "authenticated_job", return_value=(JOB, {})), \
                patch.object(D, "launch", return_value={"status": "SOLVE_COMPLETE_UNVERIFIED"}) as launch:
            result = W.dispatch(raw, self.root)
            self.assertEqual(result["status"], "SOLVE_COMPLETE_UNVERIFIED")
            self.assertEqual(launch.call_args.args[-2], str(self.root / "p35-model/lm6.bin"))
            self.assertEqual(launch.call_args.args[-1], self.root / "p35-production-preflight")
            self.reader.files[MAIN, W.EXECUTION_PATH] = b"{}\n"
            with self.assertRaisesRegex(ValueError, "current-main record"):
                W.dispatch(raw, self.root)
            launch.assert_called_once()

    def test_main_entry_refuses_preparation_arbitrary_commands_and_cross_round_paths(self):
        with patch.object(D, "checked_context", side_effect=AssertionError("SHOULD_NOT_ADMIT")):
            for doc in ({"schema": "p35-main-phase-dispatch-v1", "phase": "prepare"},
                        {"schema": "p35-main-phase-dispatch-v1", "command": "PUBLIC_ARTIFICIAL_COMMAND"}):
                with self.assertRaises(ValueError):
                    W.dispatch(P.encode(doc), self.root)
        with self.assertRaisesRegex(ValueError, "adopted round"):
            W.round_path(self.plan, "r998/PUBLIC_ARTIFICIAL.json")
        with self.assertRaises(ValueError):
            W.round_path(self.plan, "r999/../PUBLIC_ARTIFICIAL.json")

    def stage(self):
        control = self.root / "control"
        control.mkdir()
        stage, output, model = control / "stage", control / "solver_output", self.root / "dummy_model"
        for directory in (stage / "source", stage / "monitor/audit", stage / "inputs", output):
            directory.mkdir(parents=True)
        model.write_bytes(b"PUBLIC ARTIFICIAL MODEL STAND-IN; NEVER READ BY A SOLVER")
        wrapper = stage / "monitor/audit/run_bounded_agg.py"
        wrapper.write_bytes(b"PUBLIC ARTIFICIAL MONITOR STAND-IN; NEVER EXECUTED")
        source = stage / "source/public_artificial.py"
        source.write_bytes(b"PUBLIC ARTIFICIAL SOURCE STAND-IN")
        D.write(stage / "inputs/challenges.json", {"public_artificial": True})
        D.write(stage / "inputs/resources.json", {"resource_budget": A.SOLVE_BUDGET})
        D.write(stage / "STAGING_RECEIPT.json", {"public_artificial": True})
        data = {"stage": str(stage), "output": str(output), "model": str(model),
                "inputs_sha256": P.file_sha(stage / "inputs/challenges.json"),
                "staging_receipt_sha256": P.file_sha(stage / "STAGING_RECEIPT.json")}
        checked = {"runtime": {"image_id": IMAGE}, "sources": {"solver_files": {"public_artificial.py": P.file_sha(source)}}}
        request = {"readiness_ref": self.readiness_ref, "plan_ref": self.plan_ref,
                   "custody_ref": {"path": "public_artificial/custody.json", "commit": CUSTODY, "sha256": "d" * 64},
                   "escrow_ref": {"path": "public_artificial/escrow.json", "commit": CUSTODY, "sha256": "e" * 64}}
        return control, stage, output, model, wrapper, data, checked, request

    def dispatch_patches(self, model, wrapper, start_exit=0):
        mocks = [patch.object(P, "MODEL_SHA", P.file_sha(model)), patch.object(P, "WRAPPER_SHA", P.file_sha(wrapper)),
                 patch.object(C, "authenticated_job", return_value=(JOB, {"public_artificial": True})),
                 patch.object(A, "claim_once", return_value={"claim_commit": "d" * 40}),
                 patch.object(D, "container_state", side_effect=[{"Status": "created"}, {"Status": "running", "StartedAt": "2026-12-19T00:00:00Z"}]),
                 patch.object(D.subprocess, "run", side_effect=[subprocess.CompletedProcess([], 0, "a" * 64 + "\n", ""),
                                                               subprocess.CompletedProcess([], start_exit, "PUBLIC_ARTIFICIAL\n", "")])]
        return mocks

    def test_claim_precedes_one_actual_dispatch_and_no_solver_subprocess_claim(self):
        control, stage, output, model, wrapper, data, checked, request = self.stage()
        handles = [mock.start() for mock in self.dispatch_patches(model, wrapper)]
        # Every patch is stopped even when an assertion fails.
        self.addCleanup(patch.stopall)
        result = D.dispatch_once(self.client, self.reader, checked, request, self.plan, JOB, data, control)
        self.assertEqual(result["status"], "STARTED")
        self.assertTrue(result["bounded_container_started"])
        self.assertFalse(result["solver_subprocess_start_separately_observed"])
        commands = [call.args[0] for call in handles[-1].call_args_list]
        self.assertEqual([command[1] for command in commands], ["create", "start"])
        self.assertEqual(commands[0][-2:], ["--procs", "4"])
        self.assertNotIn("--only", commands[0])
        self.assertTrue((control / "PRESTART_CLAIM.json").is_file())
        self.assertTrue((control / "DISPATCH_INTENT.json").is_file())

    def test_failed_start_is_not_repeated_and_retains_failure(self):
        control, stage, output, model, wrapper, data, checked, request = self.stage()
        handles = [mock.start() for mock in self.dispatch_patches(model, wrapper, start_exit=1)]
        self.addCleanup(patch.stopall)
        with self.assertRaisesRegex(ValueError, "dispatch incomplete"):
            D.dispatch_once(self.client, self.reader, checked, request, self.plan, JOB, data, control)
        self.assertEqual(handles[-1].call_count, 2)
        self.assertEqual(P.read(control / "DISPATCH_RESULT.json")["status"], "INCOMPLETE")

    def test_observer_cannot_restart_and_cleanup_runs_when_logs_fail(self):
        control, stage, output, model, wrapper, data, checked, request = self.stage()
        data["dispatch"] = {"status": "STARTED", "container_name": "PUBLIC_ARTIFICIAL_CONTAINER"}
        preflight = {"result": data}
        D.write(control / "PHASE_RESULT.json", {"public_artificial": True})
        D.write(output / "resources.json", resource(A.SOLVE_BUDGET))
        (output / "run").mkdir()
        for name in ("features.jsonl", "features.log", "answers.json", "solver_log.txt"):
            (output / "run" / name).write_bytes(b"PUBLIC ARTIFICIAL OUTPUT; NOT A CANDIDATE")
        def command(argv, **kwargs):
            self.assertNotIn(argv[1], {"start", "run", "create"})
            if argv[1] == "logs":
                raise subprocess.TimeoutExpired(argv, 15)
            return subprocess.CompletedProcess(argv, 0, "0\n", "")
        with patch.object(D.subprocess, "run", side_effect=command), \
                patch.object(D, "container_state", return_value={"Status": "exited"}), \
                patch.object(D.L, "heartbeat", return_value=None), \
                patch.object(D, "cleanup_container", return_value={"exit_code": 0}) as cleanup:
            result = D.observe_solver(preflight, request, checked, JOB, control)
        cleanup.assert_called_once_with("PUBLIC_ARTIFICIAL_CONTAINER")
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertFalse(result["known_letter_evaluation_started"])
        self.assertTrue((control / "LAUNCH_RECEIPT.json").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
