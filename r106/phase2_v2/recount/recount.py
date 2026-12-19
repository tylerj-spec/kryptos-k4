#!/usr/bin/env python3
"""Independent post-freeze final R106 development recount; no optimizer imports."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core as c
import git_records as f
from records import FULL_FILES, Ledger, ROLES

LABEL = "SAME_MODEL_SEPARATE_CODE_PATH_RECOUNT"
BASE, AUDIT, ROOT = f.BASE, f.AUDIT, f.ROOT
CHALLENGE_PATH = "r106/phase2/inputs/challenges.json"
CHALLENGE_SHA = "99410cf7e26d6e79ae8b35e99cfa840b07fb3633c5867e0e316c7f41e5a06dce"
TRUTH_PATH = "r106/phase2/public_truth/TRUTH.json"
TRUTH_SHA = "a07a9c20c7b691d372ad3dba5817ca724e5ce9e315adaf6efa8f375cca4cbd2e"
MODEL_PATH = "k4kit/data/quad_log10.f32"
KERNEL_SHA = "782c3525a828760b8dcf5c8404b0a12ba95d83c7f875a4e2755eac01278c2b6f"
REFERENCE_SHA = "24f5b2db2ecf09034bbbb9a64850d752e893244111d12928901bbf2a3027ad37"
METHOD_REVIEW_SHA = "cbfe2aad8d490f0b5f1484c35e67ac6f7641bf43da5a6fba9f9cb53e934eae74"
REGISTRATION_README_SHA = "45318b16c3d9ca39f4ca69e6e93a1eb6beb28655ab4e8abb30b64128aa8cb16f"
RUNTIME = {"python_version": "3.12.16", "numpy_version": "2.3.5", "system": "Linux", "machine": "x86_64", "byteorder": "little"}
SOURCE_FILES = {BASE + name for name in (
    "protocol3.py", "retention3.py", "search3.py", "controls3.py", "jobs3.py", "freeze3.py",
    "evaluate3.py", "test_engineering3.py", "SCHEMA.md", "IMPLEMENTATION.md", "ENVIRONMENT.json",
    "QA_MANIFEST.json", "ENGINEERING_QA.json", "EVALUATION_QA.json", "REGISTRATION.json", "README.md")}
SOURCE_FILES |= {"r106/kernel106.py", "r106/reference106.py", "audit/run_bounded_agg.py"}
INPUTS = {CHALLENGE_PATH: CHALLENGE_SHA, MODEL_PATH: c.MODEL_SHA}
TRUTH = {TRUTH_PATH: TRUTH_SHA}
CASE_FILES = set(FULL_FILES) | {"OUTER_BLOCKS.jsonl", "PROGRESS.json", "CASE_RESULT.json", "CASE_STARTED.json",
                              "RESOURCES.json", "STDOUT.txt", "STDERR.txt"}
OUTPUTS = {"joint": "joint_v2/", "evaluation": "evaluation_v2/"}
OUTPUT_MANIFESTS = {"joint": "JOINT_OUTPUTS.sha256", "evaluation": "EVALUATION_OUTPUTS.sha256"}
BUDGETS = {"joint": (1800, 1800, 2048), "evaluation": (300, 300, 2048)}
COUNT_FIELDS = ("kernel_proposals", "proposal_types", "accepted_types", "acceptance_words",
                "outer_decisions", "outer_accepted", "global_improvements")
ACCOUNT_FIELDS = ("worker_serialized_bytes", "external_log_bytes_observed", "full_state_rows", "reserved_full_state_rows",
                  "write_calls", "bytes_by_file", "writes_by_file")
CONTROL_COUNTS = {"lag_sign_settings": 20, "initial_states": 80, "proposals": 4480,
                  "independent_scores": 4560, "full_witnesses": 4560, "outer_decisions": 80,
                  "corrupt_primer_rejections": 20, "invalid_lag_rejections": 2, "case_stream_receipts": 440}


def ref(row):
    return {"state_id": row["state_id"], "integer_score": row["integer_score"]}


def timing(value, label):
    c.keys(value, ("wall_seconds", "cpu_seconds"), label)
    for name in value:
        c.metric(value[name], 0, 60, label + " " + name)


def count_object(value, types, outer, improvements, accepted_outer=None):
    c.keys(value, COUNT_FIELDS, "count object")
    for name in ("kernel_proposals", "acceptance_words", "outer_decisions", "outer_accepted", "global_improvements"):
        c.integer(value[name], 0, 864800, name)
    c.same(value["proposal_types"], types, "proposal type counts")
    c.same(value["kernel_proposals"], sum(types), "proposal count")
    c.same(value["acceptance_words"], sum(types), "acceptance word count")
    c.same(value["outer_decisions"], outer, "outer decision count")
    c.same(value["global_improvements"], improvements, "global improvement count")
    c.need(type(value["accepted_types"]) is list and len(value["accepted_types"]) == 4, "accepted type array shape")
    for n, bound in zip(value["accepted_types"], types):
        c.integer(n, 0, bound, "accepted type count")
    c.integer(value["outer_accepted"], 0, outer, "outer accepted count")
    if accepted_outer is not None:
        c.same(value["outer_accepted"], accepted_outer, "independently recounted outer accepts")
        c.same(value["accepted_types"][1], accepted_outer, "primary accepted B decisions")
    elif outer == 0:
        c.same(value["outer_accepted"], 0, "no outer acceptances")


def add_counts(values):
    result = {key: [0] * 4 if key.endswith("_types") else 0 for key in COUNT_FIELDS}
    for value in values:
        for key in result:
            if type(result[key]) is list:
                result[key] = [a + b for a, b in zip(result[key], value[key])]
            else:
                result[key] += value[key]
    return result


def expected_paths(mode):
    prefix = BASE + OUTPUTS[mode]
    outer = {BASE + mode + "_ATTEMPT.json", BASE + mode + "_resources.json"}
    common = {"STARTED.json", "PROGRESS.json", "JOB_RESULT.json"}
    if mode == "joint":
        return (outer | {prefix + name for name in common | {"CONTROLS.json", "CASE_RESULTS.json", "ANSWERS.json"}}
                | {prefix + f"D{i:03d}/" + name for i in range(25) for name in CASE_FILES})
    return outer | {prefix + name for name in common | {"REPORT.json"}}


class Bundle:
    def __init__(self, store, revision, mode, readiness_commit):
        if revision is None:
            raise c.Incomplete("missing " + mode + " output freeze")
        self.store, self.revision, self.mode = store, store.commit(revision), mode
        store.ancestor(readiness_commit, self.revision)
        self.prefix = BASE + OUTPUTS[mode]
        raw = store.blob(self.revision, BASE + OUTPUT_MANIFESTS[mode], 2**20)
        self.manifest_sha, self.pins = c.sha(raw), c.manifest(raw)
        outer = {BASE + mode + "_ATTEMPT.json", BASE + mode + "_resources.json"}
        c.need(all(path.startswith(self.prefix) or path in outer for path in self.pins), "unscoped output manifest path")
        c.same(sorted(self.pins), sorted(store.tree(self.revision, self.prefix) | outer), "complete frozen output inventory")
        resource_path = BASE + mode + "_resources.json"
        raw = store.blob(self.revision, resource_path, 2**20)
        c.need(c.sha(raw) == self.pins[resource_path], "aggregate receipt hash differs")
        store.verified[self.revision + ":" + resource_path] = self.pins[resource_path]
        self.resources = c.parse(raw)
        # Resource failure overrides missing complete outputs and is admitted
        # before any challenge, model or truth bytes are loaded.
        if not f.resource_complete(self.resources, BUDGETS[mode]):
            raise c.Incomplete(mode + " aggregate resource receipt is incomplete/outside its caps")
        c.same(sorted(self.pins), sorted(expected_paths(mode)), "complete output path set")
        for path, digest in self.pins.items():
            c.need(c.sha(store.blob(self.revision, path)) == digest, "frozen output hash differs: " + path)
            store.verified[self.revision + ":" + path] = digest
        self.start, self.result = self.read("STARTED.json"), self.read("JOB_RESULT.json")
        self.claim = self.outer(mode + "_ATTEMPT.json")

    def raw(self, name, limit=64 * 2**20):
        path = self.prefix + name
        c.need(path in self.pins, "unmanifested output requested")
        raw = self.store.blob(self.revision, path, limit)
        c.need(c.sha(raw) == self.pins[path], "frozen output changed")
        return raw

    def read(self, name, limit=2**20):
        return c.parse(self.raw(name, limit))

    def outer(self, name):
        path = BASE + name
        c.need(path in self.pins, "unmanifested outer receipt")
        raw = self.store.blob(self.revision, path, 2**20)
        c.need(c.sha(raw) == self.pins[path], "outer receipt hash differs")
        return c.parse(raw)


def author_gate(store, audit_commit):
    pins = c.parse((HERE / "PINS.json").read_bytes())
    c.keys(pins, ("schema", "status", "registration_commit", "registration_sha256", "source_commit", "review_commit",
                  "readiness_commit", "source_manifest_sha256", "input_manifest_sha256", "truth_manifest_sha256", "note"),
           "frozen author pins")
    c.need(pins["schema"] == "r106-v2-recount-author-pins-v1" and pins["status"] == "ACTUAL_PUBLISHED_FREEZES_PINNED",
           "author freeze pins are unfilled; source-only code cannot run")
    c.same(pins["registration_commit"], f.REGISTRATION, "registration commit")
    c.same(pins["registration_sha256"], f.REGISTRATION_SHA, "registration digest")
    source, review_commit, ready_commit = (store.commit(pins[name]) for name in ("source_commit", "review_commit", "readiness_commit"))
    for before, after in ((f.REGISTRATION, source), (source, review_commit), (review_commit, ready_commit)):
        c.need(before != after, "author admission stages must be separate freezes")
        store.ancestor(before, after)
    store.ancestor(source, audit_commit)
    for name, digest in (("REGISTRATION.json", f.REGISTRATION_SHA), ("README.md", REGISTRATION_README_SHA),
                         ("REGISTRATION_REVIEW.md", METHOD_REVIEW_SHA)):
        c.need(c.sha(store.blob(f.REGISTRATION, BASE + name)) == digest, "registered method bytes differ")
    manifest_hashes = {"SOURCE.sha256": pins["source_manifest_sha256"], "INPUTS.sha256": pins["input_manifest_sha256"],
                       "TRUTH.sha256": pins["truth_manifest_sha256"]}
    manifest_pins = {}
    for name, paths in (("SOURCE.sha256", SOURCE_FILES), ("INPUTS.sha256", INPUTS), ("TRUTH.sha256", TRUTH)):
        digest = manifest_hashes[name]
        c.need(type(digest) is str and re.fullmatch(r"[0-9a-f]{64}", digest), "actual author manifest pin missing")
        raw = store.blob(source, BASE + name, 2**20)
        c.same(c.sha(raw), digest, "author manifest hash")
        manifest_pins[name] = c.manifest(raw, paths)
    c.same(manifest_pins["INPUTS.sha256"], INPUTS, "unchanged challenge/model pins")
    c.same(manifest_pins["TRUTH.sha256"], TRUTH, "unchanged truth pin")
    source_files, _ = store.verify_manifest(source, BASE + "SOURCE.sha256", SOURCE_FILES, manifest_hashes["SOURCE.sha256"])
    for path, digest in {"r106/kernel106.py": KERNEL_SHA, "r106/reference106.py": REFERENCE_SHA,
                         "audit/run_bounded_agg.py": f.WRAPPER_SHA, BASE + "REGISTRATION.json": f.REGISTRATION_SHA,
                         BASE + "README.md": REGISTRATION_README_SHA}.items():
        c.same(source_files[path], digest, "unchanged dependency/source pin")
    ready_raw = store.blob(ready_commit, BASE + "RUN_READINESS.json", 2**20)
    ready = c.parse(ready_raw)
    c.need(ready.get("schema") == "r106-v2-readiness-v1" and ready.get("status") == "APPROVED_FOR_ONE_FINAL_V2_JOB"
           and ready.get("registration_commit") == f.REGISTRATION and ready.get("source_commit") == source,
           "author readiness identity differs")
    c.same({name: ready[name] for name in manifest_hashes}, manifest_hashes, "readiness manifest hashes")
    review = ready["review"]
    c.need(review.get("decision") == "APPROVE_FINAL_V2_SOURCE" and review.get("source_commit") == source
           and review.get("commit") == review_commit and review.get("independence") in (
               "SAME_MODEL_CODE_REVIEW", "DIFFERENT_MODEL_OR_PERSON")
           and type(review.get("reviewer")) is str and review["reviewer"]
           and type(review.get("reviewer_model_or_person")) is str and review["reviewer_model_or_person"],
           "author named source review differs")
    c.same(c.sha(store.blob(review_commit, c.path_ok(review["path"]), 2**20)), review["sha256"], "author review bytes")
    c.same(ready["method_review"], {"commit": f.REGISTRATION, "path": BASE + "REGISTRATION_REVIEW.md",
                                   "sha256": METHOD_REVIEW_SHA}, "published method review")
    return {"pins": pins, "ready": ready, "ready_raw": ready_raw, "manifests": manifest_hashes}


def check_bundle(bundle, author, joint_freeze=None):
    start, claim = bundle.start, bundle.claim
    c.keys(start, ("schema", "mode", "provenance", "pid", "pgid", "claim_sha256", "joint_freeze", "retries_allowed"), "job start")
    c.keys(claim, ("schema", "mode", "command", "readiness_commit", "readiness_sha256", "retry_allowed", "created_unix_ns", "pid"), "exclusive attempt")
    c.need(start["schema"] == "r106-v2-job-start-v1" and start["mode"] == bundle.mode and bundle.result["status"] == "COMPLETE",
           "job mode/status schema")
    c.integer(start["pid"], 1, 2**31 - 1, "controller PID")
    c.same(start["pgid"], start["pid"], "controller accounted group")
    c.same(start["retries_allowed"], 0, "job retry allowance")
    c.same(start["joint_freeze"], joint_freeze, "job joint-freeze dependency")
    c.same(start["claim_sha256"], bundle.pins[BASE + bundle.mode + "_ATTEMPT.json"], "job claim hash")
    c.integer(claim["created_unix_ns"], 1, 2**63 - 1, "attempt time")
    c.integer(claim["pid"], 1, 2**31 - 1, "attempt PID")
    c.need(claim["schema"] == "r106-v2-exclusive-attempt-v1" and claim["mode"] == bundle.mode
           and claim["retry_allowed"] is False, "exclusive attempt identity")
    c.same(claim["readiness_commit"], author["pins"]["readiness_commit"], "attempt readiness commit")
    c.same(claim["readiness_sha256"], c.sha(author["ready_raw"]), "attempt readiness hash")
    command = claim["command"]
    c.need(type(command) is list and len(command) >= 10 and all(type(part) is str for part in command), "job command schema")
    suffix = "/" + BASE + "jobs3.py"
    c.need(command[3].endswith(suffix), "job entry path")
    execution_root = command[3][:-len(suffix)]
    c.need(execution_root.startswith("/") and str(PurePosixPath(execution_root)) == execution_root
           and ".." not in PurePosixPath(execution_root).parts, "execution root path")
    expected = [command[0], "-B", "-I", execution_root + suffix, "--run", bundle.mode,
                "--readiness", execution_root + "/" + BASE + "RUN_READINESS.json",
                "--readiness-commit", author["pins"]["readiness_commit"]]
    if joint_freeze is not None:
        expected += ["--joint-freeze", joint_freeze]
    c.same(command, expected, "fixed job command")
    c.same(bundle.resources["command"], command, "aggregate/attempt command")
    qa = "QA_MANIFEST.json" if bundle.mode == "joint" else "EVALUATION_QA.json"
    wrapper = [command[0], "-B", "-I", execution_root + "/audit/run_bounded_agg.py", "--manifest",
               execution_root + "/" + BASE + qa, "--log", execution_root + "/" + BASE + bundle.mode + "_resources.json", "--", *command]
    expected_provenance = {"source_commit": author["pins"]["source_commit"], "readiness_commit": author["pins"]["readiness_commit"],
        "readiness_sha256": c.sha(author["ready_raw"]), "registration_commit": f.REGISTRATION,
        "manifests": author["manifests"], "review": author["ready"]["review"], "method_review": author["ready"]["method_review"],
        "runtime": RUNTIME, "wrapper_command": wrapper, "scope": "EXPOSED_SYNTHETIC_DEVELOPMENT_ONLY"}
    c.same(start["provenance"], expected_provenance, "full frozen job provenance")
    return execution_root, command[0]


def jsonl(raw, full=False):
    c.need(not raw or raw.endswith(b"\n"), "JSONL missing final newline")
    rows = []
    for line in raw.splitlines():
        c.need(line and len(line) + 1 <= (16384 if full else 65536), "JSONL row size/blank differs")
        row = c.parse(line)
        c.need((c.canonical(row) + "\n").encode("utf-8") == line + b"\n", "canonical JSONL bytes differ")
        rows.append(row)
        c.need(len(rows) <= (9984 if full else 400), "JSONL row count exceeds its cap")
    return rows


def read_case(bundle, ident):
    raw, total = {}, 0
    for name in sorted(CASE_FILES):
        value = bundle.raw(ident + "/" + name, 64 * 2**20 - total)
        total += len(value)
        raw[name] = value
    return raw


def validate_accounting(account, full_rows, raw):
    c.keys(account, ACCOUNT_FIELDS, "output accounting")
    for field in ("worker_serialized_bytes", "external_log_bytes_observed", "full_state_rows", "reserved_full_state_rows", "write_calls"):
        c.integer(account[field], 0, 64 * 2**20, "accounting " + field)
    c.same(account["full_state_rows"], full_rows, "accounted full-state rows")
    c.same(account["reserved_full_state_rows"], 0, "complete case cannot use reserved witness allowance")
    c.need(account["worker_serialized_bytes"] + account["external_log_bytes_observed"] <= 63 * 2**20,
           "ordinary case output budget exceeded")
    history_count = len(jsonl(raw["GLOBAL_IMPROVEMENTS.jsonl"], True))
    writes = {"INITIAL_STATES.jsonl": 4, "PRIMARY_STAGES.jsonl": 1204, "FINAL_STATES.jsonl": 10,
              "OUTER_BLOCKS.jsonl": 400, "PROGRESS.json": 1270, "CASE_STARTED.json": 1, "CASE_RESULT.json": 1}
    if history_count:
        writes["GLOBAL_IMPROVEMENTS.jsonl"] = history_count
    c.same(account["writes_by_file"], writes, "exact serialized write counts")
    c.same(account["write_calls"], sum(writes.values()), "total serialized writes")
    c.keys(account["bytes_by_file"], writes, "serialized-byte file set")
    for name, count in account["bytes_by_file"].items():
        c.integer(count, 0, 63 * 2**20, "serialized bytes")
        if name == "PROGRESS.json":
            c.need(count >= len(raw[name]), "cumulative progress bytes smaller than final checkpoint")
        else:
            c.same(count, len(raw[name]), "retained file byte count: " + name)
    c.same(account["worker_serialized_bytes"], sum(account["bytes_by_file"].values()), "total worker serialized bytes")


def validate_case_resources(bundle, ident, raw, result, completion, execution):
    execution_root, python = execution
    resource, started = c.parse(raw["RESOURCES.json"]), c.parse(raw["CASE_STARTED.json"])
    c.keys(resource, ("schema", "status", "reason", "exit_code", "wall_seconds_before_receipt_write", "cpu_seconds_before_receipt_write",
        "aggregate_peak_rss_mb", "wait4_peak_rss_mb", "samples", "sample_interval_s", "worker_pid", "controller_pid", "expected_pgid",
        "observed_pgids", "unexpected_descendants", "cleanup", "budget", "command", "workers", "numerical_threads", "retries",
        "worker_output_accounting", "external_log_bytes", "resource_serialized_bytes", "case_output_cumulative_bytes"), "case resources")
    c.need(resource["schema"] == "r106-v2-case-resources-v1" and resource["status"] == "COMPLETE"
           and resource["reason"] is None and type(resource["exit_code"]) is int and resource["exit_code"] == 0, "case resource failure")
    c.same(resource["budget"], {"max_wall_seconds": 60.0, "max_cpu_seconds": 60, "max_ram_mb": 2048}, "case budget")
    for name, cap in (("wall_seconds_before_receipt_write", 60), ("cpu_seconds_before_receipt_write", 60),
                      ("aggregate_peak_rss_mb", 2048), ("wait4_peak_rss_mb", 2048)):
        c.metric(resource[name], 0, cap, name)
    c.integer(resource["samples"], 1, 10**8, "case sample count")
    c.same(resource["sample_interval_s"], 0.02, "case sample interval")
    c.same(resource["observed_pgids"], [bundle.start["pgid"]], "observed process groups")
    c.same(resource["expected_pgid"], bundle.start["pgid"], "expected process group")
    c.same(resource["controller_pid"], bundle.start["pid"], "case controller identity")
    c.integer(resource["worker_pid"], 1, 2**31 - 1, "case worker identity")
    c.same(resource["unexpected_descendants"], [], "unexpected case descendants")
    c.same(resource["cleanup"], "DIRECT_CHILD_REAPED_NO_EXPECTED_DESCENDANTS", "case cleanup")
    c.same((resource["workers"], resource["numerical_threads"], resource["retries"]), (1, 1, 0), "worker/thread/retry limits")
    c.same(started, {"case": ident, "worker_pid": resource["worker_pid"], "controller_pid": bundle.start["pid"],
                     "pgid": bundle.start["pgid"], "retries_allowed": 0}, "worker start identity")
    c.same(resource["command"], [python, "-B", "-I", execution_root + "/" + BASE + "jobs3.py", "--worker", "--case", ident,
                                "--parent-pid", str(bundle.start["pid"]), "--parent-pgid", str(bundle.start["pgid"])], "case worker command")
    account = result["output_accounting"]
    c.same(resource["worker_output_accounting"], account, "resource/worker accounting copy")
    log_bytes = len(raw["STDOUT.txt"]) + len(raw["STDERR.txt"])
    c.same(resource["external_log_bytes"], log_bytes, "original stdout/stderr byte count")
    c.need(account["external_log_bytes_observed"] <= log_bytes, "worker observed nonexistent log bytes")
    c.need(account["worker_serialized_bytes"] + log_bytes <= 63 * 2**20, "successful case used reserved byte allowance")
    c.same(resource["resource_serialized_bytes"], len(raw["RESOURCES.json"]), "self-inclusive resource size")
    c.need(len(raw["RESOURCES.json"]) <= 65536, "external resource reserve exceeded")
    total = account["worker_serialized_bytes"] + log_bytes + len(raw["RESOURCES.json"])
    c.need(total <= 64 * 2**20, "case total serialized-byte limit exceeded")
    c.same(resource["case_output_cumulative_bytes"], total, "case cumulative bytes")
    c.keys(completion, ("schema", "case", "status", "reason", "wall_seconds_including_resource_write",
        "cpu_seconds_including_resource_write", "resource_sha256", "case_output_cumulative_bytes", "resource_serialized_bytes",
        "worker_result_sha256"), "post-write case completion")
    c.need(completion["schema"] == "r106-v2-case-completion-v1" and completion["case"] == ident
           and completion["status"] == "COMPLETE" and completion["reason"] is None, "post-write completion failed")
    for dimension in ("wall", "cpu"):
        value = completion[dimension + "_seconds_including_resource_write"]
        c.metric(value, 0, 60, "post-resource " + dimension)
        c.need(value >= resource[dimension + "_seconds_before_receipt_write"], "post-resource clock regressed")
    c.same(completion["resource_sha256"], c.sha(raw["RESOURCES.json"]), "completion resource hash")
    c.same(completion["worker_result_sha256"], c.sha(raw["CASE_RESULT.json"]), "completion worker-result hash")
    c.same(completion["case_output_cumulative_bytes"], total, "completion cumulative bytes")
    c.same(completion["resource_serialized_bytes"], len(raw["RESOURCES.json"]), "completion resource size")
    return completion


def validate_case(challenge, raw):
    result = c.parse(raw["CASE_RESULT.json"])
    c.keys(result, ("schema", "status", "case", "schedule", "counts", "completed_trajectories", "pending_outer_decisions",
        "initial_refs", "starts", "arms", "streams", "paired_setup_timing", "model_sha256", "new_S105_calls",
        "resource_status", "worker_timing_before_result_write", "output_accounting"), "case result")
    c.need(result["schema"] == "r106-v2-case-result-v1" and result["status"] == "COMPLETE"
           and result["case"] == challenge["id"], "case completion identity")
    c.same(result["schedule"], {"initialization": 18000, "blocks": 200, "inner": 990, "joint": 216200}, "fixed schedule")
    c.same((result["completed_trajectories"], result["pending_outer_decisions"], result["new_S105_calls"]),
           (4, 0, 0), "case trajectory/pending/baseline counts")
    c.same(result["model_sha256"], c.MODEL_SHA, "case model digest")
    c.same(result["resource_status"], "PENDING_EXTERNAL_CASE_WATCHDOG", "worker resource marker")
    return result


def check_case_records(challenge, raw, table):
    result = validate_case(challenge, raw)
    files = {name: jsonl(raw[name], True) for name in FULL_FILES}
    ledger = Ledger(challenge, files, table)
    outer = jsonl(raw["OUTER_BLOCKS.jsonl"])
    reproduced = c.reproduce_streams(challenge["id"], challenge["L"])
    c.same(result["streams"], reproduced["records"], "all 814 final stream receipts")
    ledger.verify_initials(reproduced)
    outer_accepted = ledger.verify_primary_boundaries(outer, reproduced)
    c.same(result["initial_refs"], {f"{arm}/{start}": ref(ledger.initial[arm, start]) for arm, start in c.ORDER},
           "all paired initial references")
    c.need(type(result["starts"]) is list and len(result["starts"]) == 4, "four trajectory summaries required")
    all_counts, all_times = [], []
    for position, (arm, start) in enumerate(c.ORDER):
        summary = result["starts"][position]
        c.keys(summary, ("arm", "start", "counts", "best", "final", "initialization", "block_summary_and_checkpoint_time",
                         "timing", "initial_domain", "domain_refs"), "trajectory summary")
        c.same((summary["arm"], summary["start"]), (arm, start), "fixed trajectory summary order")
        c.same(summary["best"], ref(ledger.final_best[arm, start]), "trajectory final-best reference")
        c.same(summary["final"], ref(ledger.final_current[arm, start]), "trajectory final-current reference")
        c.same(summary["initial_domain"], f"solve/{challenge['id']}/paired-start/{start}", "paired stream domain")
        prefix = ("nested" if arm == "primary" else "joint") + f"/{challenge['id']}/start/{start}/"
        domains = sorted(name for name in reproduced["records"] if name.startswith(prefix))
        c.same(summary["domain_refs"], domains, "trajectory stream-reference inventory")
        timing(summary["timing"], "trajectory timing")
        all_times.append(summary["timing"])
        history = ledger.history[arm, start]
        count_object(summary["counts"], c.PER_START[arm], 200 if arm == "primary" else 0, len(history),
                     outer_accepted[start] if arm == "primary" else None)
        all_counts.append(summary["counts"])
        if arm == "diagnostic":
            c.need(summary["initialization"] is None and summary["block_summary_and_checkpoint_time"] is None,
                   "diagnostic claims conditional stages")
            continue
        init = summary["initialization"]
        c.keys(init, ("best", "final", "counts", "timing"), "initialization summary")
        c.same(init["best"], ref(ledger.stages[start, None, "initialization_best"]), "initialization best reference")
        c.same(init["final"], ref(ledger.stages[start, None, "initialization_final"]), "initialization final reference")
        init_improvements = sum(row["global_proposal"] < 18000 for row in history)
        count_object(init["counts"], [16000, 0, 1000, 1000], 0, init_improvements, 0)
        timing(init["timing"], "initialization timing")
        timing(summary["block_summary_and_checkpoint_time"], "block serialization timing")
        cumulative = init["counts"]
        times = []
        for block in range(200):
            row = outer[200 * start + block]
            c.keys(row, {"schema", "case", "start", "block", "swap", "temperature", "acceptance_word", "accepted",
                         "inner_counts", "block_counts", "cumulative_start_counts", "streams", "timing_before_summary_write"} | set(ROLES),
                   "outer block summary")
            c.same(row["schema"], "r106-v2-outer-block-v1", "outer summary schema")
            begin = 18000 + 991 * block
            immediate_improvements = sum(item["global_proposal"] == begin for item in history)
            inner_improvements = sum(begin < item["global_proposal"] <= begin + 990 for item in history)
            count_object(row["inner_counts"], [880, 0, 55, 55], 0, inner_improvements, 0)
            count_object(row["block_counts"], [880, 1, 55, 55], 1, immediate_improvements + inner_improvements, int(row["accepted"]))
            expected_block = dict(row["inner_counts"])
            expected_block["kernel_proposals"] += 1
            expected_block["acceptance_words"] += 1
            expected_block["outer_decisions"] = 1
            expected_block["outer_accepted"] = int(row["accepted"])
            expected_block["global_improvements"] += immediate_improvements
            expected_block["proposal_types"] = [880, 1, 55, 55]
            expected_block["accepted_types"] = list(row["inner_counts"]["accepted_types"])
            expected_block["accepted_types"][1] = int(row["accepted"])
            c.same(row["block_counts"], expected_block, "inner plus delayed-B accounting")
            cumulative = add_counts((cumulative, row["block_counts"]))
            c.same(row["cumulative_start_counts"], cumulative, "cumulative primary counts")
            expected = reproduced["blocks"][start, block]
            c.same(row["streams"], {"inner_proposals": expected["proposal"], "inner_acceptance": expected["acceptance"],
                                    "outer_proposals": expected["outer_proposal"], "outer_acceptance": expected["outer_acceptance"]},
                   "independent block/outer stream receipts")
            timing(row["timing_before_summary_write"], "block timing")
            times.append(row["timing_before_summary_write"])
        c.same(summary["counts"], cumulative, "primary final cumulative count")
        for dimension in ("wall_seconds", "cpu_seconds"):
            accounted = init["timing"][dimension] + sum(row[dimension] for row in times)
            accounted += summary["block_summary_and_checkpoint_time"][dimension]
            c.need(accounted <= summary["timing"][dimension] + 1e-6, "primary stage timings exceed containing trajectory")
    c.same(result["counts"], add_counts(all_counts), "whole-case counters")
    count_object(result["counts"], c.CASE_TYPES, 400, ledger.counts()["global_improvements"])
    c.same(result["counts"]["outer_accepted"], sum(outer_accepted), "case outer acceptance count")
    c.keys(result["arms"], c.ARMS, "arm summary names")
    for arm in c.ARMS:
        nom = ledger.nominations[arm]
        winner = ledger.winners[arm]
        agreement = [c.match_count(winner["plaintext"], ledger.final_best[arm, start]["plaintext"]) for start in range(2)]
        expected = {"winner_start": nom["winner_start"], "best_state": ref(winner),
            "start_best_refs": [ref(ledger.final_best[arm, start]) for start in range(2)],
            "agreements_to_winner": agreement, "nominated": nom["nominated"],
            "score_threshold_integer": -4300000, "agreement_threshold": 90,
            "authority": "PRIMARY_GATES" if arm == "primary" else "DESCRIPTIVE_ONLY"}
        c.same(result["arms"][arm], expected, "independent arm winner/nomination")
    timing(result["paired_setup_timing"], "paired setup timing")
    timing(result["worker_timing_before_result_write"], "worker timing")
    for dimension in ("wall_seconds", "cpu_seconds"):
        c.need(sum(row[dimension] for row in all_times) + result["paired_setup_timing"][dimension]
               <= result["worker_timing_before_result_write"][dimension] + 1e-6, "stage times exceed containing worker observation")
    progress = c.parse(raw["PROGRESS.json"])
    c.keys(progress, ("schema", "case", "status", "counts", "completed_trajectories", "pending_outer_decisions",
                      "active_coordinates", "active_streams", "retention_before_checkpoint"), "final progress")
    expected_progress = {"schema": "r106-v2-progress-v1", "case": challenge["id"], "status": "COMPLETE", "counts": result["counts"],
        "completed_trajectories": 4, "pending_outer_decisions": 0,
        "active_coordinates": {"arm": "diagnostic", "start": 1, "global_proposal": 216199, "block": None, "local_proposal": 216199},
        "active_streams": {}, "retention_before_checkpoint": progress["retention_before_checkpoint"]}
    c.same(progress, expected_progress, "complete progress state")
    account = result["output_accounting"]
    validate_accounting(account, len(ledger.rows), raw)
    before = progress["retention_before_checkpoint"]
    c.keys(before, ACCOUNT_FIELDS, "last-checkpoint accounting")
    predicted = c.parse(c.canonical(before))
    for name in ("PROGRESS.json", "CASE_RESULT.json"):
        predicted["worker_serialized_bytes"] += len(raw[name])
        predicted["write_calls"] += 1
        predicted["bytes_by_file"][name] = predicted["bytes_by_file"].get(name, 0) + len(raw[name])
        predicted["writes_by_file"][name] = predicted["writes_by_file"].get(name, 0) + 1
    c.integer(before["external_log_bytes_observed"], 0, account["external_log_bytes_observed"], "earlier observed log bytes")
    predicted["external_log_bytes_observed"] = account["external_log_bytes_observed"]
    c.same(account, predicted, "exact final checkpoint/result accounting transitions")
    return result, ledger, outer_accepted


def check_controls(value):
    c.keys(value, ("schema", "status", "counts", "proposal_types", "retained_control_states", "score_table", "toy_schedule",
                   "registered_case_reads", "registered_model_reads", "kernel_sha256", "reference_sha256", "scope"), "mandatory controls")
    expected = {"schema": "r106-v2-controls-v1", "status": "PASS", "counts": CONTROL_COUNTS,
        "proposal_types": [3840, 240, 200, 200], "retained_control_states": value["retained_control_states"],
        "score_table": "ARTIFICIAL_Q[index]=index%997-1100", "toy_schedule": {"initialization": 18, "blocks": 2, "inner": 18, "joint": 56},
        "registered_case_reads": 0, "registered_model_reads": 0, "kernel_sha256": KERNEL_SHA,
        "reference_sha256": REFERENCE_SHA, "scope": "ARTIFICIAL_ALGEBRA_AND_NESTED_ADAPTER_CONTROLS_ONLY"}
    c.same(value, expected, "fixed mandatory control receipt")
    c.integer(value["retained_control_states"], 600, 5080, "toy retained-state count")


def validate_inputs(challenges, truth):
    c.keys(challenges, ("schema", "cases"), "challenge bundle")
    c.same(challenges["schema"], "r106-phase2-challenges-v1", "challenge schema")
    c.need(type(challenges["cases"]) is list and len(challenges["cases"]) == 25, "challenge denominator")
    need_names = {f"P{i:02d}" for i in range(10)} | {f"{prefix}_{lag}" for prefix in ("U", "S", "R") for lag in range(1, 6)}
    c.need(type(truth) is dict and truth.get("schema") == "r106-phase2-public-truth-v1"
           and truth.get("scope") == "EXPOSED_DEVELOPMENT_ONLY" and type(truth.get("cases")) is list and len(truth["cases"]) == 25,
           "pinned public-truth schema")
    by_id, names = {}, set()
    for row in truth["cases"]:
        c.need(type(row) is dict and row["id"] not in by_id and row["name"] not in names, "duplicate truth identity")
        by_id[row["id"]], _ = row, names.add(row["name"])
    c.same(sorted(names), sorted(need_names), "unchanged truth identity set")
    cases = []
    for i, row in enumerate(challenges["cases"]):
        c.keys(row, ("id", "ciphertext", "L", "s1", "s2", "streams"), "challenge row")
        c.same(row["id"], f"D{i:03d}", "opaque case order")
        c.letters(row["ciphertext"])
        c.parameters(row["L"], row["s1"], row["s2"], 0)
        old = [{"initial": f"solve/{row['id']}/start/{start}", "proposal": f"solve/{row['id']}/proposals/{start}",
                "acceptance": f"solve/{row['id']}/accept/{start}"} for start in range(4)]
        c.same(row["streams"], old, "preserved non-executable V1 domain metadata")
        c.need(row["id"] in by_id, "case has no frozen truth mapping")
        expected = by_id[row["id"]]
        for field in ("id", "ciphertext", "L", "s1", "s2"):
            c.same(row[field], expected[field], "challenge/truth " + field)
        kind = expected["class"]
        c.need(kind in ("positive", "uniform", "shuffled", "reset_rival"), "unknown truth class")
        if kind in ("positive", "reset_rival"):
            c.letters(expected["plaintext"])
            resets = None
            if kind == "reset_rival":
                c.same(expected["cut"], 48, "fixed rival reset boundary")
                c.vector(expected["reset_primer"], row["L"], "reset primer")
                resets = {48 + j: value for j, value in enumerate(expected["reset_primer"])}
            encrypted = c.encrypt(expected["plaintext"], expected["A"], expected["B"], row["L"], row["s1"], row["s2"],
                                  expected["c"], expected["primer"], resets)
            c.same(encrypted, row["ciphertext"], "literal pinned truth construction")
            plaintext, _ = c.decrypt(row["ciphertext"], expected["A"], expected["B"], row["L"], row["s1"], row["s2"],
                                     expected["c"], expected["primer"], resets)
            c.same(plaintext, expected["plaintext"], "literal pinned truth inverse")
        else:
            c.need(expected["plaintext"] is None, "operational decoy has an asserted true plaintext")
        cases.append({field: row[field] for field in ("id", "ciphertext", "L", "s1", "s2")})
    c.same(sorted(by_id), [f"D{i:03d}" for i in range(25)], "all truth IDs")
    c.same({kind: sum(row["class"] == kind for row in by_id.values()) for kind in ("positive", "uniform", "shuffled", "reset_rival")},
           {"positive": 10, "uniform": 5, "shuffled": 5, "reset_rival": 5}, "fixed class denominators")
    for lag in range(1, 6):
        c.same(sum(row["class"] == "positive" and row["L"] == lag for row in by_id.values()), 2, "positive lag denominator")
    return cases, by_id


def case_findings(challenge, truth, result, ledger, completion):
    plaintext = truth["plaintext"]
    def matches(state):
        return None if plaintext is None else c.match_count(state["plaintext"], plaintext)
    row = {"case": challenge["id"], "name": truth["name"], "class": truth["class"], "L": challenge["L"],
           "retained_witnesses": len(ledger.rows), "completion": completion,
           "start_timings": [{"arm": item["arm"], "start": item["start"], "timing": item["timing"]} for item in result["starts"]]}
    for arm in c.ARMS:
        winner, nom = ledger.winners[arm], ledger.nominations[arm]
        count = matches(winner)
        starts = []
        for start in range(2):
            best, final = ledger.final_best[arm, start], ledger.final_current[arm, start]
            starts.append({"start": start, "best_integer_score": best["integer_score"], "final_integer_score": final["integer_score"],
                           "best_matches": matches(best), "final_matches": matches(final)})
        row[arm] = {"integer_score": winner["integer_score"], "matches": count,
                    "endpoints": {str(n): None if count is None else count >= n for n in (80, 90, 95, 97)},
                    "nominated": nom["nominated"], "winner_start": nom["winner_start"],
                    "start_agreements": [c.match_count(winner["plaintext"], ledger.final_best[arm, start]["plaintext"])
                                         for start in range(2)], "starts": starts}
    row["diagnostic_minus_primary_matches"] = None if plaintext is None else row["diagnostic"]["matches"] - row["primary"]["matches"]
    return row


def outcome(reports):
    """Direct accumulation from literal per-case matches; primary gates only."""
    endpoints = {arm: {str(n): 0 for n in (80, 90, 95, 97)} for arm in c.ARMS}
    lag_counts = {str(lag): 0 for lag in range(1, 6)}
    classes = {"positive": 0, "uniform": 0, "shuffled": 0, "reset_rival": 0}
    good, wrong = 0, 0
    decoy_nominations = {arm: 0 for arm in c.ARMS}
    rival_dispositions = []
    c.need(type(reports) is list and len(reports) == 25, "outcome case denominator")
    for row in reports:
        c.need(row["class"] in classes, "outcome class")
        classes[row["class"]] += 1
        for arm in c.ARMS:
            c.need(type(row[arm]["nominated"]) is bool, "nomination must be boolean")
            if row["class"] in ("positive", "reset_rival"):
                c.integer(row[arm]["matches"], 0, 97, "literal match count")
            else:
                c.need(row[arm]["matches"] is None, "decoy has no asserted true plaintext")
        primary = row["primary"]
        if row["class"] == "positive":
            for arm in c.ARMS:
                for threshold in (80, 90, 95, 97):
                    endpoints[arm][str(threshold)] += int(row[arm]["matches"] >= threshold)
            lag_counts[str(row["L"])] += int(primary["matches"] >= 90)
            if primary["nominated"]:
                if primary["matches"] >= 90:
                    good += 1
                else:
                    wrong += 1
        elif row["class"] in ("uniform", "shuffled"):
            for arm in c.ARMS:
                decoy_nominations[arm] += int(row[arm]["nominated"])
        elif primary["nominated"]:
            rival_dispositions.append({"case": row["case"], "name": row["name"], "matches": primary["matches"],
                "interpretation": "EXACT_EQUIVALENT_PLAINTEXT" if primary["matches"] == 97 else "PARTIAL_OR_WRONG_PLAINTEXT",
                "written_scope_disposition": "REQUIRED_BEFORE_VALIDATION"})
    c.same(classes, {"positive": 10, "uniform": 5, "shuffled": 5, "reset_rival": 5}, "fixed outcome strata")
    recovered = endpoints["primary"]["90"] >= 6 and endpoints["primary"]["97"] >= 2 and min(lag_counts.values()) >= 1
    ready = good >= 4 and wrong == 0 and decoy_nominations["primary"] == 0 and not rival_dispositions
    verdict = "DEV_NO_POWER_V2"
    if recovered:
        verdict = "DEV_PASS_V2" if ready else "RECOVERY_PASS_VALIDATION_BLOCKED"
    return {"development_verdict": verdict, "primary_positive_endpoints": endpoints["primary"],
            "primary_positive90_by_lag": lag_counts, "primary_recovery_bar_pass": recovered,
            "correct_primary_nominations_at_least90": good, "wrong_primary_nominations_below90": wrong,
            "primary_operational_decoy_nominations": decoy_nominations["primary"],
            "primary_rivals_requiring_disposition": rival_dispositions,
            "diagnostic_positive_endpoints": endpoints["diagnostic"],
            "diagnostic_operational_decoy_nominations": decoy_nominations["diagnostic"],
            "diagnostic_authority": "DESCRIPTIVE_ONLY_NO_PRIMARY_RESCUE_OR_THIRD_VERSION"}


def check_joint(bundle, cases, truth, table, execution):
    controls = bundle.read("CONTROLS.json")
    check_controls(controls)
    completions = bundle.read("CASE_RESULTS.json")
    c.need(type(completions) is list and len(completions) == 25, "external case completion denominator")
    reports, answers = [], []
    total_rows, global_rows, accepted_outer = 0, 0, 0
    for challenge, completion in zip(cases, completions):
        raw = read_case(bundle, challenge["id"])
        result, ledger, outer_accepted = check_case_records(challenge, raw, table)
        validate_case_resources(bundle, challenge["id"], raw, result, completion, execution)
        reports.append(case_findings(challenge, truth[challenge["id"]], result, ledger, completion))
        for arm in c.ARMS:
            answers.append({"case": challenge["id"], "arm": arm, **result["arms"][arm]})
        total_rows += len(ledger.rows)
        global_rows += ledger.counts()["global_improvements"]
        accepted_outer += sum(outer_accepted)
        # No data-blob cache spans cases. Raw bytes, parsed states and RNG maps
        # are released at the next iteration under the 2048-MiB audit ceiling.
    totals = {"completed_cases": 25, "completed_trajectories": 100, "kernel_proposals": 21620000,
              "acceptance_words": 21620000, "proposal_types": [18248000, 1091000, 1140500, 1140500],
              "outer_decisions": 10000, "full_state_rows": total_rows, "arm_winners": 50, "new_S105_calls": 0}
    c.same(bundle.read("ANSWERS.json"), answers, "all 50 aggregate arm-winner references")
    c.same(bundle.read("PROGRESS.json"), {"status": "COMPLETE", "counts": totals}, "aggregate completed work")
    c.same(bundle.result, {"schema": "r106-v2-joint-result-v1", "status": "COMPLETE", "counts": totals,
        "controls": controls, "recovery_verdict": "NOT_EVALUATED_BEFORE_FREEZE",
        "truth_access": "PROCEDURAL_SEPARATION_NO_TRUTH_READ_BY_SEARCH", "resource_status": "PENDING_AGGREGATE_WRAPPER"},
        "complete frozen joint-result receipt")
    return reports, {"cases": 25, "trajectories": 100, "distinct_paired_initializations": 50,
                     "kernel_proposals": 21620000, "acceptance_words": 21620000,
                     "final_stream_receipts": 20350, "outer_decisions": 10000, "accepted_outer_decisions": accepted_outer,
                     "mandatory_witness_rows": 30450, "global_improvement_rows": global_rows,
                     "all_witness_rows": total_rows, "positions_per_witness": 97,
                     "transient_inner_or_joint_proposals_replayed": 0}


def run_recount(store, args, report):
    report["audit_provenance"] = f.source_gate(store, args.audit_commit, args.review_commit)
    report["auditor_controls"] = c.artificial_controls()
    author = author_gate(store, args.audit_commit)
    report["author_freezes"] = author["pins"]
    joint = Bundle(store, args.joint_freeze, "joint", author["pins"]["readiness_commit"])
    execution = check_bundle(joint, author)
    evaluation = Bundle(store, args.evaluation_freeze, "evaluation", author["pins"]["readiness_commit"])
    c.need(joint.revision != evaluation.revision, "evaluation freeze must follow joint answer freeze")
    store.ancestor(joint.revision, evaluation.revision)
    check_bundle(evaluation, author, joint.revision)
    report["output_freezes"] = {item.mode: {"commit": item.revision, "manifest_sha256": item.manifest_sha,
                                "files": len(item.pins), "resource_status": "COMPLETE"} for item in (joint, evaluation)}
    # Registered data are opened only after both complete output freezes and
    # the independent source-review/admission chain have been checked.
    source = author["pins"]["source_commit"]
    store.verify_manifest(source, BASE + "INPUTS.sha256", INPUTS, author["manifests"]["INPUTS.sha256"])
    store.verify_manifest(source, BASE + "TRUTH.sha256", TRUTH, author["manifests"]["TRUTH.sha256"])
    challenges, truth = validate_inputs(store.json(source, CHALLENGE_PATH), store.json(source, TRUTH_PATH))
    table = c.load_scores(store.blob(source, MODEL_PATH, 4 * 26**4))
    reports, counts = check_joint(joint, challenges, truth, table, execution)
    decision = outcome(reports)
    expected = {"schema": "r106-v2-evaluation-v1", "status": "COMPLETE", **decision, "cases": reports,
        "verified_witnesses": counts["all_witness_rows"], "joint_freeze": joint.revision, "joint_manifest_sha256": joint.manifest_sha,
        "model_sha256": c.MODEL_SHA, "registered_control_counts": CONTROL_COUNTS, "new_S105_calls": 0,
        "scope": "EXPOSED_DEVELOPMENT_ONLY_NO_TARGET_OR_CONCEALED_CERTIFICATION", "independent_recount": "REQUIRED_SEPARATELY",
        "transient_proposals_replayed": 0, "resource_status": "PENDING_EVALUATION_WRAPPER",
        "key_interpretation": "Equivalent keys allowed; plaintext and97-position witnesses are the endpoints"}
    c.same(evaluation.read("REPORT.json"), expected, "independently reconstructed evaluation")
    c.same(evaluation.result, expected, "evaluation job-result copy")
    c.same(evaluation.read("PROGRESS.json"), {"status": "COMPLETE", "evaluated_cases": 25,
                                             "verified_witnesses": counts["all_witness_rows"]}, "evaluation completion counts")
    report.update(status="PASS", decision=decision, cases=reports, verified_counts=counts,
                  frozen_evaluation="MATCH", model_sha256=c.MODEL_SHA,
                  recorded_inner_joint_acceptance_counts="SCHEMA_BOUNDS_AND_AGGREGATION_CHECKED_NOT_TRANSIENTLY_REPLAYED",
                  cumulative_progress_bytes="FROZEN_WRITER_COUNTERS_SUMS_AND_FINAL_SERIALIZATION_TRANSITIONS_CHECKED")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-commit", required=True)
    parser.add_argument("--review-commit", required=True)
    parser.add_argument("--joint-freeze", required=True)
    parser.add_argument("--evaluation-freeze")
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    c.need(not os.path.lexists(args.report), "report already exists; frozen evidence is never overwritten")
    report = {"schema": "r106-v2-independent-recount-v1", "status": "GATE_FAILED", "independence": LABEL,
        "started_utc": datetime.now(timezone.utc).isoformat(), "errors": [], "registered_solver_calls": 0,
        "target_access": False, "source_authored_without_result_access": True,
        "audit_resource_status": "PENDING_EXTERNAL_WRAPPER_RECEIPT",
        "runtime": {"python": platform.python_version(), "implementation": platform.python_implementation(),
                    "system": platform.system(), "machine": platform.machine()},
        "requested_freezes": {"joint": args.joint_freeze, "evaluation": args.evaluation_freeze},
        "limitations": [
            "Exposed development and same-model separate code path; no different-model/person scientific certification or concealed-power claim.",
            "Every saved witness, paired initialization, stream count and outer boundary/decision is checked. Transient conditional/joint proposals, their scores and acceptance decisions are not replayed; unsaved improvements cannot be excluded from saved evidence alone.",
            "Observed runtime and cumulative overwritten-progress bytes rely on frozen receipts; the recount verifies their limits, joins, counter sums, retained file sizes and final self-inclusive serialization transitions.",
            "Git hashes bind immutable local blobs. Publication/fetching and enforcing the one attempt across hosts remain coordinator responsibilities.",
            "PASS is conditional on the enclosing 300-second wall/CPU and2048-MiB aggregate wrapper subsequently finishing COMPLETE."]}
    store = f.GitStore()
    try:
        run_recount(store, args, report)
    except c.Incomplete as error:
        report["status"] = "INCOMPLETE"
        report["errors"].append(str(error))
    except Exception as error:
        report["errors"].append(type(error).__name__ + ": " + str(error))
    finally:
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        report["verified_frozen_files"] = store.verified
        with args.report.open("x", encoding="utf-8") as handle:
            handle.write(c.canonical(report) + "\n")
    print(c.canonical({"status": report["status"], "errors": report["errors"], "report": str(args.report)}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
