#!/usr/bin/env python3
"""PUBLIC ARTIFICIAL FIXTURES ONLY: no real model, build, Git/API or target.

Every binary/archive, API identity, cache entry and success record is fabricated
test data. Production constants are patched only inside these isolated tests;
the actual CLI has no alternate model, digest, cache key or repository option.
"""
import copy
import io
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_readiness as M

SOURCE = "a" * 40
MODEL = b"PUBLIC ARTIFICIAL MODEL MARKER; NOT A LANGUAGE MODEL\n"


class Service:
    def __init__(self):
        self.calls, self.claim_present, self.artifacts = [], False, {}
        self.run = {"id": 500, "run_attempt": 1, "head_sha": SOURCE, "head_branch": "main", "event": "push",
                    "status": "in_progress", "conclusion": None, "path": M.WORKFLOW, "workflow_id": 42,
                    "repository": {"full_name": M.REPOSITORY, "id": 7}, "head_repository": {"full_name": M.REPOSITORY}}
        self.history = [copy.deepcopy(self.run)]
        self.jobs = [{"id": 101, "name": M.JOBS["producer"], "run_id": 500, "head_sha": SOURCE,
                      "status": "in_progress", "conclusion": None},
                     {"id": 102, "name": M.JOBS["restorer"], "run_id": 500, "head_sha": SOURCE,
                      "status": "queued", "conclusion": None}]
        self.cache = {"id": 12, "key": M.CACHE_KEY, "ref": "refs/heads/main", "version": "PUBLIC_ARTIFICIAL_VERSION",
                      "size_in_bytes": 100, "created_at": "PUBLIC_ARTIFICIAL_TIME"}

    def get(self, suffix, allow_404=False):
        self.calls.append(suffix)
        if suffix == "/actions/runs/500/attempts/1":
            return copy.deepcopy(self.run)
        if "/attempts/1/jobs?" in suffix:
            return {"total_count": len(self.jobs), "jobs": copy.deepcopy(self.jobs)}
        if "/workflows/42/runs?" in suffix:
            return {"total_count": len(self.history), "workflow_runs": copy.deepcopy(self.history)}
        if suffix.startswith("/git/ref/"):
            return {"PUBLIC_ARTIFICIAL_CLAIM": True} if self.claim_present else None
        if suffix.startswith("/actions/caches?"):
            return {"total_count": 1, "actions_caches": [copy.deepcopy(self.cache)]}
        if suffix.startswith("/actions/artifacts/"):
            return copy.deepcopy(self.artifacts[int(suffix.rsplit("/", 1)[-1])])
        raise AssertionError("unexpected artificial API route")


def environment(role="producer"):
    return {"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": M.REPOSITORY, "GITHUB_EVENT_NAME": "push",
            "GITHUB_REF": "refs/heads/main", "GITHUB_RUN_ATTEMPT": "1", "GITHUB_RUN_ID": "500",
            "GITHUB_SERVER_URL": "https://github.com", "GITHUB_API_URL": "https://api.github.com",
            "GITHUB_WORKFLOW_REF": M.REPOSITORY + "/" + M.WORKFLOW + "@refs/heads/main",
            "GITHUB_WORKFLOW_SHA": SOURCE, "GITHUB_SHA": SOURCE, "GITHUB_JOB": role,
            "GITHUB_REPOSITORY_ID": "7", "RUNNER_ENVIRONMENT": "github-hosted", "RUNNER_OS": "Linux", "RUNNER_ARCH": "X64"}


def resources(role):
    return {"status": "COMPLETE", "exit_code": 0, "reason": None, "budget": M.BUDGETS[role],
            "wrapper": "audit/run_bounded_agg.py", "semantics": "PUBLIC ARTIFICIAL aggregate fixture",
            "wall_seconds": .1, "cpu_seconds": .1, "aggregate_peak_rss_mb": 1}


def zip_bytes(files):
    destination = io.BytesIO()
    with zipfile.ZipFile(destination, "w") as archive:
        for name, raw in files.items():
            archive.writestr(name, raw)
    return destination.getvalue()


def artifact_meta(ident, name, raw):
    return {"id": ident, "name": name, "expired": False, "digest": "sha256:" + M.digest(raw), "size_in_bytes": len(raw),
            "workflow_run": {"id": 500, "head_sha": SOURCE, "head_branch": "main", "repository_id": 7, "head_repository_id": 7}}


class ModelReadinessArtificialTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="p35-model-readiness-artificial-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.client = Service()
        self.network = patch.object(M.urllib.request, "build_opener", side_effect=AssertionError("LIVE NETWORK FORBIDDEN"))
        self.network.start()
        self.addCleanup(self.network.stop)
        self.commands = patch.object(M.subprocess, "run", side_effect=AssertionError("REAL SUBPROCESS FORBIDDEN"))
        self.commands.start()
        self.addCleanup(self.commands.stop)

    def test_actual_first_main_job_is_cross_checked_against_api(self):
        identity = M.authenticate(self.client, "producer", SOURCE, environment())
        self.assertEqual(identity["job_id"], 101)
        self.assertEqual(identity["workflow_id"], 42)
        self.client.run["head_sha"] = "b" * 40
        with self.assertRaisesRegex(ValueError, "authenticate"):
            M.authenticate(self.client, "producer", SOURCE, environment())

    def test_rerun_prior_main_run_fork_and_existing_custody_are_rejected(self):
        for key, value in (("GITHUB_RUN_ATTEMPT", "2"), ("GITHUB_REF", "refs/heads/feature"),
                           ("RUNNER_ENVIRONMENT", "self-hosted"), ("GITHUB_WORKFLOW_SHA", "b" * 40)):
            with self.subTest(field=key), self.assertRaises(ValueError):
                M.authenticate(self.client, "producer", SOURCE, {**environment(), key: value})
        self.client.history.append({**self.client.run, "id": 400})
        with self.assertRaisesRegex(ValueError, "already spent"):
            M.authenticate(self.client, "producer", SOURCE, environment())
        self.client.history = [self.client.run]
        self.client.claim_present = True
        with self.assertRaisesRegex(ValueError, "custody/solve"):
            M.authenticate(self.client, "producer", SOURCE, environment())

    def test_fresh_restorer_needs_distinct_successful_producer_job(self):
        self.client.jobs[1].update(status="in_progress")
        with self.assertRaisesRegex(ValueError, "distinct producer"):
            M.authenticate(self.client, "restorer", SOURCE, environment("restorer"))
        self.client.jobs[0].update(status="completed", conclusion="success")
        identity = M.authenticate(self.client, "restorer", SOURCE, environment("restorer"))
        self.assertEqual(identity["producer_job_id"], 101)
        self.assertEqual(identity["job_id"], 102)

    def test_metadata_pagination_cannot_hide_or_duplicate_rows(self):
        class Broken:
            def get(self, route):
                return {"total_count": 2, "rows": [{"id": 1}, {"id": 1}]}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            M.paged(Broken(), "PUBLIC_ARTIFICIAL_ROUTE", "rows")

    def test_json_schema_rejects_duplicate_keys_and_nonfinite_values(self):
        for raw in (b'{"a": 1, "a": 2}', b'{"a": NaN}', b'{"a": Infinity}', b'{"a": 1e309}'):
            with self.assertRaises(ValueError):
                M.parse(raw)

    def test_exact_model_marker_and_symlink_refusal(self):
        model = self.root / "lm6.bin"
        model.write_bytes(MODEL)
        with patch.object(M, "MODEL_BYTES", len(MODEL)), patch.object(M, "MODEL_SHA", M.digest(MODEL)):
            self.assertEqual(M.model_identity(model)["sha256"], M.digest(MODEL))
            alias = self.root / "alias.bin"
            alias.symlink_to(model)
            with self.assertRaisesRegex(ValueError, "symlink"):
                M.model_identity(alias)
            model.write_bytes(b"B" * len(MODEL))
            with self.assertRaisesRegex(ValueError, "digest"):
                M.model_identity(model)

    def test_original_resource_receipt_is_required(self):
        M.check_resources(M.encode(resources("producer")), "producer")
        for key, value in (("status", "INCOMPLETE"), ("reason", "wall budget exceeded"), ("cpu_seconds", 7201),
                           ("aggregate_peak_rss_mb", True), ("budget", M.BUDGETS["restorer"])):
            with self.subTest(field=key), self.assertRaises(ValueError):
                M.check_resources(M.encode({**resources("producer"), key: value}), "producer")

    def test_binary_archive_requires_exact_single_regular_member(self):
        archive = self.root / "toy.zip"
        archive.write_bytes(zip_bytes({"lm6.bin": MODEL}))
        with patch.object(M, "MODEL_BYTES", len(MODEL)), patch.object(M, "MODEL_SHA", M.digest(MODEL)):
            M.verify_model_archive(archive)
            for contents in ({"../lm6.bin": MODEL}, {"lm6.bin": MODEL, "extra": b"X"}, {"lm6.bin": b"B" * len(MODEL)}):
                archive.write_bytes(zip_bytes(contents))
                with self.assertRaises(ValueError):
                    M.verify_model_archive(archive)
            with zipfile.ZipFile(archive, "w") as z:
                link = zipfile.ZipInfo("lm6.bin")
                link.external_attr = (stat.S_IFLNK | 0o777) << 16
                z.writestr(link, MODEL)
            with self.assertRaisesRegex(ValueError, "unsafe"):
                M.verify_model_archive(archive)

    def test_artifact_and_cache_metadata_bind_actual_source_and_exact_key(self):
        self.client.artifacts[1] = artifact_meta(1, "ARTIFICIAL_ARTIFACT", b"X")
        identity = {"run_id": 500, "source_commit": SOURCE, "repository_id": 7}
        M.artifact_metadata(self.client, 1, M.digest(b"X"), "ARTIFICIAL_ARTIFACT", identity)
        self.client.artifacts[1]["workflow_run"]["head_sha"] = "b" * 40
        with self.assertRaisesRegex(ValueError, "run/source/digest"):
            M.artifact_metadata(self.client, 1, M.digest(b"X"), "ARTIFICIAL_ARTIFACT", identity)
        M.cache_metadata(self.client)
        self.client.cache["key"] += "-PREFIX_FALLBACK"
        with self.assertRaisesRegex(ValueError, "cache entry"):
            M.cache_metadata(self.client)

    def restore_fixture(self, name, corrupt_admission=False):
        root = self.root / name
        out, scratch = root / "out", root / "scratch"
        out.mkdir(parents=True)
        scratch.mkdir()
        model = root / "lm6.bin"
        model.write_bytes(MODEL)
        self.client.jobs[0].update(status="completed", conclusion="success")
        self.client.jobs[1].update(status="in_progress")
        identity = M.authenticate(self.client, "restorer", SOURCE, environment("restorer"))
        producer_identity = {**identity, "job_id": 101, "job_name": M.JOBS["producer"], "producer_job_id": None}
        source = {"source_commit": SOURCE, "source_manifest_sha256": "e" * 64,
                  "files_sha256": {"PUBLIC_ARTIFICIAL_SOURCE": "a" * 64}}
        before = {"schema": "p35-model-job-admission-v1", "scope": "TARGET_FREE_MODEL_AVAILABILITY",
                  "role": "producer", "identity": producer_identity,
                  "source": source, "host_instance_sha256": "b" * 64, "model_absent_before_action": True}
        admission = {**before, "role": "restorer", "identity": identity, "host_instance_sha256": "c" * 64}
        M.write(out / "ADMISSION.json", admission)
        model_record = {"sha256": M.digest(MODEL), "bytes": len(MODEL), "logical_path": M.LOGICAL_MODEL_PATH}
        worker = {"schema": "p35-model-producer-result-v1", "status": "COMPLETE", "model": model_record,
                  "identity": producer_identity, "host_instance_sha256": before["host_instance_sha256"],
                  "admission_sha256": M.digest(M.encode(before)), "python": M.PYTHON, "numpy": M.NUMPY,
                  "source_manifest_sha256": source["source_manifest_sha256"], "model_build_invocations": 1,
                  "automatic_retries": 0, "target_accessed": False, "solver_executed": False}
        start = {"role": "producer", "admission_sha256": worker["admission_sha256"], "fixture": "PUBLIC_ARTIFICIAL_ONLY"}
        resource_raw = M.encode(resources("producer"))
        phase = {"schema": "p35-model-readiness-phase-v1", "status": "COMPLETE", "role": "producer",
                 "admission_sha256": worker["admission_sha256"], "worker_started_sha256": M.digest(M.encode(start)),
                 "resource_log_sha256": M.digest(resource_raw), "resources": resources("producer"),
                 "worker_result": worker, "worker_result_sha256": M.digest(M.encode(worker))}
        phase_raw = M.encode(phase)
        model_zip = zip_bytes({"lm6.bin": MODEL})
        self.client.artifacts[1] = artifact_meta(1, "p35-exact-model-500-attempt-1", model_zip)
        model_artifact = M.artifact_metadata(self.client, 1, M.digest(model_zip), "p35-exact-model-500-attempt-1", identity)
        storage = {"schema": "p35-model-storage-v1", "artifact": {**model_artifact, "metadata_sha256": "d" * 64},
                   "producer_receipt_sha256": M.digest(phase_raw), "cache": copy.deepcopy(self.client.cache), "model": model_record}
        if corrupt_admission:
            before["host_instance_sha256"] = admission["host_instance_sha256"]
        proof_zip = zip_bytes({"ADMISSION.json": M.encode(before), "WORKER_STARTED.json": M.encode(start),
                               "WORKER_RESULT.json": M.encode(worker), "RESOURCES.json": resource_raw,
                               "PHASE_RECEIPT.json": phase_raw, "STORAGE_RECEIPT.json": M.encode(storage)})
        self.client.artifacts[2] = artifact_meta(2, "p35-model-producer-evidence-500-attempt-1", proof_zip)
        data = {1: model_zip, 2: proof_zip}
        downloads = []
        def fake_download(artifact, destination):
            downloads.append(artifact["artifact_id"])
            with destination.open("xb") as stream:
                stream.write(data[artifact["artifact_id"]])
        return out, model, scratch, admission, data, downloads, fake_download, M.digest(phase_raw)

    def test_joined_fresh_restore_proves_cache_and_preserved_member_without_building(self):
        for corrupt in (False, True):
            fixture = self.restore_fixture("invalid" if corrupt else "valid", corrupt)
            out, model, scratch, admission, data, downloads, downloader, phase_sha = fixture
            with patch.object(M, "admitted_worker", return_value=(out, model, scratch, admission)), \
                    patch.object(M, "Github", return_value=self.client), patch.object(M, "download_artifact", side_effect=downloader), \
                    patch.object(M, "MODEL_BYTES", len(MODEL)), patch.object(M, "MODEL_SHA", M.digest(MODEL)), \
                    patch.dict(M.os.environ, {"P35_CACHE_HIT": "true", "P35_CACHE_PRIMARY_KEY": M.CACHE_KEY,
                                             "P35_CACHE_MATCHED_KEY": M.CACHE_KEY}), \
                    patch.object(M, "command", side_effect=AssertionError("REAL BUILD FORBIDDEN")):
                if corrupt:
                    with self.assertRaisesRegex(ValueError, "linkage differs"):
                        M.restore(1, M.digest(data[1]), 2, M.digest(data[2]), phase_sha)
                    self.assertEqual(downloads, [2])
                else:
                    M.restore(1, M.digest(data[1]), 2, M.digest(data[2]), phase_sha)
                    report = M.parse((out / "WORKER_RESULT.json").read_bytes())
                    self.assertEqual(report["status"], "COMPLETE")
                    self.assertTrue(report["host_instances_differ"])
                    self.assertEqual(report["model_build_invocations_on_restorer"], 0)
                    self.assertFalse(report["target_adoption_granted"])
                    self.assertEqual(downloads, [2, 1])

    def test_final_receipt_requires_joined_worker_and_resources_and_cannot_overwrite(self):
        fixture = self.restore_fixture("finalization")
        data = fixture[4]
        with zipfile.ZipFile(io.BytesIO(data[2])) as archive:
            blobs = {name: archive.read(name) for name in archive.namelist()}
        for corrupt in (False, True):
            out = self.root / ("bad-final" if corrupt else "good-final")
            out.mkdir()
            for name in ("ADMISSION.json", "WORKER_STARTED.json", "WORKER_RESULT.json", "RESOURCES.json"):
                raw = blobs[name]
                if corrupt and name == "WORKER_RESULT.json":
                    value = M.parse(raw)
                    value["identity"] = {**value["identity"], "job_id": 999}
                    raw = M.encode(value)
                (out / name).write_bytes(raw)
            with patch.object(M, "paths", return_value=(out, self.root / "UNREAD_MODEL", self.root / "UNREAD_SCRATCH")), \
                    patch.object(M, "MODEL_BYTES", len(MODEL)), patch.object(M, "MODEL_SHA", M.digest(MODEL)), \
                    patch.dict(M.os.environ, {"GITHUB_OUTPUT": ""}):
                if corrupt:
                    with self.assertRaisesRegex(ValueError, "incomplete"):
                        M.finalize("producer")
                    receipt = M.parse((out / "PHASE_RECEIPT.json").read_bytes())
                    self.assertEqual(receipt["status"], "INCOMPLETE")
                    self.assertTrue(receipt["errors"])
                else:
                    self.assertEqual(M.finalize("producer")["status"], "COMPLETE")
                original = (out / "PHASE_RECEIPT.json").read_bytes()
                with self.assertRaises(FileExistsError):
                    M.finalize("producer")
                self.assertEqual((out / "PHASE_RECEIPT.json").read_bytes(), original)


if __name__ == "__main__":
    print("ARTIFICIAL_ONLY: no model, build, target, Git/API or cache actions", flush=True)
    unittest.main(verbosity=2)
