#!/usr/bin/env python3
"""Target-free exact-model producer and fresh-host cache/artifact proof.

Import is inert. The first main push/first attempt is checked against live
Actions metadata before any build. This module never reads a target, creates a
custody/solver claim, invokes a cipher solver, or grants target admission.
"""
import argparse
import datetime
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import socket
import stat
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREFIX = "audit/p35/model_readiness_20261219/"
WORKFLOW = ".github/workflows/p35-model-readiness.yml"
REPOSITORY = "tylerj-spec/kryptos-k4"
API = "https://api.github.com/repos/" + REPOSITORY
MODEL_SHA = "b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a"
MODEL_BYTES = 8 + 4 * sum(26 ** k for k in range(1, 7))
CACHE_KEY = "p35-lm6-" + MODEL_SHA + "-v1"
LOGICAL_MODEL_PATH = "$RUNNER_TEMP/p35-model/lm6.bin"
PYTHON = "3.11.18"
NUMPY = "2.2.6"
WRAPPER_SHA = "95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7"
JOBS = {"producer": "Produce exact P35 model", "restorer": "Restore exact P35 model on fresh host"}
BUDGETS = {"producer": {"max_wall_seconds": 3600, "max_cpu_seconds": 7200, "max_ram_mb": 8192},
           "restorer": {"max_wall_seconds": 600, "max_cpu_seconds": 600, "max_ram_mb": 2048}}
DEPENDENCIES = {
    "audit/run_bounded_agg.py": WRAPPER_SHA,
    "audit/p35/launcher/build_model.sh": "71456fa99cde18ce08b5464fff683fd7608121551184e7f64f0b9ec8ad3332a4",
    "audit/p35/launcher/requirements.txt": "e77f49a16f8d4ac0422bca1d0192d657561c16083925ae7579e533bc04145848",
    "r59/corpus/build_corpus.py": "dc4ed1e16ddcdf2e8397f71f4a7706a865b25fdc4d38a62674a20817ab97b1ed",
    "r59/blind/lm_build.cpp": "87b521d7654c07ead5b3bdbaa1da24c5ff60f10ae95b8f9aa8cf83673e2fc915",
    "r59/blind/LM_SHA256": "4ec351d6b885e2cedb72850f50eaba2f87f8507e15a733997103e672a66a2ed6",
    "r34/carter_az.txt": "6761a5075869325f708e1d81f8bd0efeeab5aaaad43206e1551ed53243f13ee0",
}
OWN_SOURCES = {PREFIX + name for name in ("model_readiness.py", "test_model_readiness.py", "PRODUCER_BUDGET.json",
                                        "RESTORER_BUDGET.json", "ARTIFICIAL_TEST_BUDGET.json")} | {WORKFLOW}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    value = json.loads(raw, object_pairs_hook=pairs,
                       parse_constant=lambda value: (_ for _ in ()).throw(ValueError("non-finite JSON")))
    def finite(item):
        if isinstance(item, float):
            require(math.isfinite(item), "non-finite JSON number")
        elif isinstance(item, dict):
            for child in item.values():
                finite(child)
        elif isinstance(item, list):
            for child in item:
                finite(child)
    finite(value)
    return value


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    hasher = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(encode(value))
        stream.flush()
        os.fsync(stream.fileno())


def safe_path(root, relative):
    part = PurePosixPath(relative)
    require(isinstance(relative, str) and relative and not part.is_absolute()
            and all(p not in {".", ".."} for p in part.parts) and "\\" not in relative, "unsafe source path")
    path = Path(root).resolve()
    for item in part.parts:
        path /= item
        require(not path.is_symlink(), "symlink refused")
    path.resolve().relative_to(Path(root).resolve())
    return path


def git(*args):
    result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, timeout=20)
    require(result.returncode == 0, "Git source check failed")
    return result.stdout


