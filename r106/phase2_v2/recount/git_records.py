"""Immutable Git-blob and aggregate-wrapper admission for the V2 recount."""
import os
from pathlib import Path
import re
import subprocess
import sys

from core import AuditFailure, Incomplete, integer, keys, manifest, metric, need, parse, path_ok, same, sha

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "r106/phase2_v2/"
AUDIT = BASE + "recount/"
REGISTRATION = "c79e17ae63d762952b50c797ea2c9fd124e10fe5"
REGISTRATION_SHA = "1fd9c5050c6b63cd2eedacd19719072e8e4c25cc79dfed7d0275e84c72930ced"
WRAPPER_SHA = "95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7"
AUDIT_BUDGET = {"max_wall_seconds": 300, "max_cpu_seconds": 300, "max_ram_mb": 2048, "max_retries": 0}
AUDIT_FILES = {AUDIT + name for name in (
    "core.py", "git_records.py", "records.py", "recount.py", "test_recount.py",
    "README.md", "PINS.json", "QA_MANIFEST.json", "ENGINEERING_QA.json")}


class GitStore:
    """No fetch, checkout, executable import, or persistent data-blob cache."""
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.commits = set()
        self.verified = {}

    def run(self, *args):
        result = subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, timeout=30)
        need(result.returncode == 0, "Git read failed: " + args[0])
        return result.stdout

    def commit(self, value):
        need(type(value) is str and re.fullmatch(r"[0-9a-f]{40}", value), "full Git commit required")
        if value not in self.commits:
            need(self.run("rev-parse", "--verify", value + "^{commit}").decode().strip() == value,
                 "Git commit differs")
            self.commits.add(value)
        return value

    def ancestor(self, first, second):
        self.run("merge-base", "--is-ancestor", self.commit(first), self.commit(second))

    def tree(self, revision, path):
        path_ok(path.rstrip("/"))
        rows = self.run("ls-tree", "-r", "-z", self.commit(revision), "--", path).split(b"\0")
        result = set()
        for row in rows:
            if row:
                header, name = row.split(b"\t", 1)
                mode, kind, _ = header.split()
                need(mode in (b"100644", b"100755") and kind == b"blob", "nonregular frozen file")
                result.add(path_ok(name.decode("utf-8")))
        return result

    def blob(self, revision, path, limit=64 * 2**20):
        path_ok(path)
        spec = self.commit(revision) + ":" + path
        need(self.tree(revision, path) == {path}, "missing/nonregular frozen file: " + path)
        size = int(self.run("cat-file", "-s", spec))
        need(0 <= size <= limit, "frozen file exceeds declared bound: " + path)
        raw = self.run("cat-file", "blob", spec)
        need(len(raw) == size, "Git blob size differs")
        return raw

    def json(self, revision, path, limit=2**20):
        return parse(self.blob(revision, path, limit))

    def verify_manifest(self, revision, path, expected_paths=None, expected_sha=None):
        raw = self.blob(revision, path, 2**20)
        need(expected_sha is None or sha(raw) == expected_sha, "manifest digest differs: " + path)
        pins = manifest(raw, expected_paths)
        for name, digest in pins.items():
            need(sha(self.blob(revision, name)) == digest, "frozen file digest differs: " + name)
            self.verified[revision + ":" + name] = digest
        return pins, sha(raw)


