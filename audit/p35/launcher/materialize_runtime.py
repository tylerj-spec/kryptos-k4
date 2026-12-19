#!/usr/bin/env python3
"""Load one preserved P35 runtime; optionally prove its dummy-model controls.

Public API: materialize(out=Path(...), scratch=Path(...)) -> receipt. Both
directories must be fresh and disjoint. The function downloads the one pinned
artifact, loads its verified image, and preserves MATERIALIZATION_RECEIPT.json
on success or failure once a fresh writable output exists. Existing outputs
are refused; a recorded failure raises MaterializationError. It never runs
the solver, controls, input preparation, or evaluation. The CLI additionally
runs the existing dummy-model fault probes on that exact image under their
source-corrected 90 wall / 60 CPU / 2048 MiB host-process-group budget.
The original 1024-MiB host attempt failed before its first fault control; its
receipt remains preserved. Inner container fault limits are unchanged.

Archives remain in scratch, outside the small evidence directory. The Actions
job provides the global 15-minute deadline. Docker daemon transfer/load usage
is not measured by the probe's host-process-group resource receipt.

API references (checked before source freeze):
https://docs.github.com/en/rest/actions/artifacts#download-an-artifact
https://cli.github.com/manual/gh_api
https://pkg.go.dev/github.com/cli/go-gh/v2/pkg/api#NewHTTPClient
https://docs.docker.com/reference/cli/docker/image/load/
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import subprocess
import sys
from types import MappingProxyType
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPOSITORY = "tylerj-spec/kryptos-k4"
WORKFLOW = ".github/workflows/p35-materialize-runtime.yml"
PINNED_RUNTIME = MappingProxyType({
    "artifact_id": 17321690344,
    "artifact_run_id": 50516852099,
    "artifact_source_commit": "7ffa769fa37b2ecc6658e1b74c78410cb8b9be15",
    "zip_bytes": 73980820,
    "zip_sha256": "14d92ca3de05d3e58b770135c5d6f0889b5d9282fb2602755a5e842300b60e71",
    "archive_member": "p35-preserved-runtime/runtime_image.tar.gz",
    "archive_bytes": 72316086,
    "archive_sha256": "62e6d9a18fc5bee1216018dbd88c6d1a78df730092fd0b15f0d13e42f1a6c06b",
    "image_id": "sha256:dd9f369d31ca23a87091d1132c951b675a747a81fd5c6096ce730cf2daa486ac",
    "platform": "linux/amd64",
})
DEPENDENCIES = {
    "audit/p35/launcher/docker_fault_probes.py": "e5b3892aab577f8e47643c9157d51d1255a16479380f4d4c61959f37e85f908b",
    "audit/p35/launcher/launch.py": "34265edf6743b25ba83293aa5897cf333f8d16e6e1ab22b850e3b79151ece023",
    "audit/p35/launcher/REVIEW_ENGINEERING_MANIFEST.json": "481366fd21b629d43d9f04aa44060ce7116bd37abc2bf47f342555e6856ebcef",
    "audit/run_bounded_agg.py": "95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7",
}
SOURCE_FILES = ("audit/p35/launcher/materialize_runtime.py", WORKFLOW,
                "audit/p35/launcher/MATERIALIZE_ENGINEERING_MANIFEST.json", *DEPENDENCIES)
PROBE_BUDGET = {"max_wall_seconds": 90, "max_cpu_seconds": 60, "max_ram_mb": 2048}
FAULTS = {
    "wall": ("wall-clock budget exceeded", {"max_wall_seconds": 1, "max_cpu_seconds": 8, "max_ram_mb": 256}, 2),
    "cpu": ("aggregate CPU budget exceeded", {"max_wall_seconds": 15, "max_cpu_seconds": 1, "max_ram_mb": 256}, 2),
    "memory": ("aggregate memory budget exceeded", {"max_wall_seconds": 15, "max_cpu_seconds": 8, "max_ram_mb": 256}, 3),
}


class MaterializationError(RuntimeError):
    """Materialization refused or failed; an existing output is never replaced."""


def require(value, message):
    if not value:
        raise MaterializationError(message)


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        while block := stream.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def write_new(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique,
                      parse_constant=lambda _: require(False, "nonfinite JSON value"))


def fresh_paths(out, scratch):
    out, scratch = Path(out).absolute(), Path(scratch).absolute()
    require(not os.path.lexists(out) and not os.path.lexists(scratch), "fresh output and scratch paths required")
    out, scratch = out.resolve(), scratch.resolve()
    require(out != scratch and not out.is_relative_to(scratch) and not scratch.is_relative_to(out),
            "output and scratch must be disjoint")
    return out, scratch


def frozen_source():
    """Reject uncommitted implementation/dependencies before any API or Docker call."""
    def git(*args):
        result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, timeout=20)
        require(result.returncode == 0, "source freeze unavailable")
        return result.stdout
    head = git("rev-parse", "HEAD").decode().strip()
    require(re.fullmatch(r"[0-9a-f]{40}", head), "invalid source commit")
    pins = {}
    for relative in SOURCE_FILES:
        path = ROOT / relative
        require(stat.S_ISREG(path.lstat().st_mode), "source must be a regular file: " + relative)
        pins[relative] = digest(path)
        require(hashlib.sha256(git("show", head + ":" + relative)).hexdigest() == pins[relative],
                "source differs from its committed freeze: " + relative)
        require(relative not in DEPENDENCIES or pins[relative] == DEPENDENCIES[relative],
                "existing engineering dependency changed: " + relative)
    return {"source_commit": head, "source_sha256": pins}


def command(argv, *, out, log, name, timeout=30, env=None, download=None, private=False, allow_failure=False):
    """Private API calls retain only status, lengths and hashes, never headers/URLs."""
    entry = {"operation": name, "started_utc": now(), "timeout_seconds": timeout}
    if not private:
        entry["argv"] = [str(arg) for arg in argv]
    log.append(entry)
    write_new(out / (name + ".started.json"), entry)
    stream = None
    try:
        if download is not None:
            stream = Path(download).open("xb")
        result = subprocess.run(argv, stdout=stream or subprocess.PIPE, stderr=subprocess.PIPE,
                                timeout=timeout, env=env)
        stdout, stderr = result.stdout or b"", result.stderr or b""
        entry["exit_code"] = result.returncode
    except subprocess.TimeoutExpired as exc:
        stdout, stderr = exc.stdout or b"", exc.stderr or b""
        entry["timed_out"] = True
        entry["exit_code"] = None
    except OSError as exc:
        stdout, stderr = b"", b""
        entry["error_type"] = type(exc).__name__
        entry["exit_code"] = None
    finally:
        if stream is not None:
            stream.close()
    if download is not None and Path(download).is_file():
        entry["download_bytes"] = Path(download).stat().st_size
        entry["download_sha256"] = digest(download)
    for label, data in (("stdout", stdout), ("stderr", stderr)):
        entry[label + "_bytes"] = len(data)
        entry[label + "_sha256"] = hashlib.sha256(data).hexdigest()
        if not private and download is None:
            with (out / (name + "." + label + ".txt")).open("xb") as target:
                target.write(data)
    entry["finished_utc"] = now()
    write_new(out / (name + ".finished.json"), entry)
    require(entry["exit_code"] is not None, name + " failed or timed out; see command receipt")
    require(allow_failure or entry["exit_code"] == 0, name + " returned nonzero; see command receipt")
    return entry["exit_code"], stdout


def gh_request(endpoint, *, out, scratch, log, name, download=None):
    require(os.environ.get("GH_TOKEN"), "GH_TOKEN is required and is never printed")
    env = dict(os.environ)
    for key in ("GH_DEBUG", "DEBUG", "GITHUB_DEBUG", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN"):
        env.pop(key, None)
    env.update({"GH_CONFIG_DIR": str(scratch / "gh-config"), "GH_HOST": "github.com",
                "GH_PROMPT_DISABLED": "1", "GH_NO_UPDATE_NOTIFIER": "1"})
    # gh follows the API's 302 using its host-scoped authentication transport.
    # No --include/--verbose, manual Location parsing, or credential in argv.
    return command(["gh", "api", "--hostname", "github.com", "--method", "GET",
                    "-H", "Accept: application/vnd.github+json", "-H", "X-GitHub-Api-Version: 2026-03-10",
                    "https://api.github.com/repos/" + REPOSITORY + endpoint],
                   out=out, log=log, name=name, timeout=180, env=env,
                   download=download, private=True)[1]


def verified_file(path, *, byte_count, sha256, receipt, label):
    info = Path(path).lstat()
    observed = {"bytes": info.st_size, "regular_file": stat.S_ISREG(info.st_mode)}
    receipt["checks"][label] = observed
    require(observed["regular_file"] and observed["bytes"] == byte_count, label + " type or size differs")
    observed["sha256"] = digest(path)
    require(observed["sha256"] == sha256, label + " SHA-256 differs")


def materialize(*, out: Path, scratch: Path) -> dict:
    out, scratch = fresh_paths(out, scratch)
    out.mkdir(parents=True, mode=0o700, exist_ok=False)
    receipt = {"schema": "p35-runtime-materialization-v1", "status": "INCOMPLETE",
               "scope": "FIXED_PRESERVED_RUNTIME_MATERIALIZATION_ONLY", **dict(PINNED_RUNTIME),
               "repository": REPOSITORY, "started_utc": now(), "checks": {}, "commands": [], "errors": [],
               "solver_executed": False, "target_executed": False, "real_model_used": False,
               "production_authorized": False, "retries": 0,
               "resource_note": "Transfer and Docker daemon image-load resources are outside the dummy-control host wrapper."}
    write_new(out / "STARTED.json", receipt)
    try:
        scratch.mkdir(parents=True, mode=0o700, exist_ok=False)
        (scratch / "gh-config").mkdir(mode=0o700)
        receipt.update(frozen_source())
        receipt["host"] = {"system": platform.system(), "machine": platform.machine(),
                           "python": platform.python_version()}
        require(platform.system() == "Linux" and platform.machine().lower() in {"x86_64", "amd64"},
                "this preserved-image proof requires a Linux amd64 host")
        endpoint = "/actions/artifacts/" + str(PINNED_RUNTIME["artifact_id"])
        raw = gh_request(endpoint, out=out, scratch=scratch, log=receipt["commands"], name="artifact_metadata")
        metadata_path = scratch / "artifact_metadata.json"
        with metadata_path.open("xb") as target:
            target.write(raw)
        metadata = read_json(metadata_path)
        require(metadata["id"] == PINNED_RUNTIME["artifact_id"] and metadata["expired"] is False
                and metadata["size_in_bytes"] == PINNED_RUNTIME["zip_bytes"]
                and metadata["digest"] == "sha256:" + PINNED_RUNTIME["zip_sha256"]
                and metadata["workflow_run"]["id"] == PINNED_RUNTIME["artifact_run_id"]
                and metadata["workflow_run"]["head_sha"] == PINNED_RUNTIME["artifact_source_commit"],
                "authenticated artifact metadata differs from the fixed preservation")
        write_new(out / "ARTIFACT_METADATA.json", {key: metadata[key] for key in
                  ("id", "name", "size_in_bytes", "digest", "expired", "created_at", "expires_at", "workflow_run")})
        archive_zip = scratch / "artifact.zip"
        gh_request(endpoint + "/zip", out=out, scratch=scratch, log=receipt["commands"],
                   name="artifact_download", download=archive_zip)
        verified_file(archive_zip, byte_count=PINNED_RUNTIME["zip_bytes"], sha256=PINNED_RUNTIME["zip_sha256"],
                      receipt=receipt, label="outer_zip")
        member_name = PINNED_RUNTIME["archive_member"]
        member_path = PurePosixPath(member_name)
        require(not member_path.is_absolute() and ".." not in member_path.parts, "unsafe pinned member name")
        archive = scratch / "runtime_image.tar.gz"
        with zipfile.ZipFile(archive_zip) as source:
            matches = [item for item in source.infolist() if item.filename == member_name]
            require(len(matches) == 1, "image archive member must occur exactly once")
            member = matches[0]
            require(member.orig_filename == member_name and not member.is_dir() and not member.flag_bits & 1
                    and stat.S_IFMT(member.external_attr >> 16) in {0, stat.S_IFREG}
                    and member.file_size == PINNED_RUNTIME["archive_bytes"], "unsafe or mis-sized image archive member")
            total = 0
            with source.open(member) as src, archive.open("xb") as dst:
                while block := src.read(1024 * 1024):
                    total += len(block)
                    require(total <= PINNED_RUNTIME["archive_bytes"], "expanded image archive exceeds pinned length")
                    dst.write(block)
        archive.chmod(0o444)
        verified_file(archive, byte_count=PINNED_RUNTIME["archive_bytes"], sha256=PINNED_RUNTIME["archive_sha256"],
                      receipt=receipt, label="inner_archive_before_load")
        # Strip API credentials from all Docker and later probe environments.
        env = {key: value for key, value in os.environ.items() if key not in {"GH_TOKEN", "GITHUB_TOKEN"}}
        env["GOMAXPROCS"] = "1"
        _, version_raw = command(["docker", "version", "--format", "{{json .Server}}"], out=out,
                                 log=receipt["commands"], name="docker_server", env=env)
        version = json.loads(version_raw)
        require(version["Os"] == "linux" and version["Arch"] == "amd64", "Docker daemon platform differs")
        code, _ = command(["docker", "image", "inspect", PINNED_RUNTIME["image_id"]], out=out,
                          log=receipt["commands"], name="image_before_load", env=env, allow_failure=True)
        require(code != 0, "fresh materialization requires the preserved image to be absent before load")
        receipt["checks"]["image_absent_before_load"] = True
        command(["docker", "image", "load", "--input", str(archive)], out=out,
                log=receipt["commands"], name="docker_load", env=env, timeout=180)
        _, inspected_raw = command(["docker", "image", "inspect", PINNED_RUNTIME["image_id"]], out=out,
                                   log=receipt["commands"], name="image_after_load", env=env)
        inspected = json.loads(inspected_raw)
        require(isinstance(inspected, list) and len(inspected) == 1
                and inspected[0]["Id"] == PINNED_RUNTIME["image_id"]
                and inspected[0]["Os"] == "linux" and inspected[0]["Architecture"] == "amd64",
                "loaded image identity or platform differs")
        write_new(out / "IMAGE_INSPECT_AFTER_LOAD.json", inspected)
        verified_file(archive, byte_count=PINNED_RUNTIME["archive_bytes"], sha256=PINNED_RUNTIME["archive_sha256"],
                      receipt=receipt, label="inner_archive_after_load")
        receipt["checks"]["load_identity_and_platform_equal"] = True
        receipt["status"] = "COMPLETE"
    except Exception as exc:
        receipt["errors"].append(type(exc).__name__ + ": " + str(exc))
    finally:
        receipt["finished_utc"] = now()
        write_new(out / "MATERIALIZATION_RECEIPT.json", receipt)
    require(receipt["status"] == "COMPLETE", "materialization failed; see " + str(out / "MATERIALIZATION_RECEIPT.json"))
    return receipt


def check_controls(out, expected_command):
    resource = read_json(out / "PROBE_RESOURCES.json")
    require(resource["status"] == "COMPLETE" and resource["reason"] is None and resource["exit_code"] == 0
            and resource["budget"] == PROBE_BUDGET and resource["command"] == expected_command
            and type(resource["samples"]) is int and resource["samples"] > 0, "control wrapper did not complete")
    for key, cap in (("wall_seconds", 90), ("cpu_seconds", 60), ("aggregate_peak_rss_mb", 2048)):
        value = resource[key]
        require(type(value) in {int, float} and math.isfinite(value) and 0 <= value <= cap,
                "control resource value differs: " + key)
    summary = read_json(out / "controls/ENGINEERING_RESULT.json")
    require(summary["all_ok"] is True and summary["scope"] == "SYNTHETIC_DEPLOYMENT_ENGINEERING"
            and summary["image"]["id"] == PINNED_RUNTIME["image_id"]
            and summary["image"]["ref_requested"] == PINNED_RUNTIME["image_id"]
            and set(summary["cases"]) == set(FAULTS), "controls did not use the preserved image")
    for key in ("solver_executed", "target_executed", "real_model_used", "production_admissible"):
        require(summary[key] is False, "unexpected control scope: " + key)
    for kind, (reason, budget, workers) in FAULTS.items():
        small = summary["cases"][kind]
        case = read_json(out / "controls" / kind / "output/FAULT_RESULT.json")
        require(small["all_ok"] is True and small["container_returncode"] == 0
                and small["surviving_group_members"] == [], "control summary failed: " + kind)
        require(read_json(out / "controls" / kind / "BOUNDARY_RESULT.json")["all_ok"] is True,
                "control boundary failed: " + kind)
        require(case["schema"] == "p35-launcher-resource-fault-v1" and case["case"] == kind
                and case["all_ok"] is True and case["wrapper_returncode"] != 0
                and case["wrapper_sha256"] == DEPENDENCIES["audit/run_bounded_agg.py"]
                and case["resource_log"]["status"] == "INCOMPLETE"
                and case["resource_log"]["budget"] == budget
                and case["resource_log"]["reason"].startswith(reason)
                and len(case["worker_identities"]["workers"]) == workers
                and case["surviving_group_members"] == [] and case["surviving_recorded_workers"] == []
                and case["target_executed"] is False and case["solver_executed"] is False,
                "fault or cleanup witness failed: " + kind)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    args = parser.parse_args()
    out, scratch = fresh_paths(args.out, args.scratch)
    out.mkdir(parents=True, mode=0o700, exist_ok=False)
    receipt = {"schema": "p35-materialized-runtime-controls-v2", "prior_failed_run_id": 50518462616, "status": "INCOMPLETE",
               "scope": "FIXED_RUNTIME_MATERIALIZATION_AND_DUMMY_CONTROLS", **dict(PINNED_RUNTIME),
               "independence": "SAME_MODEL_SEPARATE_CODE_PATH_ENGINEERING",
               "solver_executed": False, "target_executed": False, "real_model_used": False,
               "production_authorized": False, "retries": 0, "started_utc": now(), "commands": [], "errors": [],
               "probe_budget": PROBE_BUDGET,
               "resource_note": "Outer probe limits cover its host process group; per-case wrappers run inside the image. Docker daemon transfer/load is outside those aggregate CPU/RAM totals."}
    write_new(out / "STARTED.json", receipt)
    loaded = False
    env = {key: value for key, value in os.environ.items() if key not in {"GH_TOKEN", "GITHUB_TOKEN"}}
    env["GOMAXPROCS"] = "1"
    receipt["host_docker_runtime_environment"] = {"GOMAXPROCS": "1"}
    try:
        context = {key: os.environ.get(key) for key in
                   ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_REF",
                    "GITHUB_EVENT_NAME", "GITHUB_WORKFLOW", "GITHUB_JOB", "RUNNER_NAME", "RUNNER_OS", "RUNNER_ARCH")}
        receipt["github_job_context"] = context
        require(os.environ.get("GITHUB_ACTIONS") == "true" and context["GITHUB_REPOSITORY"] == REPOSITORY
                and context["GITHUB_RUN_ATTEMPT"] == "1" and context["GITHUB_EVENT_NAME"] == "push"
                and str(context["GITHUB_REF"]).startswith("refs/heads/chatgpt/p35-runtime-materialize-")
                and re.fullmatch(r"[1-9][0-9]*", str(context["GITHUB_RUN_ID"]))
                and int(context["GITHUB_RUN_ID"]) != PINNED_RUNTIME["artifact_run_id"],
                "control proof requires its separate first-attempt Actions job")
        loaded_receipt = materialize(out=out / "materialize", scratch=scratch)
        loaded = True
        require(loaded_receipt["source_commit"] == context["GITHUB_SHA"], "checkout differs from Actions source")
        receipt.update({key: loaded_receipt[key] for key in ("source_commit", "source_sha256")})
        manifest = HERE / "MATERIALIZE_ENGINEERING_MANIFEST.json"
        require(read_json(manifest)["resource_budget"] == PROBE_BUDGET, "registered materializer-v2 host budget changed")
        probe = [sys.executable, "-B", "-I", str(HERE / "docker_fault_probes.py"),
                 "--image", PINNED_RUNTIME["image_id"], "--out", str(out / "controls")]
        bounded = [sys.executable, "-B", "-I", str(ROOT / "audit/run_bounded_agg.py"),
                   "--manifest", str(manifest), "--log", str(out / "PROBE_RESOURCES.json"), "--", *probe]
        code, _ = command(bounded, out=out, log=receipt["commands"], name="bounded_dummy_controls",
                          timeout=110, env=env, allow_failure=True)
        receipt["controls"] = check_controls(out, probe)
        require(code == 0, "bounded dummy controls returned nonzero")
        require(frozen_source() == {key: receipt[key] for key in ("source_commit", "source_sha256")},
                "source changed during controls")
        receipt["status"] = "COMPLETE"
    except Exception as exc:
        receipt["errors"].append(type(exc).__name__ + ": " + str(exc))
    finally:
        if loaded:
            try:
                # This dedicated job required the exact image to be absent before
                # loading; no unrelated image/container is selected for cleanup.
                _, raw = command(["docker", "ps", "-aq", "--no-trunc", "--filter",
                                  "ancestor=" + PINNED_RUNTIME["image_id"]], out=out,
                                 log=receipt["commands"], name="remaining_control_containers", env=env)
                survivors = raw.decode().split()
                require(all(re.fullmatch(r"[0-9a-f]{64}", item) for item in survivors), "invalid container identity")
                receipt["remaining_control_containers"] = survivors
                if survivors:
                    receipt["status"] = "INCOMPLETE"
                    receipt["errors"].append("control containers remained; cleanup requested without retry")
                    command(["docker", "rm", "--force", *survivors], out=out,
                            log=receipt["commands"], name="failed_control_cleanup", env=env)
            except Exception as exc:
                receipt["status"] = "INCOMPLETE"
                receipt["errors"].append(type(exc).__name__ + ": " + str(exc))
        receipt["finished_utc"] = now()
        receipt["retained_files_sha256"] = {str(path.relative_to(out)): digest(path)
                                             for path in sorted(out.rglob("*")) if path.is_file()}
        write_new(out / "CONTROL_PROOF.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("status", "image_id", "errors")}), flush=True)
    return 0 if receipt["status"] == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