def check_source():
    raw = safe_path(ROOT, PREFIX + "SOURCE_MANIFEST.json").read_bytes()
    manifest = parse(raw)
    require(set(manifest) == {"schema", "scope", "files_sha256"}
            and manifest["schema"] == "p35-model-readiness-source-v1"
            and manifest["scope"] == "TARGET_FREE_ENGINEERING_ONLY", "source manifest schema differs")
    files = manifest["files_sha256"]
    require(set(files) == set(DEPENDENCIES) | OWN_SOURCES, "source manifest allowlist differs")
    for name, expected in files.items():
        require(re.fullmatch(r"[0-9a-f]{64}", expected), "invalid source pin")
        if name in DEPENDENCIES:
            require(expected == DEPENDENCIES[name], "existing model/wrapper source pin changed")
        require(file_sha(safe_path(ROOT, name)) == expected and digest(git("show", "HEAD:" + name)) == expected,
                "source bytes are uncommitted or do not match their freeze")
    require(git("show", "HEAD:" + PREFIX + "SOURCE_MANIFEST.json") == raw
            and not git("status", "--porcelain").strip(), "dirty or uncommitted source freeze")
    for role in JOBS:
        budget = parse(safe_path(ROOT, PREFIX + role.upper() + "_BUDGET.json").read_bytes())
        require(budget.get("resource_budget") == BUDGETS[role] and budget.get("adopted_for") == "TARGET_FREE_MODEL_AVAILABILITY"
                and budget.get("retries") == 0, "engineering budget changed")
    return {"source_commit": git("rev-parse", "HEAD").decode().strip(), "source_manifest_sha256": digest(raw),
            "files_sha256": files}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, newurl):
        return None


class Github:
    def get(self, suffix, allow_404=False):
        allowed = (re.fullmatch(r"/actions/runs/[1-9][0-9]*/attempts/1(?:/jobs\?per_page=100&page=[1-9][0-9]*)?", suffix)
                   or re.fullmatch(r"/actions/workflows/[1-9][0-9]*/runs\?branch=main&event=push&per_page=100&page=[1-9][0-9]*", suffix)
                   or re.fullmatch(r"/actions/artifacts/[1-9][0-9]*", suffix)
                   or suffix.startswith("/actions/caches?ref=refs%2Fheads%2Fmain&key=" + CACHE_KEY + "&per_page=100&page=")
                   or suffix in {"/git/ref/heads/p35-input-preparation-v1-attempt-1",
                                 "/git/ref/tags/p35-frozen-p33-exploratory-v1-attempt-1"})
        require(allowed, "API call outside read-only model-readiness metadata")
        token = os.environ.get("GITHUB_TOKEN")
        require(token, "actual Actions read token is unavailable")
        request = urllib.request.Request(API + suffix, headers={"Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2026-03-10",
            "User-Agent": "P35-model-readiness"})
        try:
            with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
                return parse(response.read())
        except urllib.error.HTTPError as exc:
            if exc.code == 404 and allow_404:
                return None
            raise RuntimeError("GitHub metadata HTTP " + str(exc.code)) from None


def paged(client, route, key, maximum=1000):
    items, total, page = [], None, 1
    while total is None or len(items) < total:
        doc = client.get(route + str(page))
        count, rows = doc.get("total_count"), doc.get(key)
        require(type(count) is int and 0 <= count <= maximum and (total is None or count == total)
                and isinstance(rows, list) and len(rows) <= 100 and (rows or count == 0), "incomplete metadata pagination")
        total = count
        items.extend(rows)
        page += 1
    require(len(items) == total and len({row["id"] for row in items}) == total, "duplicate metadata rows")
    return items


