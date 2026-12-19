#!/usr/bin/env python3
"""PUBLIC ARTIFICIAL FIXTURES ONLY: no model, solver, target, real claims or network.

FakeReader and FakeGithub are explicit transport seams. All evidence, identities,
source bytes, commits and approvals are invented in memory for tests, never saved
as a production adoption record. Source-pin constants are patched only while a
temporary all-artificial 22-file tree is exercised; there is no production pin
override argument. The fixed repeated-letter input is not a shuffle experiment.
"""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission as A

REG, QA, EVIDENCE, REVIEW, READY, CUSTODY, MAIN = (character * 40 for character in "123456f")
IMAGE = "sha256:" + "a" * 64
BASE = "python@sha256:" + "b" * 64
IDENTITY = {"kind": "model", "identity": "PUBLIC_ARTIFICIAL_BUILDER", "version": "TEST_ONLY"}
INPUTS = {"menu": A.P.MENU, "challenges": [{"id": f"X{i:03d}", "ciphertext": "A" * 97} for i in range(201)]}
RAW_INPUTS = A.P.encode(INPUTS)


class FakeReader:
    def __init__(self):
        self.main = MAIN
        self.files = {}
        self.order = {value: i for i, value in enumerate((REG, QA, EVIDENCE, REVIEW, READY, CUSTODY, MAIN))}
        self.hold = False

    def ancestor(self, older, newer):
        if older not in self.order or newer not in self.order or self.order[older] > self.order[newer]:
            raise ValueError("not a merged ancestor")

    def read_at(self, commit, path):
        return self.files[(commit, path)]

    def run(self, *args):
        if args != ("ls-tree", "--name-only", self.main, "--", "audit/SEARCH_HOLD.md"):
            raise AssertionError("unexpected fake Git command")
        return b"audit/SEARCH_HOLD.md\n" if self.hold else b""

    def add(self, path, value, commit=EVIDENCE):
        raw = value if isinstance(value, bytes) else A.P.encode(value)
        self.files[commit, path] = self.files[self.main, path] = raw
        return {"path": path, "commit": commit, "sha256": A.P.digest(raw)}


class FakeGithub:
    def __init__(self):
        self.main = MAIN
        self.refs = {}
        self.calls = []
        self.race = False
        self.change_after_objects = False

    def live_main(self):
        return self.main

    def request(self, method, suffix, body=None, allow_404=False):
        self.calls.append((method, suffix, body))
        if method == "GET":
            ref = self.refs.get(suffix)
            if ref is None and not allow_404:
                raise ValueError("missing fake reference")
            return ref
        if suffix == "/git/refs":
            key = "/git/ref/" + body["ref"].removeprefix("refs/")
            if self.race or key in self.refs:
                raise RuntimeError("fake create-reference conflict")
            self.refs[key] = {"ref": body["ref"], "object": {"sha": body["sha"], "type": "commit"}}
            return self.refs[key]
        if suffix in {"/git/blobs", "/git/trees", "/git/commits"}:
            if suffix == "/git/commits" and self.change_after_objects:
                self.main = "e" * 40
            return {"sha": {"/git/blobs": "7", "/git/trees": "8", "/git/commits": "9"}[suffix] * 40}
        raise AssertionError("unexpected fake HTTP operation")