def resource_complete(value, budget):
    keys(value, ("status", "reason", "exit_code", "wall_seconds", "max_rss_mb", "aggregate_peak_rss_mb",
                 "per_process_peak_rss_mb", "cpu_seconds", "samples", "sample_interval_s", "budget",
                 "semantics", "wrapper", "command"), "aggregate resource receipt")
    wall, cpu, ram = budget
    same(value["budget"], {"max_wall_seconds": wall, "max_ram_mb": ram, "max_cpu_seconds": cpu}, "aggregate budget")
    same(value["wrapper"], "audit/run_bounded_agg.py", "aggregate wrapper")
    for field in ("wall_seconds", "cpu_seconds", "aggregate_peak_rss_mb", "max_rss_mb", "per_process_peak_rss_mb"):
        metric(value[field], 0, sys.float_info.max, "aggregate " + field)
    integer(value["samples"], 0, 10**9, "aggregate samples")
    same(value["max_rss_mb"], value["aggregate_peak_rss_mb"], "aggregate RSS alias")
    same(value["sample_interval_s"], 0.25, "aggregate sampling interval")
    same(value["semantics"], "aggregate over the job's process group: sampled resident memory and CPU time; "
         "per-process RLIMIT_AS = max_ram_mb; wall clock of the whole job", "aggregate resource semantics")
    need(type(value["exit_code"]) is int and value["status"] in ("COMPLETE", "INCOMPLETE"),
         "aggregate status/exit schema")
    need(type(value["command"]) is list and value["command"]
         and all(type(part) is str and part for part in value["command"]), "aggregate command schema")
    if value["status"] == "INCOMPLETE":
        need(type(value["reason"]) is str and value["reason"], "incomplete reason missing")
        return False
    need(value["reason"] is None and value["exit_code"] == 0 and value["samples"] > 0,
         "COMPLETE resource receipt contradicts itself")
    return value["wall_seconds"] <= wall and value["cpu_seconds"] <= cpu and value["aggregate_peak_rss_mb"] <= ram


def check_wrapper_paths(parent):
    need(any(Path(part).resolve() == ROOT / "audit/run_bounded_agg.py" for part in parent),
         "direct aggregate wrapper path required")
    for flag, expected in (("--manifest", HERE / "QA_MANIFEST.json"), ("--log", HERE / "RECOUNT_RESOURCES.json")):
        need(parent.count(flag) == 1 and parent.index(flag) + 1 < len(parent)
             and Path(parent[parent.index(flag) + 1]).resolve() == expected, "recount wrapper path differs")


def source_gate(store, audit_commit, review_commit):
    """Read own frozen source/review metadata before any registered artifact."""
    store.ancestor(REGISTRATION, audit_commit)
    store.ancestor(audit_commit, review_commit)
    store.ancestor(review_commit, store.run("rev-parse", "HEAD").decode().strip())
    need(audit_commit != review_commit, "recount source/review must be separate freezes")
    pins, source_sha = store.verify_manifest(audit_commit, AUDIT + "SOURCE.sha256", AUDIT_FILES)
    for path, digest in pins.items():
        local = ROOT / path
        need(local.is_file() and not local.is_symlink() and sha(local.read_bytes()) == digest,
             "local recount source differs from freeze")
    need(sha((HERE / "SOURCE.sha256").read_bytes()) == source_sha, "local source manifest differs")
    review_raw = store.blob(review_commit, AUDIT + "SOURCE_REVIEW.json", 2**20)
    review = parse(review_raw)
    need(review.get("schema") == "r106-v2-recount-source-review-v1"
         and review.get("decision") == "APPROVE_POST_FREEZE_RECOUNT"
         and review.get("audit_source_commit") == audit_commit
         and review.get("audit_source_manifest_sha256") == source_sha,
         "named recount source review does not bind these bytes")
    need(review.get("independence") in ("SAME_MODEL_CODE_REVIEW", "DIFFERENT_MODEL_OR_PERSON")
         and type(review.get("reviewer")) is str and review["reviewer"]
         and type(review.get("reviewer_model_or_person")) is str and review["reviewer_model_or_person"],
         "named review identity/label required")
    same(parse((HERE / "QA_MANIFEST.json").read_bytes())["resource_budget"], AUDIT_BUDGET, "recount budget")
    need(sha((ROOT / "audit/run_bounded_agg.py").read_bytes()) == WRAPPER_SHA, "local wrapper changed")
    parent = [part.decode() for part in Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0") if part]
    check_wrapper_paths(parent)
    need(os.getpgrp() == os.getpid(), "recount must lead its accounted process group")
    return {"audit_source_commit": audit_commit, "audit_source_manifest_sha256": source_sha,
            "audit_source_sha256": pins, "review_commit": review_commit,
            "review_sha256": sha(review_raw), "review": review, "wrapper_command": parent}
