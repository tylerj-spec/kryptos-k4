#!/usr/bin/env python3
"""Preserve a fixed runtime image and attest one public replay after reload.

No ciphertext, target, seed or solver choice is accepted here. The already
successful smoke did not export its custom image. This separate preparation
retains the new image bytes, reloads those exact bytes, and binds the public
C0051 packaging replay to the retained image before production adoption.
"""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import real_model_smoke as smoke

BASE = "python@sha256:239247b4474bd06f64928957080b8b3f0e6b889288c1d1c9cbe77ad489628254"
SCOPE = "RUNTIME_ARTIFACT_PREPARATION_AND_PUBLIC_REPLAY_ONLY"


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        while block := f.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def command(argv, log, timeout=180):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    log.append({"argv": argv, "exit_code": result.returncode,
                "stdout": result.stdout, "stderr": result.stderr})
    require(result.returncode == 0, "runtime command failed: " + argv[0])
    return result.stdout


def checked_source():
    head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    dirty = subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain"], text=True).strip()
    require(re.fullmatch(r"[0-9a-f]{40}", head) and not dirty,
            "committed clean source required")
    paths = [Path(__file__), HERE / "Dockerfile", HERE / "requirements.txt",
             HERE / "real_model_smoke.py", HERE / "launch.py",
             ROOT / ".github/workflows/p35-runtime-artifact.yml"]
    return head, {str(p.relative_to(ROOT)): digest(p) for p in paths}


def build(out):
    head, pins = checked_source()
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    log = []
    receipt = {"schema": "p35-runtime-artifact-v1", "scope": SCOPE, "status": "INCOMPLETE",
               "source_commit": head, "source_sha256": pins, "base": BASE,
               "target_executed": False, "production_authorized": False, "retries": 0,
               "started_utc": smoke.L.now(), "commands": log, "errors": []}
    try:
        command(["docker", "pull", BASE], log)
        base_raw = command(["docker", "image", "inspect", BASE], log)
        (out / "BASE_IMAGE_INSPECT.json").write_text(base_raw)
        smoke.prepare_image(out / "BASE_IMAGE_INSPECT.json", out / "image_context")
        context = json.loads((out / "image_context/BUILD_CONTEXT_RECEIPT.json").read_text())
        require(context["base_repository_digest_used_in_from"] == BASE, "pinned base differs")
        tag = "p35-runtime:retained-public-replay"
        command(["docker", "build", "--pull=false", "-t", tag, str(out / "image_context")], log, 300)
        initial = json.loads(command(["docker", "image", "inspect", tag], log))
        require(len(initial) == 1 and re.fullmatch(r"sha256:[0-9a-f]{64}", initial[0]["Id"]),
                "invalid built image identity")
        image_id = initial[0]["Id"]
        smoke.write_new(out / "IMAGE_INSPECT_BEFORE_SAVE.json", initial)
        tar = out / "runtime_image.tar"
        command(["docker", "image", "save", "--output", str(tar), image_id], log, 180)
        archive = out / "runtime_image.tar.gz"
        with tar.open("rb") as src, archive.open("xb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=6) as dst:
                shutil.copyfileobj(src, dst, 1024 * 1024)
        tar.unlink()  # The exact compressed archive is retained; never discard a failed run directory.
        archive_sha = digest(archive)
        command(["docker", "image", "rm", tag], log)
        absent = subprocess.run(["docker", "image", "inspect", image_id], capture_output=True, text=True)
        log.append({"argv": ["docker", "image", "inspect", image_id], "exit_code": absent.returncode,
                    "stdout": absent.stdout, "stderr": absent.stderr, "expected_absent": True})
        require(absent.returncode != 0, "saved image was not removed before load proof")
        command(["docker", "image", "load", "--input", str(archive)], log, 180)
        restored = json.loads(command(["docker", "image", "inspect", image_id], log))
        require(len(restored) == 1 and restored[0]["Id"] == image_id, "reloaded image ID differs")
        require(digest(archive) == archive_sha, "image archive changed during reload")
        smoke.write_new(out / "IMAGE_INSPECT_AFTER_LOAD.json", restored)
        receipt.update({"status": "READY_FOR_PUBLIC_REPLAY", "image_id": image_id,
                        "archive": archive.name, "archive_sha256": archive_sha,
                        "archive_bytes": archive.stat().st_size, "load_identity_equal": True,
                        "build_context_receipt_sha256": digest(out / "image_context/BUILD_CONTEXT_RECEIPT.json")})
    except Exception as exc:
        receipt["errors"].append(type(exc).__name__ + ": " + str(exc))
    finally:
        receipt["finished_utc"] = smoke.L.now()
        smoke.write_new(out / "IMAGE_READY.json", receipt)
    print(json.dumps({key: receipt.get(key) for key in ("status", "image_id", "archive_sha256", "errors")}), flush=True)
    return 0 if receipt["status"] == "READY_FOR_PUBLIC_REPLAY" else 1


def attest(out, replay):
    head, pins = checked_source()
    out, replay = Path(out).resolve(), Path(replay).resolve()
    ready = smoke.read_json(out / "IMAGE_READY.json")
    run = smoke.read_json(replay / "SMOKE_RECEIPT.json")
    require(ready["status"] == "READY_FOR_PUBLIC_REPLAY" and ready["scope"] == SCOPE,
            "runtime preparation is incomplete")
    require(ready["source_commit"] == head and ready["source_sha256"] == pins, "source changed after build")
    require(ready["base"] == BASE and ready["load_identity_equal"] is True, "runtime identity unproved")
    require(ready["archive"] == "runtime_image.tar.gz", "unexpected archive path")
    archive = out / ready["archive"]
    require(digest(archive) == ready["archive_sha256"] and archive.stat().st_size == ready["archive_bytes"],
            "retained image archive differs")
    require(run["status"] == "COMPLETE" and run["fixture_id"] == "C0051"
            and run["source_commit"] == head and run["image"]["id"] == ready["image_id"]
            and run["target_executed"] is False and run["truth_or_seed_read"] is False,
            "public replay did not complete on the retained image")
    for relative, expected in run["retained_artifacts"].items():
        path = Path(relative)
        require(not path.is_absolute() and ".." not in path.parts and digest(replay / path) == expected,
                "replay artifact hash mismatch")
    result = {"schema": "p35-preserved-runtime-attestation-v1", "scope": SCOPE,
              "status": "READY_FOR_INDEPENDENT_ADOPTION_REVIEW", "source_commit": head,
              "image_id": ready["image_id"], "archive_sha256": ready["archive_sha256"],
              "archive_bytes": ready["archive_bytes"], "base": BASE,
              "public_replay_receipt_sha256": digest(replay / "SMOKE_RECEIPT.json"),
              "public_replay_fixture": "C0051", "complete_public_replay": True,
              "target_executed": False, "production_authorized": False,
              "note": "Artifact ZIP identity and storage locator must be bound after upload. No target access is enabled."}
    smoke.write_new(out / "RUNTIME_ATTESTATION.json", result)
    print(json.dumps(result), flush=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", required=True)
    a = sub.add_parser("attest")
    a.add_argument("--out", required=True)
    a.add_argument("--replay", required=True)
    args = parser.parse_args()
    return build(args.out) if args.command == "build" else attest(args.out, args.replay)


if __name__ == "__main__":
    raise SystemExit(main())