def authenticate(client, role, source_commit, environment=None):
    env = os.environ if environment is None else environment
    require(role in JOBS and env.get("GITHUB_ACTIONS") == "true"
            and env.get("GITHUB_REPOSITORY") == REPOSITORY and env.get("GITHUB_EVENT_NAME") == "push"
            and env.get("GITHUB_REF") == "refs/heads/main" and env.get("GITHUB_RUN_ATTEMPT") == "1"
            and env.get("GITHUB_SERVER_URL") == "https://github.com" and env.get("GITHUB_API_URL") == "https://api.github.com"
            and env.get("GITHUB_WORKFLOW_REF") == REPOSITORY + "/" + WORKFLOW + "@refs/heads/main"
            and env.get("GITHUB_WORKFLOW_SHA") == env.get("GITHUB_SHA") == source_commit
            and env.get("GITHUB_JOB") == role and env.get("RUNNER_ENVIRONMENT") == "github-hosted"
            and env.get("RUNNER_OS") == "Linux" and env.get("RUNNER_ARCH") == "X64", "actual first main hosted job required")
    run_id = env.get("GITHUB_RUN_ID", "")
    require(re.fullmatch(r"[1-9][0-9]*", run_id) and re.fullmatch(r"[0-9a-f]{40}", source_commit), "invalid run/source identity")
    run = client.get(f"/actions/runs/{run_id}/attempts/1")
    require(run.get("id") == int(run_id) and run.get("run_attempt") == 1 and run.get("head_sha") == source_commit
            and run.get("head_branch") == "main" and run.get("event") == "push" and run.get("status") == "in_progress"
            and run.get("conclusion") is None and run.get("path", "").split("@", 1)[0] == WORKFLOW
            and run.get("repository", {}).get("full_name") == REPOSITORY
            and str(run.get("repository", {}).get("id")) == env.get("GITHUB_REPOSITORY_ID")
            and run.get("head_repository", {}).get("full_name") == REPOSITORY, "run API does not authenticate this source")
    workflow_id = run.get("workflow_id")
    require(type(workflow_id) is int and workflow_id > 0, "actual workflow ID missing")
    history = paged(client, f"/actions/workflows/{workflow_id}/runs?branch=main&event=push&per_page=100&page=", "workflow_runs")
    require(history and min(row["id"] for row in history) == int(run_id)
            and all(row.get("workflow_id") == workflow_id and row.get("head_branch") == "main" and row.get("event") == "push"
                    for row in history), "this workflow's first main run is already spent; do not rebuild or retry")
    jobs = paged(client, f"/actions/runs/{run_id}/attempts/1/jobs?per_page=100&page=", "jobs")
    own = [row for row in jobs if row.get("name") == JOBS[role]]
    require(len(own) == 1 and own[0].get("run_id") == int(run_id) and own[0].get("head_sha") == source_commit
            and own[0].get("status") == "in_progress" and own[0].get("conclusion") is None,
            "current job is not uniquely authenticated")
    producer_job_id = None
    if role == "restorer":
        producers = [row for row in jobs if row.get("name") == JOBS["producer"]]
        require(len(producers) == 1 and producers[0].get("run_id") == int(run_id)
                and producers[0].get("head_sha") == source_commit and producers[0].get("status") == "completed"
                and producers[0].get("conclusion") == "success" and producers[0]["id"] != own[0]["id"],
                "complete distinct producer job required")
        producer_job_id = producers[0]["id"]
    for suffix in ("/git/ref/heads/p35-input-preparation-v1-attempt-1",
                   "/git/ref/tags/p35-frozen-p33-exploratory-v1-attempt-1"):
        require(client.get(suffix, allow_404=True) is None, "target custody/solve is already reserved; model readiness must precede it")
    return {"repository": REPOSITORY, "repository_id": run["repository"]["id"], "ref": "refs/heads/main",
            "workflow_id": workflow_id, "workflow_path": WORKFLOW, "run_id": int(run_id), "run_attempt": 1,
            "source_commit": source_commit, "job_id": own[0]["id"], "job_name": own[0]["name"],
            "producer_job_id": producer_job_id,
            "run_metadata_sha256": digest(encode(run)), "jobs_metadata_sha256": digest(encode(jobs)),
            "main_run_history_sha256": digest(encode(history))}


def paths(role):
    root = Path(os.environ.get("RUNNER_TEMP", ""))
    require(root.is_absolute() and root.is_dir() and not root.is_symlink(), "actual RUNNER_TEMP required")
    return root / ("p35-model-readiness-" + role), root / "p35-model/lm6.bin", root / ("p35-model-readiness-private-" + role)


def host_binding():
    raw = socket.gethostname().encode() + b"\0" + Path("/proc/sys/kernel/random/boot_id").read_bytes()
    return digest(raw)