class Fixture:
    def __init__(self, root):
        self.root = root
        self.reader = FakeReader()
        add = self.reader.add
        pins = {}
        for i in range(21):
            path = f"public_artificial_source/file{i:02d}.txt"
            raw = f"PUBLIC ARTIFICIAL SOURCE {i}\n".encode()
            add(path, raw)
            pins[path] = A.P.digest(raw)
        protocol = "".join(f"{value}  {path}\n" for path, value in pins.items()).encode()
        add("audit/p33/PROTOCOL.sha256", protocol)
        self.protocol_sha = A.P.digest(protocol)
        pins["audit/p33/PROTOCOL.sha256"] = self.protocol_sha
        self.paths_sha = A.P.digest(("\n".join(sorted(pins)) + "\n").encode())
        adapters = {}
        for path in (A.ADMISSION_PATH, "audit/p35/launcher/launch.py",
                     "audit/p35/draft_implementation/p35_pipeline.py",
                     "audit/p35/draft_implementation/p35_reference.py",
                     "audit/p35/score_recount_20261219/score_recount.py"):
            raw = b"# PUBLIC ARTIFICIAL SOURCE; NEVER EXECUTED\n"
            local = root / path
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes(raw)
            add(path, raw)
            adapters[path] = A.P.digest(raw)
        self.source = {"schema": "p35-adopted-source-manifest-v1", "solver_files": pins,
                       "adapter_files": adapters, "target_identity": A.TARGET_IDENTITY}
        source_ref = add("public_fixture/source.json", self.source)
        registration = add("r999/PREREGISTRATION.md", b"PUBLIC ARTIFICIAL TEST REGISTRATION ONLY\n", REG)
        gate = {"schema": "p35-existing-gates-v1", **{key: True for key in A.GATE_FIELDS},
                "evidence": [add("public_fixture/historical.txt", b"PUBLIC ARTIFICIAL TEST EVIDENCE\n")]}
        gate_ref = add("public_fixture/gates.json", gate)
        self.qa = {"schema": "k4-qa-v2", "mode": "blind", "stage": "preregistered",
                   "preregistration_path": registration["path"], "preregistration_commit": registration["commit"],
                   "preregistration_sha256": registration["sha256"], "resource_budget": A.SOLVE_BUDGET,
                   "gate_verdict": "GO", "solver_inputs": ["public_fixture/placeholder_free_input_contract.json"],
                   "hypothesis": "Public artificial hypothesis for code checks only.",
                   "not_excluded": "This artificial fixture excludes no real hypothesis.",
                   "synthetic_gate_path": gate_ref["path"]}
        qa_ref = add("r999/QA_MANIFEST.json", self.qa, QA)
        self.accesses, self.roster = [], {"schema": "p35-reader-roster-v1", "builder": IDENTITY, "reviewers": []}
        for i in range(2):
            identity = {"kind": "model", "identity": f"PUBLIC_ARTIFICIAL_READER_{i}", "version": "TEST_ONLY"}
            reader_id = f"PUBLIC_READER_{i}"
            access = {"schema": "p35-reader-access-v1", "reader_id": reader_id, "identity": identity,
                      "context_mode": "fresh_no_history", "tools_attached": [],
                      **{key: False for key in A.ACCESS_DENIALS},
                      "provider_or_delivery_mechanism": "PUBLIC_ARTIFICIAL_TRANSPORT",
                      "delivery_configuration_sha256": "c" * 64,
                      "prior_exposure_disclosure": "Invented artificial test identity, not an actual reader.",
                      "operational_evidence": add(f"public_fixture/operational{i}.txt", b"ARTIFICIAL ONLY\n")}
            self.accesses.append(access)
            self.roster["reviewers"].append({"reader_id": reader_id, "identity": identity,
                                             "independence_basis": "Artificial distinct identities for tests only.",
                                             "access_receipt": add(f"public_fixture/access{i}.json", access)})
        roster_ref = add("public_fixture/roster.json", self.roster)
        self.smoke = {"schema": "p35-single-public-fixture-replay-v1", "status": "COMPLETE", "fixture_id": "C0051",
                      "target_executed": False, "truth_or_seed_read": False, "worker_count": 4,
                      "image": {"id": IMAGE}, "boundary": {"all_ok": True, "python": "3.11.18", "numpy": "2.2.6"},
                      "image_build": {"base_repository_digest_used_in_from": BASE},
                      "staging": {"model_sha256": A.P.MODEL_SHA, "source_protocol_sha256": self.protocol_sha,
                                  "source_path_list_sha256": self.paths_sha}}
        smoke_ref = add("public_fixture/smoke.json", self.smoke)
        self.faults = {"all_ok": True, "cases": {name: {"all_ok": True, "surviving_group_members": []}
                                                    for name in ("wall", "cpu", "memory")}}
        fault_ref = add("public_fixture/faults.json", self.faults)
        preservation = {"schema": "p35-preserved-runtime-attestation-v1",
                        "status": "READY_FOR_INDEPENDENT_ADOPTION_REVIEW", "image_id": IMAGE,
                        "archive_sha256": "d" * 64, "archive_bytes": 123, "base": BASE, "complete_public_replay": True,
                        "target_executed": False, "public_replay_fixture": "C0051",
                        "public_replay_receipt_sha256": smoke_ref["sha256"]}
        material = {"schema": "p35-runtime-storage-v1", "image_id": IMAGE, "archive_sha256": "d" * 64,
                    "archive_bytes": 123, "artifact_id": 123, "artifact_sha256": "e" * 64,
                    "artifact_member": "public_artificial/runtime_image.tar.gz",
                    "locator": "PUBLIC_ARTIFICIAL_ARCHIVE_LOCATOR", "preservation_attestation":
                    add("public_fixture/preserved.json", preservation)}
        material_ref = add("public_fixture/storage.json", material)
        self.ready = {"schema": A.SCHEMA, "state": "ADOPTED", "round": "r999", "authority": "D-8",
                      "builder": IDENTITY, "registration": registration, "qa": qa_ref, "gate_docket": gate_ref,
                      "source_manifest": source_ref, "reader_roster": roster_ref,
                      "runtime": {"image_id": IMAGE, "base_repository_digest": BASE, "python_version": "3.11.18",
                                  "numpy_version": "2.2.6", "model_sha256": A.P.MODEL_SHA, "workers": 4,
                                  "smoke_evidence": smoke_ref, "fault_probe_evidence": fault_ref,
                                  "image_materialization_evidence": material_ref}}
        self.review = {"schema": "p35-adoption-review-v1", "verdict": "APPROVE_SCOPED_ADOPTION",
                       "reviewer": {"kind": "person", "identity": "PUBLIC_ARTIFICIAL_REVIEWER", "version": "TEST_ONLY"},
                       "scope_and_amendment_disposition": "Invented assertion solely to test source/schema checks."}
        self.seal()
        self.custody = {"schema": "p35-adopted-custody-commitment-v1", "scope": A.SCOPE,
                        "null_seed_sha256": A.P.digest(A.P.SEED), "placement_seed_sha256": "a" * 64,
                        "private_custody_sha256": "b" * 64, "inputs_sha256": A.P.digest(RAW_INPUTS),
                        "n": 201, "reveal_after": "WHOLE_TEXT_AND_LAG_BLOCKS_MERGED"}
        self.custody_ref = add("public_fixture/custody.json", self.custody, CUSTODY)
        self.job = {"provider": "github_actions", "repository": A.REPOSITORY, "run_id": "999999",
                    "run_attempt": 1, "source_commit": EVIDENCE}

    def seal(self, update_review=True):
        core = {key: value for key, value in self.ready.items() if key != "independent_review"}
        if update_review:
            self.review["reviewed_readiness_core_sha256"] = A.P.digest(A.P.encode(core))
        self.ready["independent_review"] = self.reader.add("public_fixture/review.json", self.review, REVIEW)
        self.ready_ref = self.reader.add("public_fixture/readiness.json", self.ready, READY)


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.f = Fixture(Path(self.tmp.name))
        for field, value in (("ROOT", self.f.root),):
            p = patch.object(A, field, value)
            p.start()
            self.addCleanup(p.stop)
        for field, value in (("PROTOCOL_SHA", self.f.protocol_sha), ("PATHS_SHA", self.f.paths_sha)):
            p = patch.object(A.P, field, value)
            p.start()
            self.addCleanup(p.stop)
        # Any accidental real API request fails this suite before networking.
        p = patch.object(A.urllib.request, "urlopen", side_effect=AssertionError("NETWORK FORBIDDEN IN TESTS"))
        p.start()
        self.addCleanup(p.stop)

    def check(self):
        return A.check_readiness(self.f.reader, self.f.ready_ref)

    def claim(self, client=None):
        return A.claim_once(client or FakeGithub(), self.f.reader, self.f.ready_ref, self.f.custody_ref,
                            RAW_INPUTS, self.f.job)

    def test_public_artificial_readiness_is_component_only(self):
        report = self.check()
        self.assertEqual(report["status"], "PASS")
        self.assertFalse(report["target_prepared"])
        self.assertFalse(report["solver_started"])
        self.assertFalse(report["production_workflow_complete"])

    def test_hash_unmerged_and_current_main_mutations_fail(self):
        ref = self.f.ready_ref
        with self.assertRaises(ValueError):
            A.merged_blob(self.f.reader, {**ref, "sha256": "0" * 64})
        with self.assertRaises(ValueError):
            A.merged_blob(self.f.reader, {**ref, "commit": "0" * 40})
        self.f.reader.files[MAIN, ref["path"]] = b"REVOKED\n"
        with self.assertRaisesRegex(ValueError, "current main"):
            self.check()

    def test_active_hold_and_draft_state_fail(self):
        self.f.reader.hold = True
        with self.assertRaisesRegex(ValueError, "hold"):
            self.check()
        self.f.reader.hold = False
        self.f.ready["state"] = "DRAFT"
        self.f.seal()
        with self.assertRaisesRegex(ValueError, "adopted"):
            self.check()

    def test_changed_core_requires_fresh_scoped_review(self):
        self.f.ready["builder"] = {**IDENTITY, "version": "OTHER_TEST_VERSION"}
        self.f.seal(update_review=False)
        # Earlier builder/roster mismatch or exact-core mismatch both fail closed.
        with self.assertRaises(ValueError):
            self.check()
        self.f.ready["builder"] = IDENTITY
        self.f.review["reviewed_readiness_core_sha256"] = "0" * 64
        self.f.seal(update_review=False)
        with self.assertRaisesRegex(ValueError, "exact adopted core"):
            self.check()

    def test_same_builder_cannot_supply_adoption_review(self):
        self.f.review["reviewer"] = IDENTITY
        self.f.seal()
        with self.assertRaisesRegex(ValueError, "own independent"):
            self.check()

    def test_missing_or_expanded_scientific_gate_rejected(self):
        gate = A.merged_json(self.f.reader, self.f.ready["gate_docket"])
        gate[next(iter(A.GATE_FIELDS))] = False
        self.f.ready["gate_docket"] = self.f.reader.add("public_fixture/gates.json", gate)
        self.f.seal()
        with self.assertRaisesRegex(ValueError, "entry conditions"):
            self.check()

    def test_restricted_access_and_distinct_reader_identities(self):
        self.f.accesses[0]["browser_or_network_tools"] = True
        self.f.roster["reviewers"][0]["access_receipt"] = self.f.reader.add("public_fixture/access0.json", self.f.accesses[0])
        with self.assertRaisesRegex(ValueError, "not restricted"):
            A.check_roster(self.f.reader, self.f.roster)
        self.f.accesses[0]["browser_or_network_tools"] = False
        self.f.roster["reviewers"][0]["access_receipt"] = self.f.reader.add("public_fixture/access0.json", self.f.accesses[0])
        identity = self.f.roster["reviewers"][0]["identity"]
        self.f.roster["reviewers"][1]["identity"] = identity
        self.f.accesses[1]["identity"] = identity
        self.f.roster["reviewers"][1]["access_receipt"] = self.f.reader.add("public_fixture/access1.json", self.f.accesses[1])
        with self.assertRaisesRegex(ValueError, "same-model"):
            A.check_roster(self.f.reader, self.f.roster)

    def test_placeholders_paths_and_duplicate_json_are_rejected(self):
        for value in ("", " TODO ", "unassigned", None):
            with self.assertRaises(ValueError):
                A.identifier(value)
        for path in ("/etc/passwd", "../x", "a//b", "a/./b", "a/", "a:b", "a\\b", "a\nb"):
            with self.assertRaises(ValueError):
                A.relative_path(path)
        with self.assertRaises(ValueError):
            A.P.parse(b'{"same": 1, "same": 2}')
        with self.assertRaises(ValueError):
            A.P.parse(b'{"number": NaN}')

    def test_changed_local_source_and_22_file_allowlist_fail(self):
        path = self.f.root / A.ADMISSION_PATH
        path.write_text("ALTERED TEST SOURCE\n")
        with self.assertRaisesRegex(ValueError, "local adapter"):
            self.check()
        path.write_bytes(b"# PUBLIC ARTIFICIAL SOURCE; NEVER EXECUTED\n")
        self.f.source["solver_files"].pop("public_artificial_source/file00.txt")
        self.f.ready["source_manifest"] = self.f.reader.add("public_fixture/source.json", self.f.source)
        self.f.seal()
        with self.assertRaisesRegex(ValueError, "allowlist/content"):
            self.check()

    def test_qa_link_budget_and_commit_order_fail(self):
        self.f.qa["resource_budget"] = {**A.SOLVE_BUDGET, "max_cpu_seconds": 21601}
        self.f.ready["qa"] = self.f.reader.add("r999/QA_MANIFEST.json", self.f.qa, QA)
        self.f.seal()
        with self.assertRaisesRegex(ValueError, "budget"):
            self.check()
        self.f.qa["resource_budget"] = A.SOLVE_BUDGET
        self.f.ready["qa"] = self.f.reader.add("r999/QA_MANIFEST.json", self.f.qa, REG)
        self.f.seal()
        with self.assertRaisesRegex(ValueError, "earlier registration"):
            self.check()

    def test_runtime_image_and_resource_survivor_fail(self):
        self.f.ready["runtime"]["image_id"] = "sha256:" + "0" * 64
        self.f.seal()
        with self.assertRaisesRegex(ValueError, "completed public smoke"):
            self.check()
        self.f.ready["runtime"]["image_id"] = IMAGE
        self.f.faults["cases"]["memory"]["surviving_group_members"] = [123]
        self.f.ready["runtime"]["fault_probe_evidence"] = self.f.reader.add("public_fixture/faults.json", self.f.faults)
        self.f.seal()
        with self.assertRaisesRegex(ValueError, "cleanup"):
            self.check()

    def test_hash_only_custody_keeps_duplicates_and_rejects_private_fields(self):
        value = A.check_custody(self.f.reader, self.f.custody_ref, RAW_INPUTS)
        self.assertEqual(value["n"], 201)
        self.f.custody["target_id"] = "X000"
        self.f.custody_ref = self.f.reader.add("public_fixture/custody.json", self.f.custody, CUSTODY)
        with self.assertRaisesRegex(ValueError, "private material"):
            A.check_custody(self.f.reader, self.f.custody_ref, RAW_INPUTS)

    def test_wrong_input_hash_id_and_multiset_fail(self):
        with self.assertRaisesRegex(ValueError, "input hash"):
            A.check_custody(self.f.reader, self.f.custody_ref, RAW_INPUTS + b"\n")
        for field, value in (("id", "X001"), ("ciphertext", "B" + "A" * 96)):
            doc = copy.deepcopy(INPUTS)
            doc["challenges"][0][field] = value
            raw = A.P.encode(doc)
            custody = {**self.f.custody, "inputs_sha256": A.P.digest(raw)}
            ref = self.f.reader.add("public_fixture/custody.json", custody, CUSTODY)
            with self.assertRaises(ValueError):
                A.check_custody(self.f.reader, ref, raw)

    def test_remote_claim_is_create_only_global_and_not_execution(self):
        client = FakeGithub()
        result = self.claim(client)
        self.assertTrue(result["claim_published"])
        self.assertFalse(result["solver_started"])
        self.assertFalse(result["execution_chronology_proven"])
        self.assertEqual(result["claim_ref"], "refs/tags/" + A.ATTEMPT_TAG)
        self.assertEqual([suffix for method, suffix, _ in client.calls if method == "POST"],
                         ["/git/blobs", "/git/trees", "/git/commits", "/git/refs"])
        claim = json.loads(next(body["content"] for method, suffix, body in client.calls if suffix == "/git/blobs"))
        self.assertEqual(claim["inputs_sha256"], A.P.digest(RAW_INPUTS))
        self.assertNotIn("ciphertext", json.dumps(claim))
        with self.assertRaisesRegex(ValueError, "sole attempt"):
            self.claim(client)

    def test_claim_race_or_moving_main_never_succeeds(self):
        client = FakeGithub()
        client.race = True
        with self.assertRaisesRegex(RuntimeError, "conflict"):
            self.claim(client)
        client = FakeGithub()
        client.change_after_objects = True
        with self.assertRaisesRegex(ValueError, "atomic attempt"):
            self.claim(client)
        self.assertFalse(client.refs)

    def test_claim_requires_later_custody_and_first_actions_attempt(self):
        self.f.custody_ref = self.f.reader.add("public_fixture/custody.json", self.f.custody, READY)
        with self.assertRaisesRegex(ValueError, "after readiness"):
            self.claim()
        self.f.custody_ref = self.f.reader.add("public_fixture/custody.json", self.f.custody, CUSTODY)
        for attempt in (2, True, "1"):
            self.f.job["run_attempt"] = attempt
            with self.assertRaisesRegex(ValueError, "first GitHub"):
                self.claim()

    def test_cli_exclusive_report_and_no_network_on_existing_report(self):
        report = self.f.root / "report.json"
        report.write_bytes(b"existing report\n")
        args = ["admission.py", "--readiness-path", "public_fixture/readiness.json", "--readiness-commit", READY,
                "--readiness-sha256", self.f.ready_ref["sha256"], "--report", str(report)]
        with patch.object(sys, "argv", args), self.assertRaisesRegex(ValueError, "overwrite"):
            A.main()
        self.assertEqual(report.read_bytes(), b"existing report\n")
        report.unlink()
        report.symlink_to(self.f.root / "does_not_exist")
        with patch.object(sys, "argv", args), self.assertRaisesRegex(ValueError, "overwrite"):
            A.main()

    def test_cli_writes_failure_without_launching_or_claiming(self):
        report = self.f.root / "failure_report.json"
        args = ["admission.py", "--readiness-path", "public_fixture/readiness.json", "--readiness-commit", READY,
                "--readiness-sha256", "0" * 64, "--report", str(report)]
        client = FakeGithub()
        with patch.object(sys, "argv", args), patch.object(A, "Github", return_value=client), \
                patch.object(A.P, "GitReader", return_value=self.f.reader):
            self.assertEqual(A.main(), 1)
        value = A.P.parse(report.read_bytes())
        self.assertEqual(value["status"], "FAIL")
        self.assertFalse(value["solver_started"])
        self.assertFalse(client.calls)


if __name__ == "__main__":
    unittest.main(verbosity=2)
