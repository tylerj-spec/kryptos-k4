#!/usr/bin/env python3
"""One public C0051 packaging replay; no fresh power, truth/seed or target access.

This is separate from the 201-input launcher. It stages the same exact 22 source
paths and real pinned model, runs the unchanged full P33 runner on one spent
rehearsal input, then verifies all eight saved witnesses, the classifier, the
complete old answer and the independent saved-score recount. No input ID or
ciphertext override is offered. Source must be committed before execution.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit/p35/draft_implementation"))
import launch as L
import p35_pipeline as P
import p35_reference as R

FIXTURE_ID = "C0051"
CHALLENGES = ROOT / "audit/p33/acceptance/rehearsal-1/challenges.json"
ANSWERS = ROOT / "audit/p33/acceptance/rehearsal-1/answers.json"
SCORE_SCRIPT = ROOT / "audit/p35/score_recount_20261219/score_recount.py"
BUDGET_FILE = HERE / "REAL_MODEL_SMOKE_BUDGET.json"
SCORE_BUDGET_FILE = HERE / "REAL_MODEL_SMOKE_SCORE_BUDGET.json"
MODEL_BUDGET_FILE = HERE / "MODEL_PREPARATION_BUDGET_DRAFT.json"
SOLVE_BUDGET = {"max_wall_seconds": 600, "max_cpu_seconds": 600, "max_ram_mb": 12288}
SCORE_BUDGET = {"max_wall_seconds": 300, "max_cpu_seconds": 300, "max_ram_mb": 2048}
MODEL_BUDGET = {"max_wall_seconds": 3600, "max_cpu_seconds": 7200, "max_ram_mb": 8192}
SCOPE = "PUBLIC_SINGLE_FIXTURE_PACKAGING_REPLAY"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write_new(path, value):
    P.write_new(path, value)


def read_json(path):
    return P.parse(Path(path).read_bytes())


def source_receipts():
    paths = [Path(__file__), HERE / "launch.py", L.PIPE, L.PIPE.parent / "p35_reference.py",
             SCORE_SCRIPT, BUDGET_FILE, SCORE_BUDGET_FILE, MODEL_BUDGET_FILE,
             ROOT / ".github/workflows/p35-real-model-smoke.yml"]
    return {str(path.relative_to(ROOT)): L.sha(path) for path in paths}


def prepare_image(base_inspect, out):
    """Pin the pulled base in a new build context; never edit the tracked Dockerfile."""
    base_raw = Path(base_inspect).read_bytes()
    values = P.parse(base_raw)
    require(isinstance(values, list) and len(values) == 1, "exactly one inspected base image required")
    base = values[0]
    require(re.fullmatch(r"sha256:[0-9a-f]{64}", base.get("Id", "")), "invalid base image ID")
    digests = [value for value in base.get("RepoDigests", [])
               if re.fullmatch(r"(?:docker.io/library/)?python@sha256:[0-9a-f]{64}", value)]
    require(len(digests) == 1, "one authenticated local Python repository digest required")
    dockerfile = (HERE / "Dockerfile").read_text()
    require(dockerfile.splitlines().count("FROM python:3.11-slim-bookworm") == 1,
            "unexpected tracked Dockerfile base declaration")
    pinned = dockerfile.replace("FROM python:3.11-slim-bookworm", "FROM " + digests[0])
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / "Dockerfile").write_text(pinned)
    shutil.copyfile(HERE / "requirements.txt", out / "requirements.txt")
    (out / "BASE_IMAGE_INSPECT.json").write_bytes(base_raw)
    write_new(out / "BUILD_CONTEXT_RECEIPT.json", {
        "scope": SCOPE, "production_admissible": False,
        "base_requested": "python:3.11-slim-bookworm", "base_image_id": base["Id"],
        "base_repository_digest_used_in_from": digests[0],
        "base_inspect_sha256": P.digest(base_raw), "dockerfile_source_sha256": L.sha(HERE / "Dockerfile"),
        "dockerfile_used_sha256": L.sha(out / "Dockerfile"),
        "requirements_sha256": L.sha(out / "requirements.txt"),
        "source_receipts": source_receipts(), "solver_executed": False, "target_executed": False})


def frozen_source_pins():
    raw = (ROOT / "audit/p33/PROTOCOL.sha256").read_bytes()
    require(P.digest(raw) == P.PROTOCOL_SHA, "original protocol hash changed")
    pins = {}
    for line in raw.decode("ascii").splitlines():
        value, path = line.split(maxsplit=1)
        path = path.lstrip("*")
        require(path not in pins and re.fullmatch(r"[0-9a-f]{64}", value), "invalid protocol entry")
        pins[path] = value
    require(len(pins) == 21, "original protocol must contain 21 entries")
    pins["audit/p33/PROTOCOL.sha256"] = P.PROTOCOL_SHA
    path_digest = P.digest(("\n".join(sorted(pins)) + "\n").encode("ascii"))
    require(path_digest == P.PATHS_SHA, "22-file source path allowlist changed")
    return pins


def stage_single_fixture(stage, model):
    pins = frozen_source_pins()
    require(L.sha(model) == P.MODEL_SHA, "registered order-six model hash mismatch")
    challenges_raw = CHALLENGES.read_bytes()
    original = P.parse(challenges_raw)
    require(original.get("menu") == P.MENU, "original public rehearsal menu changed")
    matches = [row for row in original["challenges"] if row["id"] == FIXTURE_ID]
    require(len(matches) == 1, "public rehearsal must contain exactly one C0051")
    ciphertext = matches[0]["ciphertext"]
    P.synthetic_ct(ciphertext)  # Enforces 97 A-Z and refuses the canonical target digest.
    one_input = {"menu": P.MENU, "challenges": [{"id": FIXTURE_ID, "ciphertext": ciphertext}]}
    require(read_json(BUDGET_FILE)["resource_budget"] == SOLVE_BUDGET, "smoke solve budget changed")
    stage = Path(stage)
    stage.mkdir(parents=True, exist_ok=False)
    P.copy_pinned_files(ROOT, stage / "source", pins)
    P.copy_pinned_files(ROOT, stage / "monitor", {"audit/run_bounded_agg.py": P.WRAPPER_SHA})
    write_new(stage / "inputs/challenges.json", one_input)
    write_new(stage / "inputs/resources.json", read_json(BUDGET_FILE))
    receipt = {"scope": SCOPE, "fixture_id": FIXTURE_ID, "n_inputs": 1,
               "fresh_power_claimed": False, "target_executed": False,
               "original_challenges_path": str(CHALLENGES.relative_to(ROOT)),
               "original_challenges_sha256": P.digest(challenges_raw),
               "original_answers_path": str(ANSWERS.relative_to(ROOT)),
               "original_answers_sha256": L.sha(ANSWERS),
               "single_fixture_sha256": L.sha(stage / "inputs/challenges.json"),
               "source_protocol_sha256": P.PROTOCOL_SHA, "source_path_list_sha256": P.PATHS_SHA,
               "source_pins": pins, "wrapper_sha256": P.WRAPPER_SHA,
               "model_sha256": P.MODEL_SHA, "budget_sha256": L.sha(stage / "inputs/resources.json"),
               "retained_input_fields": ["id", "ciphertext"], "solver_truth_or_seed_read": False}
    write_new(stage / "STAGING_RECEIPT.json", receipt)
    return receipt, one_input


def check_resources(path, budget):
    value = read_json(path)
    require(value.get("status") == "COMPLETE" and value.get("exit_code") == 0,
            "phase incomplete: " + str(path))
    require(value.get("budget") == budget and value.get("wrapper") == "audit/run_bounded_agg.py",
            "resource manifest/wrapper mismatch: " + str(path))
    for key, limit in (("wall_seconds", "max_wall_seconds"), ("cpu_seconds", "max_cpu_seconds"),
                       ("aggregate_peak_rss_mb", "max_ram_mb")):
        measured = R.number(value.get(key))
        require(0 <= measured <= budget[limit], "phase resource limit exceeded: " + key)
    return value


def verify_one(stage, output, staging_receipt):
    input_raw = (stage / "inputs/challenges.json").read_bytes()
    input_doc = P.parse(input_raw)
    require(input_doc["challenges"][0]["id"] == FIXTURE_ID and len(input_doc["challenges"]) == 1,
            "single fixture changed")
    raw = (output / "run/features.jsonl").read_bytes()
    lines = raw.splitlines()
    require(len(lines) == 1 and bool(lines[0].strip()), "exactly one complete feature row required")
    feature = P.parse(lines[0])
    require(feature["id"] == FIXTURE_ID and set(feature["cands"]) == R.FEATURE_NAMES,
            "full eight-family menu/fixture ID changed")
    require(set(feature["secs"]) == R.FEATURE_NAMES, "complete timing menu required")
    reported_cpu = sum(R.number(value) for value in feature["secs"].values())
    require(all(value >= 0 for value in feature["secs"].values()) and reported_cpu <= 300,
            "original 300 reported CPU-second per-case cap exceeded")
    answers = read_json(output / "run/answers.json")
    require(answers.get("schema") == "p33-answers-v1" and answers.get("solver") == "p33-solver-v2"
            and answers.get("c_star") == .5, "original answer schema/solver/confidence changed")
    for key, expected in (("challenges_sha256", P.digest(input_raw)), ("features_sha256", P.digest(raw)),
                          ("protocol_sha256", P.PROTOCOL_SHA), ("cal_sha256", P.CAL_SHA)):
        require(answers.get(key) == expected, "new answer provenance mismatch: " + key)
    cal_path = stage / "source/audit/p33/solver/CAL.json"
    require(L.sha(cal_path) == P.CAL_SHA, "calibration pin changed")
    expected_answer = R.classifier_reference(feature, read_json(cal_path))
    require(answers["answers"] == [expected_answer], "independent classifier disagreement")
    witnesses = []
    ciphertext = input_doc["challenges"][0]["ciphertext"]
    for name in sorted(R.FEATURE_NAMES):
        candidate = feature["cands"][name]
        family = {"D1W": "D1", "D1O": "D1", "D4O": "D4"}.get(name, name)
        require(candidate["family"] == family, "feature/family mismatch")
        predicted, rows = R.forward_witness(candidate, ciphertext)
        witnesses.append({"feature": name, "family": family, "positions_verified": len(rows),
                          "ciphertext_sha256": P.digest(predicted.encode("ascii")),
                          "candidate_sha256": P.digest(P.encode(candidate)), "rows": rows})
    old_raw = ANSWERS.read_bytes()  # Parsed for comparison only after the new outputs exist.
    require(P.digest(old_raw) == staging_receipt["original_answers_sha256"], "old public answers changed")
    old = P.parse(old_raw)
    require(old.get("schema") == "p33-answers-v1" and old.get("solver") == "p33-solver-v2"
            and old.get("c_star") == .5 and old.get("protocol_sha256") == P.PROTOCOL_SHA
            and old.get("cal_sha256") == P.CAL_SHA
            and old.get("challenges_sha256") == staging_receipt["original_challenges_sha256"],
            "original public answer provenance does not match the committed rehearsal inputs/protocol")
    old_matches = [row for row in old["answers"] if row["id"] == FIXTURE_ID]
    require(len(old_matches) == 1, "exactly one original C0051 answer required")
    require(old_matches[0] == expected_answer, "complete original public answer did not reproduce")
    return {"scope": SCOPE, "fixture_id": FIXTURE_ID, "n_inputs": 1, "n_feature_witnesses": len(witnesses),
            "all_witnesses_valid": True, "complete_original_answer_equal": True,
            "original_answer_fields_compared": sorted(old_matches[0]),
            "global_answer_document_metadata_compared_to_new_inputs_separately": True,
            "original_answers_sha256": P.digest(old_raw), "new_answers_sha256": L.sha(output / "run/answers.json"),
            "features_sha256": P.digest(raw), "reported_case_cpu_seconds": reported_cpu,
            "classifier_reference_equal": True, "witnesses": witnesses,
            "fresh_power_claimed": False, "target_executed": False, "truth_or_seed_read": False}


def smoke(args):
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    stage, worker_out = out / "stage", out / "solver_output"
    worker_out.mkdir()
    receipt = {"schema": "p35-single-public-fixture-replay-v1", "scope": SCOPE,
               "status": "INCOMPLETE", "fixture_id": FIXTURE_ID, "started_utc": L.now(),
               "fresh_power_claimed": False, "production_admissible": False, "target_executed": False,
               "truth_or_seed_read": False, "retries": 0, "worker_count": 4,
               "source_receipts": source_receipts(), "errors": []}
    try:
        head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"],
                               capture_output=True, text=True, check=True).stdout.strip()
        require(re.fullmatch(r"[0-9a-f]{40}", head) and not dirty,
                "smoke source must be committed in a clean checkout before execution")
        receipt["source_commit"] = head
        require(read_json(MODEL_BUDGET_FILE)["resource_budget"] == MODEL_BUDGET, "model phase budget changed")
        receipt["model_preparation_resources"] = check_resources(args.model_resources, MODEL_BUDGET)
        shutil.copyfile(args.model_resources, out / "MODEL_PREPARATION_RESOURCES.json")
        context = Path(args.image_context)
        build = read_json(context / "BUILD_CONTEXT_RECEIPT.json")
        require(build["scope"] == SCOPE and build["dockerfile_used_sha256"] == L.sha(context / "Dockerfile")
                and build["requirements_sha256"] == L.sha(context / "requirements.txt")
                and build["base_inspect_sha256"] == L.sha(context / "BASE_IMAGE_INSPECT.json"),
                "image build context changed")
        receipt["image_build"] = build
        shutil.copytree(context, out / "image_build_context")
        receipt["image"] = L.resolve_image(args.image)
        receipt["staging"], _ = stage_single_fixture(stage, args.model)
        receipt["boundary"] = L.boundary_checks(stage, args.model, worker_out, receipt["image"]["id"])
        write_new(out / "BOUNDARY_RESULT.json", receipt["boundary"])
        require(receipt["boundary"]["all_ok"], "corrected deployment boundary failed")
        name = f"p35-one-fixture-{os.getpid()}"
        command = L.docker_base(stage, args.model, worker_out, receipt["image"]["id"])
        command[3:3] = ["--name", name]
        command += ["python3", "-B", "-I", "/m/audit/run_bounded_agg.py", "--manifest", "/in/resources.json",
                    "--log", "/out/resources.json", "--", "python3", "-B", "-I",
                    "/w/audit/p33/solver/run_frozen.py", "/in/challenges.json", "/out/run",
                    "--lm6", "/model/lm6.bin", "--procs", "4"]
        receipt["solver_command"] = command
        receipt["solver_started_utc"] = L.now()
        stop = threading.Event()
        thread = threading.Thread(target=L.heartbeat, args=(stop, name, out / "heartbeat.jsonl", time.time()),
                                  daemon=True)
        thread.start()
        try:
            with (out / "solver_stdout.txt").open("x") as stdout, (out / "solver_stderr.txt").open("x") as stderr:
                result = L.run(command, stdout=stdout, stderr=stderr, text=True, timeout=660)
        finally:
            stop.set()
            thread.join(timeout=5)
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, text=True, timeout=10)
        receipt["solver_finished_utc"] = L.now()
        receipt["solver_exit_code"] = result.returncode
        require(result.returncode == 0, "frozen runner/container returned nonzero")
        receipt["solver_resources"] = check_resources(worker_out / "resources.json", SOLVE_BUDGET)
        verification = verify_one(stage, worker_out, receipt["staging"])
        write_new(out / "INDEPENDENT_WITNESSES_AND_REPRODUCTION.json", verification)
        receipt["verification_sha256"] = L.sha(out / "INDEPENDENT_WITNESSES_AND_REPRODUCTION.json")
        require(read_json(SCORE_BUDGET_FILE)["resource_budget"] == SCORE_BUDGET, "score phase budget changed")
        score_command = [sys.executable, "-B", "-I", ROOT / "audit/run_bounded_agg.py", "--manifest", SCORE_BUDGET_FILE,
                         "--log", out / "SCORE_RECOUNT_RESOURCES.json", "--", sys.executable, "-B", "-I",
                         SCORE_SCRIPT, "--features", worker_out / "run/features.jsonl", "--model", args.model,
                         "--expected-count", "1", "--report", out / "SCORE_RECOUNT.json"]
        receipt["score_command"] = [str(value) for value in score_command]
        with (out / "score_stdout.txt").open("x") as stdout, (out / "score_stderr.txt").open("x") as stderr:
            score_result = L.run(score_command, stdout=stdout, stderr=stderr, text=True, timeout=330)
        receipt["score_exit_code"] = score_result.returncode
        require(score_result.returncode == 0, "independent saved-score recount failed")
        receipt["score_resources"] = check_resources(out / "SCORE_RECOUNT_RESOURCES.json", SCORE_BUDGET)
        score = read_json(out / "SCORE_RECOUNT.json")
        require(score["status"] == "PASS" and score["counts"]["expected_rows"] == 1
                and score["counts"]["scores_within_bound"] == 1 and score["counts"]["failed_rows"] == 0
                and score["input"]["sha256"] == L.sha(worker_out / "run/features.jsonl")
                and score["model"]["sha256"] == P.MODEL_SHA, "score report does not bind this exact output/model")
        receipt["status"] = "COMPLETE"
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        receipt["errors"].append(type(exc).__name__ + ": " + str(exc))
    finally:
        receipt["finished_utc"] = L.now()
        receipt["retained_artifacts"] = {
            str(path.relative_to(out)): L.sha(path) for path in sorted(out.rglob("*")) if path.is_file()}
        write_new(out / "SMOKE_RECEIPT.json", receipt)
    print(json.dumps({"status": receipt["status"], "scope": SCOPE, "fixture_id": FIXTURE_ID,
                      "errors": receipt["errors"], "target_executed": False}), flush=True)
    return 0 if receipt["status"] == "COMPLETE" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    image = commands.add_parser("prepare-image")
    image.add_argument("--base-inspect", required=True)
    image.add_argument("--out", required=True)
    run = commands.add_parser("run")
    for key in ("model", "image", "image-context", "model-resources", "out"):
        run.add_argument("--" + key, required=True)
    args = parser.parse_args()
    if args.command == "prepare-image":
        prepare_image(args.base_inspect, args.out)
        return 0
    return smoke(args)


if __name__ == "__main__":
    raise SystemExit(main())