def admit(role):
    source = check_source()
    identity = authenticate(Github(), role, source["source_commit"])
    out, model, scratch = paths(role)
    require(not out.exists() and not scratch.exists() and not model.parent.exists(), "fresh role/model paths required")
    out.mkdir(mode=0o700)
    scratch.mkdir(mode=0o700)
    require(platform.system() == "Linux" and platform.machine() == "x86_64" and platform.python_version() == PYTHON,
            "exact hosted Python/Linux architecture required")
    record = {"schema": "p35-model-job-admission-v1", "scope": "TARGET_FREE_MODEL_AVAILABILITY", "role": role,
              "identity": identity, "source": source, "host_instance_sha256": host_binding(),
              "python": PYTHON, "platform": "linux/amd64", "model_absent_before_action": True,
              "target_accessed": False, "claim_created": False, "entered_utc": now()}
    write(out / "ADMISSION.json", record)
    return record


def admitted_worker(role):
    out, model, scratch = paths(role)
    admission = parse((out / "ADMISSION.json").read_bytes())
    source = check_source()
    identity = authenticate(Github(), role, source["source_commit"])
    require(admission["role"] == role and admission["source"] == source and admission["identity"]["job_id"] == identity["job_id"]
            and admission["identity"]["run_id"] == identity["run_id"] and admission["host_instance_sha256"] == host_binding(),
            "admission/source/job/host changed")
    parent = Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0")
    expected = {str(ROOT / "audit/run_bounded_agg.py").encode(), str(HERE / (role.upper() + "_BUDGET.json")).encode(),
                str(out / "RESOURCES.json").encode()}
    require(os.getpid() == os.getpgrp() == os.getsid(0) and expected <= set(parent), "pinned aggregate wrapper required")
    write(out / "WORKER_STARTED.json", {"role": role, "started_utc": now(), "admission_sha256": file_sha(out / "ADMISSION.json")})
    return out, model, scratch, admission


def command(argv, scratch, label):
    with (scratch / (label + ".stdout")).open("xb") as stdout, (scratch / (label + ".stderr")).open("xb") as stderr:
        completed = subprocess.run(argv, stdout=stdout, stderr=stderr, cwd=ROOT)
    result = {"operation": label, "exit_code": completed.returncode,
              "stdout_sha256": file_sha(scratch / (label + ".stdout")), "stderr_sha256": file_sha(scratch / (label + ".stderr"))}
    require(completed.returncode == 0, "target-free command failed: " + label)
    return result


def model_identity(path):
    for item in (path, *path.parents):
        require(not item.is_symlink(), "model path contains a symlink")
    require(path.is_file() and not path.is_symlink() and path.stat().st_size == MODEL_BYTES, "exact regular model size required")
    actual = file_sha(path)
    require(actual == MODEL_SHA, "exact model digest differs")
    return {"sha256": actual, "bytes": MODEL_BYTES, "logical_path": LOGICAL_MODEL_PATH}


def produce():
    out, model, scratch, admission = admitted_worker("producer")
    require(not model.parent.exists(), "producer cannot reuse or overwrite an existing model")
    operations = []
    operations.append(command([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--no-input",
                               "--require-hashes", "--no-deps", "--only-binary=:all:", "--force-reinstall",
                               "-r", str(ROOT / "audit/p35/launcher/requirements.txt")], scratch, "pinned_numpy"))
    version = subprocess.run([sys.executable, "-I", "-c", "import numpy; print(numpy.__version__)"],
                             capture_output=True, text=True, check=True)
    require(version.stdout.strip() == NUMPY and platform.python_version() == PYTHON, "numerical runtime differs")
    operations.append(command(["bash", str(ROOT / "audit/p35/launcher/build_model.sh"), str(model.parent)], scratch, "exact_model_build"))
    model.chmod(0o444)
    report = {"schema": "p35-model-producer-result-v1", "status": "COMPLETE", "model": model_identity(model),
              "admission_sha256": file_sha(out / "ADMISSION.json"), "identity": admission["identity"],
              "host_instance_sha256": admission["host_instance_sha256"], "python": PYTHON, "numpy": NUMPY,
              "source_manifest_sha256": admission["source"]["source_manifest_sha256"], "operations": operations,
              "model_build_invocations": 1, "automatic_retries": 0, "target_accessed": False, "solver_executed": False}
    write(out / "WORKER_RESULT.json", report)


