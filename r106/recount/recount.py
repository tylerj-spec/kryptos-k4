#!/usr/bin/env python3
"""Post-freeze R106 transcript recount. Never imports or invokes the optimizer.

Only explicitly frozen Git blobs are inputs. Source and result commits must be
provided after publication. The separately frozen literal reference checks each
recorded proposal, not a new proposal/search schedule. See README.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import struct
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LABEL = "SAME_MODEL_SEPARATE_CODE_PATH_RECOUNT"
REGISTRATION_COMMIT = "20cd1d7e71b59b0e6953f9a919da7531a9cb46ab"
REGISTRATION_SHA = "510ec9d5d900da7d53b1cf0a494a8517c71b682d51176b6d3b61bfc3040505df"
AUTHOR_COMMIT = "ca848a6e534e90730969c255bc26fe3c1d8c0759"
SOURCE_SHA = "814eca34e493f546ed567d6db98aadde9b3603c46484a1b536c38c6dbc7c97ce"
INPUTS_SHA = "c2d942336feb63016a970eec6d14f0a8fd820e130248e57e5ed2c00d8316f874"
MODEL_SHA = "d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43"
REFERENCE_SHA = "24f5b2db2ecf09034bbbb9a64850d752e893244111d12928901bbf2a3027ad37"
WRAPPER_SHA = "95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7"
RESULT_MANIFEST = "r106/RESULTS_PHASE1.sha256"
RESULT_COMMIT = "8d94eae67c695c0d2bccacce7db17d24fa1622d5"
RESULT_MANIFEST_SHA = "e00c0bc8bea136ce42f190fce806801e3d0f1c271934e60282d0927360205340"
READINESS = "r106/RUN_READINESS.json"
RESOURCE = "r106/phase1_resource.json"
RUN = "r106/run_phase1_v1/"
AUDIT_FILES = ("r106/recount/recount.py", "r106/recount/QA_MANIFEST.json", "r106/recount/README.md",
               "r106/recount/SOURCE_REVIEW.json")
SOURCE_FILES = {"r106/reference106.py", "r106/fixturegen106.py", "r106/kernel106.py",
                "r106/phase1.py", "r106/test_engineering106.py", "r106/QA_MANIFEST.json",
                "r106/ENVIRONMENT.json", "audit/run_bounded_agg.py"}
INPUT_FILES = {"r106/PREREGISTRATION.md", "r106/public_fixtures.json", "k4kit/data/quad_log10.f32"}
COMPLETE_FILES = {"STARTED.json", "PROGRESS.json", "CONTROLS.json", "PROPOSALS.jsonl",
                  "RETAINED.jsonl", "FIXTURE_RESULTS.json", "FINAL_STATES.json",
                  "ORACLE_DIAGNOSTICS.json", "RESULTS.json", "WRITING_TIME.json"}
STATE_FIELDS = ("A", "B", "b", "c", "starts", "primer", "ranks", "plaintext",
                "integer_score", "L", "s1", "s2")
PROPOSAL_FIELDS = {"fixture", "start", "proposal", "type", "u", "v", "old_integer_score",
                   "proposed_integer_score", "acceptance_word", "accepted", "retained",
                   "overall_retained", "acceptance_applied", "reference_agreement",
                   "production_seconds", "construction_and_decision_seconds",
                   "application_and_retention_seconds"}
NOMINATION = "DEVELOPMENT_ONLY_NOT_NOMINATED"
JOB_BUDGET = {"max_wall_seconds": 600, "max_cpu_seconds": 600, "max_ram_mb": 2048}
AUDIT_BUDGET = {"max_wall_seconds": 120, "max_cpu_seconds": 120, "max_ram_mb": 512}
THREAD_KEYS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")
CONTROL_COUNTS = {"fixtures": 20, "changed_states": 320, "plaintext_corruptions": 76,
                  "ciphertext_corruptions": 76, "lost_updates": 20, "malformed_rejections": 180,
                  "roundtrips": 20, "acceptance_cases": 80, "retention_cases": 20}


class AuditFailure(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise AuditFailure(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def equal(actual, expected, label):
    # JSON equality also distinguishes true/1 and 1/1.0, unlike Python ==.
    need(encode(actual) == encode(expected), label + " differs")


def parse(raw):
    def pairs(items):
        value = {}
        for key, child in items:
            need(key not in value, "duplicate JSON key")
            value[key] = child
        return value

    def number(token):
        value = float(token)
        need(math.isfinite(value), "nonfinite JSON number")
        return value

    def bad_constant(token):
        raise AuditFailure("nonfinite JSON constant: " + token)

    return json.loads(raw, object_pairs_hook=pairs, parse_float=number, parse_constant=bad_constant)


def duration(value, label, *, positive=True, resolution=0.0):
    need(type(value) in (int, float) and math.isfinite(value), label + " is nonfinite/non-numeric")
    need(value >= 0 and (not positive or value > 0), label + " is negative/unresolved")
    need(not positive or value >= resolution, label + " is below timer resolution")
    return value


def safe_path(path):
    need(isinstance(path, str) and path and "\\" not in path and ":" not in path
         and "\n" not in path and "\r" not in path, "unsafe Git path")
    p = PurePosixPath(path)
    need(not p.is_absolute() and all(part not in (".", "..") for part in p.parts)
         and str(p) == path, "noncanonical Git path")
    return path


def manifest(raw):
    values = {}
    for line in raw.decode("ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})[ \t]+(\S+)", line)
        need(match is not None, "malformed SHA-256 manifest line")
        digest, path = match.groups()
        safe_path(path)
        need(path not in values, "duplicate manifest path")
        values[path] = digest
    need(values, "empty manifest")
    return values


class Git:
    def __init__(self):
        self.cache = {}
        self.cached_bytes = 0

    def command(self, *args):
        return subprocess.check_output(["git", "-C", str(ROOT), *args], stderr=subprocess.PIPE)

    def commit(self, commit):
        need(isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit), "full commit SHA required")
        need(self.command("rev-parse", "--verify", commit + "^{commit}").decode().strip() == commit,
             "commit does not exist")

    def ancestor(self, first, second):
        self.command("merge-base", "--is-ancestor", first, second)

    def blob(self, commit, path):
        safe_path(path)
        key = (commit, path)
        if key not in self.cache:
            spec = commit + ":" + path
            size = int(self.command("cat-file", "-s", spec))
            need(0 <= size <= 64 * 2**20, "frozen blob exceeds 64 MiB limit")
            need(self.cached_bytes + size <= 192 * 2**20, "frozen inputs exceed 192 MiB limit")
            raw = self.command("cat-file", "blob", spec)
            need(len(raw) == size, "Git blob size changed")
            self.cache[key] = raw
            self.cached_bytes += size
        return self.cache[key]

    def files(self, commit, prefix):
        raw = self.command("ls-tree", "-r", "--name-only", commit, "--", prefix)
        return set(raw.decode("utf-8").splitlines())


class Stream:
    """Independent registered SHA-256 counter stream; no fixturegen import."""
    def __init__(self, domain):
        self.domain = domain.encode("ascii")
        self.used = 0
        self.block = None

    def word(self):
        block_number, position = divmod(self.used, 8)
        if position == 0:
            payload = b"R106-P1-20261219-v1\0" + self.domain + b"\0" + struct.pack(">Q", block_number)
            self.block = struct.unpack(">8I", hashlib.sha256(payload).digest())
        self.used += 1
        return self.block[position]

    def below(self, modulus):
        cutoff = (2**32 // modulus) * modulus
        while True:
            value = self.word()
            if value < cutoff:
                return value % modulus

    def alphabet(self):
        value = list(AZ)
        for last in range(25, 0, -1):
            chosen = self.below(last + 1)
            value[last], value[chosen] = value[chosen], value[last]
        return "".join(value)


def check_freezes(git, audit_commit, result_commit, report):
    for commit in (REGISTRATION_COMMIT, AUTHOR_COMMIT, audit_commit, result_commit):
        git.commit(commit)
    git.ancestor(REGISTRATION_COMMIT, AUTHOR_COMMIT)
    git.ancestor(AUTHOR_COMMIT, result_commit)
    git.ancestor(AUTHOR_COMMIT, audit_commit)
    need(result_commit == RESULT_COMMIT, "another result freeze is not registered for this recount")
    need(audit_commit != result_commit, "audit code and results require separate freezes")
    audit_pins = {}
    for path in AUDIT_FILES:
        frozen = git.blob(audit_commit, path)
        need((ROOT / path).read_bytes() == frozen, "audit source differs from its frozen commit: " + path)
        audit_pins[path] = sha(frozen)
    qa = parse(git.blob(audit_commit, "r106/recount/QA_MANIFEST.json"))
    equal(qa["resource_budget"], AUDIT_BUDGET, "audit resource budget")
    audit_review = parse(git.blob(audit_commit, "r106/recount/SOURCE_REVIEW.json"))
    need(audit_review["schema"] == "r106-recount-source-review-v1"
         and audit_review["independence"] == "SAME_MODEL_CODE_REVIEW"
         and audit_review["decision"] == "APPROVE_POST_FREEZE_RECOUNT"
         and bool(audit_review["reviewer"]) and bool(audit_review["reviewer_model_or_person"])
         and audit_review["execution_performed"] is False, "auditor requires a named pre-execution source review")
    equal(audit_review["reviewed_files"], {path: value for path, value in audit_pins.items()
                                         if path != "r106/recount/SOURCE_REVIEW.json"}, "auditor reviewed source hashes")
    # This command itself must be resource-bounded, rather than a test invocation.
    parent = [p.decode() for p in Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0") if p]
    need(any(p.endswith("audit/run_bounded_agg.py") for p in parent), "aggregate wrapper must be direct parent")
    need("--manifest" in parent, "audit wrapper manifest absent")
    need(Path(parent[parent.index("--manifest") + 1]).resolve() == HERE / "QA_MANIFEST.json",
         "audit wrapper uses another manifest")
    need(sha((ROOT / "audit/run_bounded_agg.py").read_bytes()) == WRAPPER_SHA, "audit wrapper bytes changed")
    source_raw = git.blob(AUTHOR_COMMIT, "r106/SOURCE.sha256")
    input_raw = git.blob(AUTHOR_COMMIT, "r106/INPUTS.sha256")
    need(sha(source_raw) == SOURCE_SHA and sha(input_raw) == INPUTS_SHA, "author manifest pin mismatch")
    sources, inputs = manifest(source_raw), manifest(input_raw)
    need(set(sources) == SOURCE_FILES and set(inputs) == INPUT_FILES, "author manifest paths changed")
    for path, expected in {**sources, **inputs}.items():
        need(sha(git.blob(AUTHOR_COMMIT, path)) == expected, "author source/input mismatch: " + path)
    need(inputs["r106/PREREGISTRATION.md"] == REGISTRATION_SHA
         and sha(git.blob(REGISTRATION_COMMIT, "r106/PREREGISTRATION.md")) == REGISTRATION_SHA,
         "registration pin mismatch")
    need(inputs["k4kit/data/quad_log10.f32"] == MODEL_SHA
         and sources["r106/reference106.py"] == REFERENCE_SHA
         and sources["audit/run_bounded_agg.py"] == WRAPPER_SHA, "reference/model/wrapper pin mismatch")
    report["provenance"] = {"registration_commit": REGISTRATION_COMMIT, "author_source_commit": AUTHOR_COMMIT,
        "author_source_manifest_sha256": SOURCE_SHA, "author_input_manifest_sha256": INPUTS_SHA,
        "audit_source_commit": audit_commit, "audit_source_files": audit_pins,
        "audit_source_review": audit_review,
        "result_freeze_commit": result_commit, "auditor_parent_command": parent,
        "author_sources": sources, "author_inputs": inputs}
    # Result bytes are not accessed until all source-freeze checks above pass.
    result_raw = git.blob(result_commit, RESULT_MANIFEST)
    need(sha(result_raw) == RESULT_MANIFEST_SHA, "registered result manifest hash changed")
    pins = manifest(result_raw)
    run_paths = git.files(result_commit, RUN)
    need(set(pins) == run_paths | {RESOURCE, READINESS}, "result manifest does not cover exactly all run files/readiness/resources")
    for path, expected in pins.items():
        need(sha(git.blob(result_commit, path)) == expected, "frozen result hash mismatch: " + path)
    ready = parse(git.blob(result_commit, READINESS))
    need(ready["schema"] == "r106-phase1-readiness-v1"
         and ready["status"] == "APPROVED_FOR_ONE_PHASE1_JOB"
         and ready["registration_commit"] == REGISTRATION_COMMIT
         and ready["source_commit"] == AUTHOR_COMMIT
         and ready["SOURCE.sha256"] == SOURCE_SHA and ready["INPUTS.sha256"] == INPUTS_SHA,
         "readiness source/registration mismatch")
    review = ready["review"]
    need(review["independence"] in ("SAME_MODEL_CODE_REVIEW", "DIFFERENT_MODEL_OR_PERSON")
         and review["decision"] == "APPROVE_PHASE1_SOURCE_AND_RUN"
         and review["source_commit"] == AUTHOR_COMMIT
         and bool(review["reviewer"]) and bool(review["reviewer_model_or_person"])
         and review["independent_reference_path"] == "r106/reference106.py"
         and review["independent_reference_sha256"] == REFERENCE_SHA
         and review["independent_reference_status"] == "REVIEWED_SEPARATE_CODE_PATH",
         "readiness review mismatch")
    review_path = safe_path(review["path"])
    need(review_path.startswith(("audit/reviews/", "r106/reviews/")), "review path outside registered locations")
    git.commit(review["commit"])
    git.ancestor(AUTHOR_COMMIT, review["commit"])
    git.ancestor(review["commit"], result_commit)
    need(sha(git.blob(review["commit"], review_path)) == review["sha256"], "review freeze hash mismatch")
    readiness_commit = git.command("rev-list", "-1", result_commit, "--", READINESS).decode().strip()
    git.commit(readiness_commit)
    need(readiness_commit != result_commit, "readiness must be separately committed before result freeze")
    git.ancestor(review["commit"], readiness_commit)
    need(git.blob(readiness_commit, READINESS) == git.blob(result_commit, READINESS), "readiness freeze changed")
    report["provenance"].update({"result_manifest_sha256": sha(result_raw), "result_files": pins,
        "readiness_freeze_commit": readiness_commit, "readiness_sha256": pins[READINESS],
        "original_review_independence": review["independence"]})
    return sources, inputs, ready, run_paths


def reference_and_fixtures(git):
    # Only this already reviewed pure-Python reference is executed. No primary
    # kernel, fixture generator or phase1 module is imported, even indirectly.
    raw = git.blob(AUTHOR_COMMIT, "r106/reference106.py")
    need(sha(raw) == REFERENCE_SHA, "literal reference pin mismatch")
    ref = types.ModuleType("r106_frozen_literal_reference")
    exec(compile(raw, AUTHOR_COMMIT + ":r106/reference106.py", "exec"), ref.__dict__)
    model = git.blob(AUTHOR_COMMIT, "k4kit/data/quad_log10.f32")
    need(len(model) == 4 * 26**4 and sha(model) == MODEL_SHA, "quadgram model shape/hash mismatch")
    floats = [value[0] for value in struct.iter_unpack("<f", model)]
    need(all(math.isfinite(value) for value in floats), "nonfinite quadgram entry")
    scores = [round(value * 10000) for value in floats]
    del floats
    text = git.blob(AUTHOR_COMMIT, "r106/PREREGISTRATION.md").decode("utf-8")
    blocks = re.findall(r"```json\n(.*?)\n```", text, re.S)
    need(len(blocks) == 1, "paragraph registration block ambiguous")
    paragraphs = parse(blocks[0])
    need(isinstance(paragraphs, list) and len(paragraphs) == 10, "ten registered paragraphs required")
    expected = {"schema": "r106-phase1-public-fixtures-v1", "purpose": "EXPOSED_DEVELOPMENT_ONLY",
                "seed_prefix": "R106-P1-20261219-v1", "profile": [], "control": []}
    for group, total in (("profile", 10), ("control", 20)):
        for j in range(total):
            if group == "profile":
                L, s1, s2 = j // 2 + 1, 1, -1 if j % 2 == 0 else 1
                normalized = "".join(chr(ord(ch) - 32) if "a" <= ch <= "z" else ch for ch in paragraphs[j])
                letters = "".join(ch for ch in normalized if ch in AZ)
                need(len(letters) >= 97, "registered paragraph too short")
                pt, name, domain = letters[:97], f"F{j:02d}", f"fixture/{j:02d}/keys"
            else:
                L = j // 4 + 1
                s1, s2 = ((1, 1), (1, -1), (-1, 1), (-1, -1))[j % 4]
                pt = "".join(AZ[(i * i + 3 * i + j) % 26] for i in range(97))
                name, domain = f"C{j:02d}", f"control/{j:02d}/keys"
            rng = Stream(domain)
            A, B, c = rng.alphabet(), rng.alphabet(), rng.below(26)
            primer = [rng.below(26) for _ in range(L)]
            ct = ref.encrypt(pt, A, B, L, s1, s2, c, primer)
            again, ranks = ref.decrypt(ct, A, B, L, s1, s2, c, primer)
            need(again == pt, "independent fixture roundtrip failed")
            expected[group].append({"id": name, "index": j, "L": L, "s1": s1, "s2": s2,
                "plaintext": pt, "domain": domain, "A": A, "B": B, "c": c, "primer": primer,
                "ciphertext": ct, "starts": ranks[:L]})
    actual = parse(git.blob(AUTHOR_COMMIT, "r106/public_fixtures.json"))
    equal(actual, expected, "independently reconstructed public fixture bundle")
    return ref, scores, expected


def state(ref, scores, fixture, A, b, c, starts):
    L, s1, s2 = fixture["L"], fixture["s1"], fixture["s2"]
    answer = ref.from_starts(fixture["ciphertext"], A, b, L, s1, s2, c, starts)
    return {"A": A, "B": answer["B"], "b": list(b), "c": c, "starts": list(starts),
            "primer": answer["primer"], "ranks": answer["ranks"], "plaintext": answer["plaintext"],
            "integer_score": ref.score(answer["plaintext"], scores), "L": L, "s1": s1, "s2": s2}


def move(ref, scores, fixture, old, kind, u, v):
    A, b, starts, c = list(old["A"]), old["b"][:], old["starts"][:], old["c"]
    if kind == 0:
        A[u], A[v] = A[v], A[u]
    elif kind == 1:
        b[u], b[v] = b[v], b[u]
    elif kind == 2:
        c = (c + v) % 26
    else:
        starts[u] = (starts[u] + v) % 26
    return state(ref, scores, fixture, "".join(A), b, c, starts)


def record(ref, scores, fixture, value, start, proposal, role):
    result = dict(value, nomination=NOMINATION, fixture_id=fixture["id"],
                  start=start, proposal=proposal, role=role)
    result["witness"] = ref.witness(fixture["ciphertext"], result, scores)
    return result


def jsonl(raw, label, limit):
    lines = raw.splitlines()
    need(0 < len(lines) <= limit and all(line.strip() for line in lines), label + " has blank/extra/missing rows")
    return [parse(line) for line in lines]


def resource_verdict(value):
    need(isinstance(value, dict) and value.get("wrapper") == "audit/run_bounded_agg.py", "wrong resource wrapper")
    equal(value.get("budget"), JOB_BUDGET, "measured job resource budget")
    need(type(value.get("samples")) is int and value["samples"] >= 0
         and value.get("sample_interval_s") == 0.25, "invalid wrapper sampling receipt")
    measures = (("wall_seconds", 600), ("cpu_seconds", 600), ("aggregate_peak_rss_mb", 2048))
    within = True
    for name, maximum in measures:
        within &= duration(value.get(name), "resource " + name, positive=False) <= maximum
    equal(value.get("max_rss_mb"), value["aggregate_peak_rss_mb"], "wrapper aggregate RSS aliases")
    duration(value.get("per_process_peak_rss_mb"), "process peak RSS", positive=False)
    return (value.get("status") == "COMPLETE" and value["samples"] > 0 and type(value.get("exit_code")) is int
            and value["exit_code"] == 0 and value.get("reason") is None and within)


def check_controls(controls):
    need(set(controls) == {"status", "counts", "fixtures"} and controls["status"] == "PASS", "control report failed")
    equal(controls["counts"], CONTROL_COUNTS, "registered control counts")
    expected = []
    for q in range(20):
        L = q // 4 + 1
        s1, s2 = ((1, 1), (1, -1), (-1, 1), (-1, -1))[q % 4]
        expected.append({"id": f"C{q:02d}", "L": L, "s1": s1, "s2": s2,
                         "changed_states": 7 + 3 * L, "boundary_positions": sorted({0, L - 1, L, 96}),
                         "status": "PASS"})
    equal(controls["fixtures"], expected, "registered control coverage")


def check_run_metadata(started, results, ready, ready_raw, sources, inputs, resources, environment):
    need(started["schema"] == "r106-phase1-start-v1" and started["status"] == "STARTED"
         and type(started["attempt"]) is int and started["attempt"] == 1
         and type(started["retries_allowed"]) is int and started["retries_allowed"] == 0
         and type(started["proposal_budget"]) is int and started["proposal_budget"] == 10000,
         "start/attempt/proposal metadata changed")
    equal(started["environment"], environment["required_runtime"], "measured runtime")
    need(environment["workers"] == 1 and environment["numerical_threads"] == 1, "worker/thread contract changed")
    equal(started["machine_details"]["numerical_threads_requested"], {key: "1" for key in THREAD_KEYS}, "numerical thread settings")
    equal(results["machine_details"], started["machine_details"], "machine metadata copies")
    equal(results["provenance"], started["provenance"], "run provenance copies")
    provenance = started["provenance"]
    equal(provenance["ready"], ready, "consumed readiness")
    equal(provenance["source"], sources, "consumed source pins")
    equal(provenance["inputs"], inputs, "consumed input pins")
    need(provenance["readiness_sha256"] == sha(ready_raw), "consumed readiness hash")
    command = started["command"]
    need(isinstance(command, list) and len(command) == 6 and all(isinstance(v, str) for v in command), "measured command shape")
    need(command[0].replace("\\", "/").endswith("r106/phase1.py") and command[1] == "--run", "not the one phase-1 command")
    need(set(command[2::2]) == {"--readiness", "--output"}, "unexpected measured command arguments")
    arguments = dict(zip(command[2::2], command[3::2]))
    need(arguments["--readiness"].replace("\\", "/").endswith(READINESS)
         and arguments["--output"].replace("\\", "/").rstrip("/").endswith(RUN.rstrip("/")), "measured input/output paths changed")
    need(resources["command"][-len(command):] == command, "resource command does not bind this measured driver")
    parent = provenance["parent_command"]
    need(any(v.endswith("audit/run_bounded_agg.py") for v in parent) and "--manifest" in parent and "--log" in parent,
         "measured parent was not the aggregate wrapper")
    need(parent[parent.index("--manifest") + 1].endswith("r106/QA_MANIFEST.json")
         and parent[parent.index("--log") + 1].endswith(RESOURCE), "measured wrapper paths changed")
    need(parent[parent.index("--") + 1:] == resources["command"], "parent/resource commands differ")
    timer = started["timer"]
    need(timer["monotonic"] is True and timer["adjustable"] is False and bool(timer["implementation"]), "timer not monotonic")
    return duration(timer["resolution"], "timer resolution")


def recount_transcript(ref, scores, fixtures, proposals, retained, finals, fixture_results, oracle, startup, resolution):
    need(len(proposals) == 10000 and len(finals) == 90 and len(fixture_results) == len(oracle) == 10,
         "incomplete proposal/final/fixture counts")
    retained_index = proposal_index = final_index = 0
    accepted_total = improvements_total = 0
    summaries = []
    costs = []
    for fidx, f in enumerate(fixtures):
        proposal_rng, acceptance_rng = Stream(f"profile/{fidx:02d}/proposals"), Stream(f"profile/{fidx:02d}/accept")
        type_counts, type_times = [0] * 4, [0.0] * 4
        setup_total = fixture_seconds = 0.0
        overall = None
        overall_start = overall_p = None
        initial_scores = []
        start_summaries = []
        result = fixture_results[fidx]
        for key, expected in (("fixture", f["id"]), ("L", f["L"]), ("s1", f["s1"]), ("s2", f["s2"])):
            equal(result[key], expected, "fixture result " + key)
        need(isinstance(result["starts"], list) and len(result["starts"]) == 4, "four start summaries required")
        for start in range(4):
            initial_rng = Stream(f"profile/{fidx:02d}/start/{start}")
            A, B, c = initial_rng.alphabet(), initial_rng.alphabet(), initial_rng.below(26)
            first = [initial_rng.below(26) for _ in range(f["L"])]
            current = state(ref, scores, f, A, [B.index(ch) for ch in AZ], c, first)
            best, best_p = current, -1
            if overall is None or current["integer_score"] > overall["integer_score"]:
                overall, overall_start, overall_p = current, start, -1
            initial_scores.append({"start": start, "integer_score": current["integer_score"], "interpretation": "RANDOM_INITIAL_STATE_ONLY"})
            need(retained_index < len(retained), "missing initial retained state")
            equal(retained[retained_index], record(ref, scores, f, current, start, -1, "initial_best"), "initial retained state")
            retained_index += 1
            accepted_count = improvement_count = 0
            start_seconds = 0.0
            start_types = [0] * 4
            for p in range(start * 250, (start + 1) * 250):
                row = proposals[proposal_index]
                label = f"{f['id']} start {start} proposal {p}"
                need(isinstance(row, dict) and set(row) == PROPOSAL_FIELDS, label + " schema")
                kind, group = p % 4, p // 4
                d = 1 + proposal_rng.below(25)
                u = group % 26 if kind < 2 else (0 if kind == 2 else group % f["L"])
                v = (u + d) % 26 if kind < 2 else d
                word = acceptance_rng.word()
                for key, expected in (("fixture", f["id"]), ("start", start), ("proposal", p),
                                      ("type", kind), ("u", u), ("v", v), ("acceptance_word", word),
                                      ("old_integer_score", current["integer_score"])):
                    equal(row[key], expected, label + " " + key)
                proposed = move(ref, scores, f, current, kind, u, v)
                equal(row["proposed_integer_score"], proposed["integer_score"], label + " scalar proposed score")
                accepted = ref.accept(current["integer_score"], proposed["integer_score"], word)
                equal(row["accepted"], accepted, label + " acceptance")
                if accepted:
                    current = proposed
                    accepted_count += 1
                improvement = current["integer_score"] > best["integer_score"]
                global_improvement = current["integer_score"] > overall["integer_score"]
                equal(row["retained"], improvement, label + " strict retention")
                equal(row["overall_retained"], global_improvement, label + " overall retention")
                need(row["acceptance_applied"] is True and row["reference_agreement"] is True,
                     label + " not completely reference-checked/applied")
                if improvement:
                    best, best_p = current, p
                    improvement_count += 1
                    need(retained_index < len(retained), "missing strict-improvement retained state")
                    equal(retained[retained_index], record(ref, scores, f, best, start, p, "strict_improvement_best"),
                          label + " retained state/witness")
                    retained_index += 1
                if global_improvement:
                    overall, overall_start, overall_p = current, start, p
                construction = duration(row["construction_and_decision_seconds"], label + " construction", resolution=resolution)
                application = duration(row["application_and_retention_seconds"], label + " application", resolution=resolution)
                elapsed = construction + application
                equal(row["production_seconds"], elapsed, label + " split production timing")
                start_seconds += elapsed
                fixture_seconds += elapsed
                type_times[kind] += elapsed
                type_counts[kind] += 1
                start_types[kind] += 1
                proposal_index += 1
            expected_types = [63, 63, 62, 62] if start % 2 == 0 else [62, 62, 63, 63]
            equal(start_types, expected_types, "per-start proposal-type counts")
            equal(finals[final_index], record(ref, scores, f, best, start, best_p, "final_start_best"), "final start best/witness")
            equal(finals[final_index + 1], record(ref, scores, f, current, start, (start + 1) * 250 - 1, "final_start_state"),
                  "final start current/witness")
            final_index += 2
            saved = result["starts"][start]
            setup = duration(saved["setup_seconds"], "start setup", resolution=resolution)
            setup_total += setup
            expected_start = {"start": start, "setup_seconds": setup, "production_proposal_seconds": start_seconds,
                "proposals": 250, "accepted": accepted_count, "strict_improvements": improvement_count,
                "best_integer_score": best["integer_score"], "final_integer_score": current["integer_score"]}
            equal(saved, expected_start, "start summary")
            start_summaries.append(dict(expected_start, proposal_type_counts=start_types, initial_stream_words=initial_rng.used))
            accepted_total += accepted_count
            improvements_total += improvement_count
        equal(finals[final_index], record(ref, scores, f, overall, overall_start, overall_p, "best_across_four_starts"),
              "global best/witness with first-on-tie selection")
        final_index += 1
        equal(type_counts, [250] * 4, "fixture type counts")
        for key, expected in (("proposal_type_counts", type_counts), ("proposal_type_seconds", type_times),
                              ("proposal_seconds", fixture_seconds), ("four_start_setup_seconds", setup_total),
                              ("proposal_words_consumed", proposal_rng.used), ("acceptance_words_consumed", acceptance_rng.used)):
            equal(result[key], expected, "fixture " + key)
        matrix = duration(result["matrix_setup_seconds"], "matrix setup", resolution=resolution)
        for field in ("reference_and_audit_seconds", "diagnostic_seconds", "fixture_elapsed_seconds"):
            duration(result[field], field, resolution=resolution)
        projection = startup + matrix + setup_total + 100 * fixture_seconds
        equal(result["projected_seconds"], projection, "fixed complete-cost projection")
        equal(result["cost_pass"], projection <= 45.0, "45-second cost decision")
        costs.append(projection)
        # Check exposed oracle records only after initialization/schedule are
        # reconstructed independently from their separate domains.
        true = state(ref, scores, f, f["A"], [f["B"].index(ch) for ch in AZ], f["c"], f["starts"])
        oracle_states = []
        for swaps in range(3):
            if swaps:
                u, v = (0, 25) if swaps == 1 else (12, 13)
                true = move(ref, scores, f, true, 1, u, v)
            changed = [i for i in range(97) if true["plaintext"][i] != f["plaintext"][i]]
            oracle_states.append(dict(true, nomination=NOMINATION, witness=ref.witness(f["ciphertext"], true, scores),
                B_swaps=swaps, positional_agreement=97 - len(changed), affected_chain_count=len({i % f["L"] for i in changed}),
                interpretation="ORACLE_INITIALIZED_DEVELOPMENT_DIAGNOSTIC_ONLY"))
        equal(oracle[fidx], {"fixture": f["id"], "oracle_states": oracle_states, "random_initial_states": initial_scores},
              "oracle diagnostics and four random initial scores")
        summaries.append({"fixture": f["id"], "proposals": 1000, "proposal_type_counts": type_counts,
            "proposal_words_consumed": proposal_rng.used, "acceptance_words_consumed": acceptance_rng.used,
            "proposal_seconds": fixture_seconds, "projected_seconds": projection, "cost_pass": projection <= 45.0,
            "starts": start_summaries})
    need(proposal_index == 10000 and final_index == 90 and retained_index == len(retained), "extra or incomplete transcript/state rows")
    need(retained_index == 40 + improvements_total, "retained history count mismatch")
    return {"fixtures": summaries, "costs": costs, "accepted_proposals": accepted_total,
            "strict_improvements": improvements_total, "retained_witnesses": retained_index}


def run_audit(audit_commit, result_commit):
    report = {"schema": "r106-phase1-independent-recount-v1", "status": "FAIL", "review_label": LABEL,
              "scope": "POST_FREEZE_ENGINEERING_ONLY_NO_RECOVERY_POWER_OR_TARGET_CLAIM",
              "optimizer_executed": False, "new_proposals_generated": 0,
              "result_inputs": "committed Git blobs only", "errors": [],
              "limitations": ["same-model review, not a different-model signoff",
                  "reported timing arithmetic is recounted; clock durations are not remeasured",
                  "control report coverage/counts are checked; the original control job is not rerun"]}
    try:
        need((sys.float_info.radix, sys.float_info.mant_dig, sys.float_info.rounds) == (2, 53, 1), "IEEE binary64 nearest rounding required")
        git = Git()
        sources, inputs, ready, run_paths = check_freezes(git, audit_commit, result_commit, report)
        resources = parse(git.blob(result_commit, RESOURCE))
        report["resource_receipt"] = resources
        if not resource_verdict(resources):
            report.update(status="INCOMPLETE", engineering_verdict="INCOMPLETE", resource_verdict="INCOMPLETE")
            report["errors"].append("wrapper failure or resource overrun overrides any provisional engineering verdict")
            return report
        report["resource_verdict"] = "COMPLETE"
        need(run_paths == {RUN + name for name in COMPLETE_FILES}, "complete result file set differs or contains a failure/extra attempt artifact")
        docs = {name: parse(git.blob(result_commit, RUN + name)) for name in COMPLETE_FILES if name.endswith(".json")}
        started, results = docs["STARTED.json"], docs["RESULTS.json"]
        environment = parse(git.blob(AUTHOR_COMMIT, "r106/ENVIRONMENT.json"))
        resolution = check_run_metadata(started, results, ready, git.blob(result_commit, READINESS),
                                        sources, inputs, resources, environment)
        startup = duration(started["startup_seconds"], "startup", resolution=resolution)
        equal(results["startup_seconds"], startup, "startup copies")
        check_controls(docs["CONTROLS.json"])
        equal(results["control_counts"], CONTROL_COUNTS, "results control counts")
        equal(results["fixtures"], docs["FIXTURE_RESULTS.json"], "fixture result copies")
        equal(results["counters"], docs["PROGRESS.json"], "progress copies")
        ref, scores, fixtures = reference_and_fixtures(git)
        proposals = jsonl(git.blob(result_commit, RUN + "PROPOSALS.jsonl"), "proposals", 10000)
        retained = jsonl(git.blob(result_commit, RUN + "RETAINED.jsonl"), "retained history", 10040)
        recount = recount_transcript(ref, scores, fixtures["profile"], proposals, retained,
            docs["FINAL_STATES.json"], docs["FIXTURE_RESULTS.json"], docs["ORACLE_DIAGNOSTICS.json"], startup, resolution)
        counters = {"status": "COMPLETE", "completed_proposals": 10000, "completed_fixtures": 10,
            "proposal_types": [2500] * 4, "reference_comparisons": 10000,
            "retained_witnesses": recount["retained_witnesses"], "final_start_witnesses": 80,
            "completed_starts": 40, "global_best_witnesses": 10, "nomination": NOMINATION}
        equal(docs["PROGRESS.json"], counters, "exact final progress/counters")
        ordered = sorted(recount["costs"])
        verdict = "FEASIBLE_FOR_DEVELOPMENT" if all(cost <= 45.0 for cost in ordered) else "COST_NO_GO"
        equal(results["projected_max_seconds"], ordered[-1], "maximum projection")
        equal(results["projected_median_seconds"], (ordered[4] + ordered[5]) / 2, "median projection")
        for key, expected in (("schema", "r106-phase1-results-v1"), ("verdict", verdict),
            ("scope", "ENGINEERING_ONLY_NO_RECOVERY_POWER_OR_TARGET_CLAIM"), ("proposal_count", 10000),
            ("full_S105_calls", 0), ("retries", 0), ("projection_cap_seconds", 45.0),
            ("case_ceiling_seconds", 60.0), ("output_state_count", 90),
            ("production_architecture", "NumPy exact rank updates and full 94-quadgram integer rescore"),
            ("resource_status", "PENDING_WRAPPER_RECEIPT; overrun overrides engineering verdict")):
            equal(results[key], expected, "results " + key)
        for key in ("control_seconds", "measured_phase_seconds", "output_writing_seconds_before_final_receipt"):
            duration(results[key], key, resolution=resolution)
        writing = duration(docs["WRITING_TIME.json"]["output_writing_seconds_before_this_receipt"], "final writing time", resolution=resolution)
        need(writing >= results["output_writing_seconds_before_final_receipt"], "writing-time chronology reversed")
        memory = results["fixed_array_memory_bytes"]
        for key, expected in (("primary_model", 8 * 26**4), ("one_influence_matrix", 8 * 97 * 26),
                              ("one_context_arrays", 8 * 97 * 30), ("one_state_arrays", 8 * 256)):
            equal(memory[key], expected, "fixed-array byte count " + key)
        need(type(memory["scalar_model_estimate"]) is int and memory["scalar_model_estimate"] > 0,
             "invalid runtime-dependent scalar model memory estimate")
        report.update(status="PASS", engineering_verdict=verdict, counters=counters,
            independently_recomputed_proposed_scores=10000, initial_states=40, final_start_records=80,
            global_best_records=10, retained_history_records=recount["retained_witnesses"],
            complete_state_witnesses=90 + recount["retained_witnesses"], oracle_records_checked=30,
            fixture_recipe_roundtrips=30, scalar_quadgram_windows_per_score=94,
            accepted_proposals=recount["accepted_proposals"], strict_improvements=recount["strict_improvements"],
            projection_cap_seconds=45.0, case_ceiling_seconds=60.0, all_projected_seconds=recount["costs"],
            projected_max_seconds=ordered[-1], projected_median_seconds=(ordered[4] + ordered[5]) / 2,
            fixtures=recount["fixtures"], fixed_array_memory_bytes=memory)
    except (AuditFailure, OSError, ValueError, TypeError, KeyError, IndexError, AssertionError,
            OverflowError, subprocess.SubprocessError) as exc:
        report["engineering_verdict"] = "GATE_FAILED"
        report["errors"].append(type(exc).__name__ + ": " + str(exc))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-source-commit", required=True)
    parser.add_argument("--result-commit", required=True)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args(argv)
    output = args.report.resolve()
    if output.parent != HERE or os.path.lexists(args.report):
        print(json.dumps({"status": "FAIL", "errors": ["report must be a new file directly under r106/recount"]}), file=sys.stderr)
        return 2
    report = run_audit(args.audit_source_commit, args.result_commit)
    report["command"] = [str(Path(__file__).resolve()), *(argv if argv is not None else sys.argv[1:])]
    report["runtime"] = {"python": sys.version, "byteorder": sys.byteorder}
    try:
        with output.open("x", encoding="utf-8") as handle:
            json.dump(report, handle, sort_keys=True, indent=2, allow_nan=False)
            handle.write("\n")
    except OSError as exc:
        report["status"] = "FAIL"
        report["errors"].append("cannot exclusively create report: " + str(exc))
        print(json.dumps(report, sort_keys=True, allow_nan=False), file=sys.stderr)
        return 2
    print(json.dumps({"status": report["status"], "engineering_verdict": report.get("engineering_verdict"),
                      "report": str(output), "review_label": LABEL}), flush=True)
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