def check_resources(raw, role):
    log = parse(raw)
    require(log.get("status") == "COMPLETE" and log.get("exit_code") == 0 and log.get("reason") is None
            and log.get("budget") == BUDGETS[role] and log.get("wrapper") == "audit/run_bounded_agg.py"
            and "aggregate" in log.get("semantics", "").lower(), "incomplete original resource receipt")
    for key, limit in (("wall_seconds", "max_wall_seconds"), ("cpu_seconds", "max_cpu_seconds"), ("aggregate_peak_rss_mb", "max_ram_mb")):
        number = log.get(key)
        require(type(number) in (int, float) and math.isfinite(number) and 0 <= number <= BUDGETS[role][limit],
                "model-readiness resource allowance exceeded")
    return log


def check_worker_result(worker, role, admission, admission_sha):
    schemas = {"producer": "p35-model-producer-result-v1", "restorer": "p35-main-model-cache-readiness-v1"}
    require(admission.get("schema") == "p35-model-job-admission-v1" and admission.get("role") == role
            and admission.get("scope") == "TARGET_FREE_MODEL_AVAILABILITY"
            and admission.get("model_absent_before_action") is True
            and worker.get("schema") == schemas[role] and worker.get("status") == "COMPLETE"
            and worker.get("identity") == admission["identity"] and worker.get("admission_sha256") == admission_sha
            and worker.get("model") == {"sha256": MODEL_SHA, "bytes": MODEL_BYTES, "logical_path": LOGICAL_MODEL_PATH}
            and worker.get("target_accessed") is False and worker.get("solver_executed") is False
            and type(worker.get("automatic_retries")) is int and worker["automatic_retries"] == 0,
            "worker/admission/model result linkage differs")
    if role == "producer":
        require(worker.get("host_instance_sha256") == admission["host_instance_sha256"]
                and worker.get("python") == PYTHON and worker.get("numpy") == NUMPY
                and worker.get("source_manifest_sha256") == admission["source"]["source_manifest_sha256"]
                and type(worker.get("model_build_invocations")) is int and worker["model_build_invocations"] == 1,
                "producer runtime/source/build count differs")
    else:
        require(worker.get("source") == admission["source"] and worker.get("host_instances_differ") is True
                and worker.get("model_absent_before_restore") is True and worker.get("cache_hit") is True
                and worker.get("cache_primary_key") == worker.get("cache_matched_key") == CACHE_KEY
                and worker.get("cache_path") == LOGICAL_MODEL_PATH and worker.get("claim_created") is False
                and type(worker.get("model_build_invocations_on_restorer")) is int
                and worker["model_build_invocations_on_restorer"] == 0 and worker.get("target_adoption_granted") is False,
                "fresh restore-only result differs")


def finalize(role):
    out, model, scratch = paths(role)
    result = {"schema": "p35-model-readiness-phase-v1", "role": role, "status": "INCOMPLETE", "errors": [],
              "scope": "TARGET_FREE_MODEL_AVAILABILITY", "target_accessed": False, "solver_executed": False,
              "automatic_retries": 0}
    try:
        raw = (out / "RESOURCES.json").read_bytes()
        result["resources"] = check_resources(raw, role)
        result["resource_log_sha256"] = digest(raw)
        admission_raw = (out / "ADMISSION.json").read_bytes()
        admission = parse(admission_raw)
        started_raw = (out / "WORKER_STARTED.json").read_bytes()
        started = parse(started_raw)
        require(started.get("role") == role and started.get("admission_sha256") == digest(admission_raw),
                "worker start does not bind original admission")
        worker = parse((out / "WORKER_RESULT.json").read_bytes())
        check_worker_result(worker, role, admission, digest(admission_raw))
        result["admission_sha256"] = digest(admission_raw)
        result["worker_started_sha256"] = digest(started_raw)
        result["worker_result"] = worker
        result["worker_result_sha256"] = file_sha(out / "WORKER_RESULT.json")
        result["status"] = "COMPLETE"
    except Exception as exc:
        result["errors"].append(type(exc).__name__ + ": " + str(exc))
        if (out / "RESOURCES.json").is_file():
            result["resource_log_sha256"] = file_sha(out / "RESOURCES.json")
    write(out / "PHASE_RECEIPT.json", result)
    require(result["status"] == "COMPLETE", "model-readiness phase incomplete; do not repeat")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
            stream.write("receipt_sha256=" + file_sha(out / "PHASE_RECEIPT.json") + "\n")
    return result


def artifact_metadata(client, artifact_id, expected_digest, expected_name, identity):
    require(type(artifact_id) is int and artifact_id > 0 and re.fullmatch(r"[0-9a-f]{64}", expected_digest), "invalid artifact identity")
    meta = client.get(f"/actions/artifacts/{artifact_id}")
    run = meta.get("workflow_run", {})
    require(meta.get("id") == artifact_id and meta.get("name") == expected_name and meta.get("expired") is False
            and meta.get("digest") == "sha256:" + expected_digest and type(meta.get("size_in_bytes")) is int
            and 0 < meta["size_in_bytes"] and run.get("id") == identity["run_id"]
            and run.get("head_sha") == identity["source_commit"] and run.get("head_branch") == "main"
            and run.get("repository_id") == identity["repository_id"] and run.get("head_repository_id") == identity["repository_id"],
            "artifact is not this authenticated main run/source/digest")
    return {"artifact_id": artifact_id, "artifact_name": expected_name, "zip_sha256": expected_digest,
            "zip_bytes": meta["size_in_bytes"], "run_id": identity["run_id"], "source_commit": identity["source_commit"],
            "metadata_sha256": digest(encode(meta))}


def cache_metadata(client):
    rows = paged(client, "/actions/caches?ref=refs%2Fheads%2Fmain&key=" + CACHE_KEY + "&per_page=100&page=", "actions_caches")
    exact = [row for row in rows if row.get("key") == CACHE_KEY and row.get("ref") == "refs/heads/main"]
    require(len(exact) == 1 and type(exact[0].get("id")) is int and exact[0]["id"] > 0
            and isinstance(exact[0].get("version"), str) and exact[0]["version"]
            and type(exact[0].get("size_in_bytes")) is int and exact[0]["size_in_bytes"] > 0, "unique actual main cache entry missing")
    return {key: exact[0][key] for key in ("id", "key", "ref", "version", "size_in_bytes", "created_at")}


def producer_storage(artifact_id, artifact_digest):
    out, model, scratch = paths("producer")
    phase = parse((out / "PHASE_RECEIPT.json").read_bytes())
    require(phase["status"] == "COMPLETE", "no complete producer phase")
    client = Github()
    identity = authenticate(client, "producer", phase["worker_result"]["identity"]["source_commit"])
    artifact = artifact_metadata(client, artifact_id, artifact_digest,
                                 f"p35-exact-model-{identity['run_id']}-attempt-1", identity)
    require(artifact["zip_bytes"] <= MODEL_BYTES + (16 << 20), "model artifact exceeds declared transport bound")
    report = {"schema": "p35-model-storage-v1", "artifact": artifact, "archive_member": "lm6.bin",
              "model": phase["worker_result"]["model"], "cache": cache_metadata(client),
              "cache_path": LOGICAL_MODEL_PATH, "producer_receipt_sha256": file_sha(out / "PHASE_RECEIPT.json"),
              "archived_member_verified": False, "next": "Fresh restorer must verify the actual archived member bytes"}
    write(out / "STORAGE_RECEIPT.json", report)
    return report


def download_artifact(artifact, destination):
    require(not destination.exists(), "fresh artifact download path required")
    environment = dict(os.environ)
    environment.update({"GH_TOKEN": os.environ.get("GITHUB_TOKEN", ""), "GH_HOST": "github.com"})
    require(environment["GH_TOKEN"], "artifact read token unavailable")
    with destination.open("xb") as stream:
        completed = subprocess.run(["gh", "api", f"/repos/{REPOSITORY}/actions/artifacts/{artifact['artifact_id']}/zip"],
                                   stdout=stream, stderr=subprocess.PIPE, env=environment, timeout=300)
    require(completed.returncode == 0 and destination.stat().st_size == artifact["zip_bytes"]
            and file_sha(destination) == artifact["zip_sha256"], "downloaded artifact bytes differ")


def zip_members(path, allowed, maximum):
    archive = zipfile.ZipFile(path)
    try:
        members = archive.infolist()
        require(len(members) == len(allowed) and {m.filename for m in members} == set(allowed), "archive member inventory differs")
        for item in members:
            kind = stat.S_IFMT(item.external_attr >> 16)
            require(item.filename in allowed and not item.is_dir() and not item.flag_bits & 1
                    and kind in (0, stat.S_IFREG) and 0 <= item.file_size <= maximum,
                    "unsafe or oversized artifact member")
        return archive
    except Exception:
        archive.close()
        raise


def verify_model_archive(path):
    with zip_members(path, {"lm6.bin"}, MODEL_BYTES) as archive:
        require(archive.getinfo("lm6.bin").file_size == MODEL_BYTES, "archived model size differs")
        hasher = hashlib.sha256()
        with archive.open("lm6.bin") as stream:
            for chunk in iter(lambda: stream.read(1 << 20), b""):
                hasher.update(chunk)
        require(hasher.hexdigest() == MODEL_SHA, "preserved artifact does not contain the exact model")
    return {"archive_member": "lm6.bin", "model_sha256": MODEL_SHA, "model_bytes": MODEL_BYTES}


def restore(model_artifact_id, model_artifact_digest, proof_artifact_id, proof_artifact_digest, producer_receipt_sha):
    out, model, scratch, admission = admitted_worker("restorer")
    identity, client = admission["identity"], Github()
    require(os.environ.get("P35_CACHE_HIT") == "true" and os.environ.get("P35_CACHE_PRIMARY_KEY") == CACHE_KEY
            and os.environ.get("P35_CACHE_MATCHED_KEY") == CACHE_KEY, "an actual exact-key cache hit is required")
    actual_model = model_identity(model)
    model_artifact = artifact_metadata(client, model_artifact_id, model_artifact_digest,
                                      f"p35-exact-model-{identity['run_id']}-attempt-1", identity)
    proof = artifact_metadata(client, proof_artifact_id, proof_artifact_digest,
                              f"p35-model-producer-evidence-{identity['run_id']}-attempt-1", identity)
    require(model_artifact["zip_bytes"] <= MODEL_BYTES + (16 << 20) and proof["zip_bytes"] <= 1 << 20,
            "artifact transport bounds exceeded")
    download_artifact(proof, scratch / "producer_evidence.zip")
    expected = {"ADMISSION.json", "WORKER_STARTED.json", "WORKER_RESULT.json", "RESOURCES.json", "PHASE_RECEIPT.json", "STORAGE_RECEIPT.json"}
    with zip_members(scratch / "producer_evidence.zip", expected, 1 << 20) as archive:
        blobs = {name: archive.read(name) for name in expected}
    require(digest(blobs["PHASE_RECEIPT.json"]) == producer_receipt_sha, "producer receipt transfer differs")
    producer, before, storage = (parse(blobs[name]) for name in ("PHASE_RECEIPT.json", "ADMISSION.json", "STORAGE_RECEIPT.json"))
    worker_start = parse(blobs["WORKER_STARTED.json"])
    check_worker_result(producer["worker_result"], "producer", before, digest(blobs["ADMISSION.json"]))
    require(producer.get("schema") == "p35-model-readiness-phase-v1" and producer["status"] == "COMPLETE" and producer["role"] == "producer"
            and producer["admission_sha256"] == digest(blobs["ADMISSION.json"])
            and producer["worker_started_sha256"] == digest(blobs["WORKER_STARTED.json"])
            and producer["resource_log_sha256"] == digest(blobs["RESOURCES.json"])
            and producer["resources"] == check_resources(blobs["RESOURCES.json"], "producer")
            and producer["worker_result_sha256"] == digest(blobs["WORKER_RESULT.json"])
            and producer["worker_result"] == parse(blobs["WORKER_RESULT.json"])
            and producer["worker_result"]["model"] == actual_model
            and producer["worker_result"]["admission_sha256"] == digest(blobs["ADMISSION.json"])
            and producer["worker_result"]["identity"] == before["identity"]
            and producer["worker_result"]["host_instance_sha256"] == before["host_instance_sha256"]
            and worker_start.get("role") == "producer" and worker_start.get("admission_sha256") == digest(blobs["ADMISSION.json"])
            and before.get("schema") == "p35-model-job-admission-v1" and before.get("role") == "producer"
            and before["identity"]["run_id"] == identity["run_id"] and before["identity"]["source_commit"] == identity["source_commit"]
            and before["identity"]["job_id"] == identity["producer_job_id"] != identity["job_id"]
            and before["host_instance_sha256"] != admission["host_instance_sha256"]
            and before["source"] == admission["source"] and before["model_absent_before_action"] is True,
            "producer proof/source/host/model does not match the fresh restore")
    cache = cache_metadata(client)
    artifact_identity = {key: value for key, value in model_artifact.items() if key != "metadata_sha256"}
    require(storage.get("schema") == "p35-model-storage-v1"
            and {key: value for key, value in storage["artifact"].items() if key != "metadata_sha256"} == artifact_identity
            and storage["producer_receipt_sha256"] == producer_receipt_sha
            and storage["cache"] == cache and storage["model"] == actual_model, "cache/artifact storage identity changed")
    download_artifact(model_artifact, scratch / "exact_model.zip")
    archive_model = verify_model_archive(scratch / "exact_model.zip")
    report = {"schema": "p35-main-model-cache-readiness-v1", "status": "COMPLETE", "scope": "TARGET_FREE_MODEL_AVAILABILITY",
              "admission_sha256": file_sha(out / "ADMISSION.json"),
              "identity": identity, "producer_identity": before["identity"], "source": admission["source"],
              "host_instances_differ": True, "model_absent_before_restore": admission["model_absent_before_action"],
              "model": actual_model, "cache": cache, "cache_hit": True, "cache_primary_key": CACHE_KEY,
              "cache_matched_key": CACHE_KEY, "cache_path": LOGICAL_MODEL_PATH,
              "preserved_artifact": model_artifact, "preserved_member": archive_model,
              "producer_evidence_artifact": proof, "producer_receipt_sha256": producer_receipt_sha,
              "target_accessed": False, "solver_executed": False, "claim_created": False,
              "model_build_invocations_on_restorer": 0, "automatic_retries": 0, "target_adoption_granted": False}
    write(out / "WORKER_RESULT.json", report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check-source")
    for name in ("admit", "finalize"):
        item = sub.add_parser(name)
        item.add_argument("--role", choices=JOBS, required=True)
    sub.add_parser("produce")
    storage = sub.add_parser("producer-storage")
    storage.add_argument("--artifact-id", required=True, type=int)
    storage.add_argument("--artifact-digest", required=True)
    restorer = sub.add_parser("restore")
    for key in ("model-artifact-id", "proof-artifact-id"):
        restorer.add_argument("--" + key, required=True, type=int)
    for key in ("model-artifact-digest", "proof-artifact-digest", "producer-receipt-sha"):
        restorer.add_argument("--" + key, required=True)
    args = parser.parse_args()
    try:
        if args.command == "check-source":
            check_source()
        elif args.command == "admit":
            admit(args.role)
        elif args.command == "produce":
            produce()
        elif args.command == "finalize":
            finalize(args.role)
        elif args.command == "producer-storage":
            producer_storage(args.artifact_id, args.artifact_digest)
        else:
            restore(args.model_artifact_id, args.model_artifact_digest, args.proof_artifact_id,
                    args.proof_artifact_digest, args.producer_receipt_sha)
    except Exception as exc:
        if args.command != "check-source":
            role = getattr(args, "role", "producer" if args.command in {"produce", "producer-storage"} else "restorer")
            out, _, _ = paths(role)
            require(not out.is_symlink(), "failure receipt path is a symlink")
            write(out / ("FAILURE_" + args.command + ".json"), {"schema": "p35-model-readiness-failure-v1", "status": "INCOMPLETE",
                  "command": args.command, "error": type(exc).__name__ + ": " + str(exc), "target_accessed": False,
                  "solver_executed": False, "automatic_retries": 0, "utc": now()})
        print("INCOMPLETE: " + args.command + "; " + type(exc).__name__, file=sys.stderr, flush=True)
        return 1
    print("COMPLETE: " + args.command + "; target-free engineering only", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
