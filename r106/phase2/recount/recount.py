#!/usr/bin/env python3
"""Independent post-freeze R106 phase-2 recount. No optimizer/module imports.

Cipher equations, integer scoring, random streams, construction and outcome
checks are separately expressed using only the standard library. No transient
proposal is constructed or scored. See README.md for the source-review gate.
"""
from __future__ import annotations

import argparse
from array import array
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "r106/phase2/"
AUDIT = BASE + "recount/"
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
PREFIX = b"R106-P2-DEV-v1"
LABEL = "SAME_MODEL_SEPARATE_CODE_PATH_RECOUNT"
REGISTRATION = "aef301645ad6fc8c5f056b44fb6ada20be122b3b"
REGISTRATION_SHA = "dbc0f2191fe74749d9e0ed96117f7c4820ff9a9898eb1b11c8f94fc58b9bc0ca"
SOURCE = "b1f71c11410b3cbbd082ee90384d9211fa59d367"
REVIEW = "c35696c1e38cd71fe92d02be42278de2e1f78da9"
READY = "a5371f6142b573143a335b03df7f8f26c102d293"
RESULT_COMMITS = {"joint": "fddad6632497e399f877d6db99137586605b20e7",
                  "baseline": "975ed2be0207299fe8f6e0e9fe8f24917c92910c",
                  "evaluation": "0687d4af24a685af77580bc760a3e24b1becc599"}
EVALUATION_MANIFEST_SHA = "c5d0be4723e23c9ce9c93e9c4842a2859afefc7aef1ed22ea13ee336ef4e239d"
MANIFEST_PINS = {
    "SOURCE.sha256": "cfa60b542063d53713a5c7a62ace77b398a92f19be219b7eb08d84570f2cf156",
    "INPUTS.sha256": "d0a0b4426e8661efceba6565423562f81acb06d0facaea881591ae40ab3182e2",
    "TRUTH.sha256": "800907e874ee32dbbd110fdb5a04caed2f298a4a4b6004612bdd5fa7298c7ef6",
    "BUILD_INPUTS.sha256": "83042edf319960fdb91c21235189a0ee95528cb57fddc949a9d3010cd1b3552e",
}
MODEL_SHA = "d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43"
WRAPPER_SHA = "95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7"
KERNEL_SHA = "782c3525a828760b8dcf5c8404b0a12ba95d83c7f875a4e2755eac01278c2b6f"
REFERENCE_SHA = "24f5b2db2ecf09034bbbb9a64850d752e893244111d12928901bbf2a3027ad37"
S105_SHA = "ba31ac473b072280c198b326690fb242591aed25681a673f676dad77a13368c0"
PHASE1_COMMIT = "ca848a6e534e90730969c255bc26fe3c1d8c0759"
PHASE1_INPUT_SHA = "334630280a0338d3d580c518edd704aa56d2517a539d4114950d26a657f62d67"
TEXT_SHA = "13c15b38b14367ec04608fca2e7faa878e3f9a6ab775cc4289fd70654a35a6de"
AUDIT_FILES = {AUDIT + name for name in ("recount.py", "test_recount.py", "README.md", "QA_MANIFEST.json", "ENGINEERING_QA.json")}
SOURCE_FILES = {BASE + name for name in (
    "protocol2.py", "build2.py", "search2.py", "controls2.py", "jobs2.py", "freeze2.py", "evaluate2.py",
    "test_engineering2.py", "README.md", "ENVIRONMENT.json", "QA_MANIFEST.json", "BASELINE_QA.json",
    "EVALUATION_QA.json", "ENGINEERING_QA.json", "PREPARATION_QA.json")}
SOURCE_FILES |= {"audit/run_bounded_agg.py", "r105/solve105.py", "r106/kernel106.py", "r106/reference106.py"}
PATH_SETS = {"SOURCE.sha256": SOURCE_FILES,
             "INPUTS.sha256": {BASE + "inputs/challenges.json", "k4kit/data/quad_log10.f32"},
             "TRUTH.sha256": {BASE + "public_truth/TRUTH.json"},
             "BUILD_INPUTS.sha256": {BASE + "PREREGISTRATION.md", BASE + "PUBLIC_TEXTS.md", "r106/public_fixtures.json"}}
OUTPUT_DIR = {"joint": "joint_v1/", "baseline": "baselines_v1/", "evaluation": "evaluation_v1/"}
OUTPUT_MANIFEST = {"joint": "JOINT_OUTPUTS.sha256", "baseline": "BASELINE_OUTPUTS.sha256", "evaluation": "EVALUATION_OUTPUTS.sha256"}
BUDGETS = {"joint": (1800, 1800, 2048), "baseline": (180, 180, 2048), "evaluation": (300, 300, 2048)}
AUDIT_BUDGET = {"max_wall_seconds": 300, "max_cpu_seconds": 300, "max_ram_mb": 2048, "max_retries": 0}
RUNTIME = {"python_version": "3.12.16", "numpy_version": "2.3.5", "system": "Linux", "machine": "x86_64", "byteorder": "little"}
T0 = (3.5, 10.0, 30.0, 100.0)
SIGN_PAIRS = ((1, -1), (1, 1), (-1, 1), (-1, -1))
STATE_FIELDS = ("A", "B", "b", "c", "starts", "primer", "ranks", "plaintext", "integer_score", "L", "s1", "s2")
NOM_NONE = "UNASSESSED_DEVELOPMENT_STATE"
CONTROL_COUNTS = {"lag_sign_settings": 20, "initial_states": 80, "proposals": 1600, "independent_scores": 1600,
                  "acceptance_decisions": 1600, "retained_state_checks": 1600, "complete_witnesses": 160,
                  "corrupt_witness_rejections": 80, "invalid_boundary_rejections": 40}


class AuditFailure(ValueError):
    pass


class Incomplete(AuditFailure):
    pass


def need(condition, message):
    if not condition:
        raise AuditFailure(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def same(actual, expected, label):
    # Preserve JSON numeric/boolean types, rather than Python's True == 1.
    need(canonical(actual) == canonical(expected), label + " differs")


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def number(token):
        value = float(token)
        need(math.isfinite(value), "nonfinite JSON number")
        return value
    def invalid(_):
        raise AuditFailure("nonfinite JSON constant")
    return json.loads(raw, object_pairs_hook=pairs, parse_float=number, parse_constant=invalid)


def keys(value, expected, label):
    need(type(value) is dict and set(value) == set(expected), label + " fields differ")


def integer(value, lo, hi, label):
    need(type(value) is int and lo <= value <= hi, label + " is outside its integer range")
    return value


def metric(value, lo, hi, label):
    need(type(value) in (int, float) and math.isfinite(value) and lo <= value <= hi, label + " is invalid")
    return value


def path_ok(value):
    need(type(value) is str and value and not any(ch in value for ch in ("\\", ":", "\n", "\r", "\0")), "unsafe Git path")
    path = PurePosixPath(value)
    need(not path.is_absolute() and str(path) == value and not {".", ".."} & set(path.parts), "noncanonical Git path")
    return value


def manifest(raw, expected=None):
    result = {}
    for line in raw.decode("ascii").splitlines():
        matched = re.fullmatch(r"([0-9a-f]{64})[ \t]+(\S+)", line)
        need(matched is not None, "malformed manifest line")
        digest, path = matched.groups()
        path_ok(path)
        need(path not in result, "duplicate manifest path")
        result[path] = digest
    need(result and (expected is None or set(result) == set(expected)), "manifest path set differs")
    return result


class GitStore:
    """Local immutable blobs only; no fetch, checkout, import, or persistent blob cache."""
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.verified = {}

    def run(self, *args):
        result = subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, timeout=30)
        need(result.returncode == 0, "Git read failed: " + args[0])
        return result.stdout

    def commit(self, value):
        need(type(value) is str and re.fullmatch(r"[0-9a-f]{40}", value), "full Git commit required")
        need(self.run("rev-parse", "--verify", value + "^{commit}").decode().strip() == value, "Git commit differs")
        return value

    def ancestor(self, first, second):
        self.run("merge-base", "--is-ancestor", self.commit(first), self.commit(second))

    def tree(self, revision, path):
        path_ok(path.rstrip("/"))
        rows = self.run("ls-tree", "-r", "-z", revision, "--", path).split(b"\0")
        result = set()
        for row in rows:
            if row:
                header, name = row.split(b"\t", 1)
                mode, kind, _ = header.split()
                need(mode in (b"100644", b"100755") and kind == b"blob", "nonregular frozen file")
                result.add(path_ok(name.decode("utf-8")))
        return result

    def blob(self, revision, path, limit=256 * 2**20):
        path_ok(path)
        spec = self.commit(revision) + ":" + path
        size = int(self.run("cat-file", "-s", spec))
        need(0 <= size <= limit, "frozen blob exceeds the declared 256-MiB per-file bound")
        raw = self.run("cat-file", "blob", spec)
        need(len(raw) == size, "Git blob size differs")
        return raw

    def json(self, revision, path):
        return parse(self.blob(revision, path))

    def verify_manifest(self, revision, path, expected_paths=None, expected_sha=None):
        raw = self.blob(revision, path, 2**20)
        need(expected_sha is None or sha(raw) == expected_sha, "manifest digest differs: " + path)
        pins = manifest(raw, expected_paths)
        for name, digest in pins.items():
            need(self.tree(revision, name) == {name}, "missing/nonregular frozen file: " + name)
            need(sha(self.blob(revision, name)) == digest, "frozen file digest differs: " + name)
            self.verified[revision + ":" + name] = digest
        return pins, sha(raw)


class Stream:
    """Separate indexed SHA implementation, independent of protocol2.CounterStream."""
    def __init__(self, domain):
        self.domain = domain
        self.used = 0
        self.block = b""

    def word(self):
        block_number, slot = divmod(self.used, 8)
        if slot == 0:
            self.block = hashlib.sha256(PREFIX + b"\0" + self.domain.encode("ascii") + b"\0" + struct.pack(">Q", block_number)).digest()
        self.used += 1
        return int.from_bytes(self.block[4 * slot:4 * slot + 4], "big")

    def below(self, modulus):
        integer(modulus, 1, 2**32, "stream modulus")
        limit = (2**32 // modulus) * modulus
        while True:
            value = self.word()
            if value < limit:
                return value % modulus

    def shuffled(self, values):
        values = list(values)
        for end in range(len(values) - 1, 0, -1):
            pick = self.below(end + 1)
            values[pick], values[end] = values[end], values[pick]
        return values

    def record(self):
        return {"domain": self.domain, "words_consumed": self.used,
                "blocks_generated": (self.used + 7) // 8,
                "buffer_position": (self.used - 1) % 8 + 1 if self.used else 0}


def stream_names(ident, start):
    return {"initial": f"solve/{ident}/start/{start}", "proposal": f"solve/{ident}/proposals/{start}",
            "acceptance": f"solve/{ident}/accept/{start}"}


def alphabet(value):
    need(type(value) is str and len(value) == 26 and set(value) == set(AZ), "invalid alphabet permutation")
    return {letter: rank for rank, letter in enumerate(value)}


def letters(value):
    need(type(value) is str and len(value) == 97 and set(value) <= set(AZ), "expected 97 A-Z letters")
    return value


def vector(value, length, label):
    need(type(value) is list and len(value) == length, label + " length differs")
    for item in value:
        integer(item, 0, 25, label)


def encrypt(plaintext, A, B, lag, s1, s2, constant, primer, resets=None):
    a = alphabet(A)
    alphabet(B)
    letters(plaintext)
    integer(lag, 1, 5, "lag")
    need(type(s1) is type(s2) is int and s1 in (-1, 1) and s2 in (-1, 1), "invalid signs")
    integer(constant, 0, 25, "constant")
    vector(primer, lag, "primer")
    result = []
    for position, letter in enumerate(plaintext):
        if position < lag:
            additive = primer[position]
        elif resets is not None and position in resets:
            additive = resets[position]
        else:
            additive = s2 * a[plaintext[position - lag]] + constant
        result.append(B[(s1 * a[letter] + additive) % 26])
    return "".join(result)


def decrypt(ciphertext, A, B, lag, s1, s2, constant, primer, resets=None):
    # Reconstruct preceding ranks rather than consult any saved plaintext trace.
    b = alphabet(B)
    ranks = []
    for position, letter in enumerate(ciphertext):
        if position < lag:
            additive = primer[position]
        elif resets is not None and position in resets:
            additive = resets[position]
        else:
            additive = s2 * ranks[position - lag] + constant
        ranks.append((b[letter] - additive) * s1 % 26)
    return "".join(A[rank] for rank in ranks), ranks


def load_scores(raw, expected_sha=MODEL_SHA):
    need(len(raw) == 4 * 26**4 and sha(raw) == expected_sha, "quadgram model size/hash differs")
    need(sys.float_info.radix == 2 and sys.float_info.mant_dig == 53, "binary64 Python floats required")
    result = array("q")
    need(result.itemsize == 8, "signed 64-bit score storage required")
    for (value,) in struct.iter_unpack("<f", raw):
        need(math.isfinite(value), "nonfinite float32 model entry")
        # float32 is exactly representable in binary64; its product with 10000
        # has at most 34 significant binary digits. round implements ties-even.
        converted = round(value * 10000)
        integer(converted, -(2**63), 2**63 - 1, "quantized model entry")
        result.append(converted)
    return result


def score(plaintext, table):
    letters(plaintext)
    indexes = [ord(letter) - 65 for letter in plaintext]
    total = 0
    for i in range(94):
        index = indexes[i] * 17576 + indexes[i + 1] * 676 + indexes[i + 2] * 26 + indexes[i + 3]
        total += table[index]
    return total


def witness(state, challenge, table, baseline=False):
    fields = set(STATE_FIELDS) | {"case", "baseline_name"} if baseline else set(STATE_FIELDS) | {"case", "start", "proposal", "event", "nomination"}
    keys(state, fields, "saved state")
    if not baseline:
        integer(state["start"], 0, 3, "state start")
        integer(state["proposal"], -1, 24999, "state proposal")
        need(type(state["event"]) is str and type(state["nomination"]) is str, "state marker types differ")
    same(state["case"], challenge["id"], "state case")
    for field in ("L", "s1", "s2"):
        same(state[field], challenge[field], "state " + field)
    a, b = alphabet(state["A"]), alphabet(state["B"])
    letters(state["plaintext"])
    vector(state["starts"], state["L"], "chain starts")
    vector(state["ranks"], 97, "saved ranks")
    vector(state["b"], 26, "inverse alphabet")
    need(type(state["integer_score"]) is int, "integer score required")
    forward = encrypt(state["plaintext"], state["A"], state["B"], state["L"], state["s1"], state["s2"], state["c"], state["primer"])
    need(forward == letters(challenge["ciphertext"]), "full forward ciphertext differs")
    inverse, ranks = decrypt(challenge["ciphertext"], state["A"], state["B"], state["L"], state["s1"], state["s2"], state["c"], state["primer"])
    same(inverse, state["plaintext"], "full inverse plaintext")
    same(ranks, state["ranks"], "all 97 ranks")
    same(ranks[:state["L"]], state["starts"], "chain starts")
    same([b[ch] for ch in AZ], state["b"], "inverse-B entries")
    derived = [(b[challenge["ciphertext"][i]] - state["s1"] * a[state["plaintext"][i]]) % 26 for i in range(state["L"])]
    same(derived, state["primer"], "derived primer")
    same(score(state["plaintext"], table), state["integer_score"], "literal integer score")
    return {"forward_ciphertext": forward, "inverse_plaintext": inverse, "positions": 97, "valid": True}


def match_count(left, right):
    letters(left)
    letters(right)
    return sum(left[i] == right[i] for i in range(97))


def recount_streams(challenge, start, saved):
    names = stream_names(challenge["id"], start)
    initial = Stream(names["initial"])
    A = "".join(initial.shuffled(AZ))
    B = "".join(initial.shuffled(AZ))
    constant = initial.below(26)
    starts = [initial.below(26) for _ in range(challenge["L"])]
    proposal, acceptance = Stream(names["proposal"]), Stream(names["acceptance"])
    for cycle in range(1250):
        for slot in range(20):
            if slot < 18:
                proposal.below(26)
                proposal.below(25)
            elif slot == 18:
                proposal.below(25)
            else:
                proposal.below(challenge["L"])
                proposal.below(25)
            acceptance.word()
    same(saved, {"initial": initial.record(), "proposal": proposal.record(), "acceptance": acceptance.record()}, "stream counters")
    return A, B, constant, starts


def normalize(text):
    normalized = "".join(chr(ord(ch) - 32) if "a" <= ch <= "z" else ch for ch in text)
    normalized = "".join(ch for ch in normalized if ch in AZ)
    need(len(normalized) >= 97, "public source paragraph too short")
    return normalized[:97]


def reconstruct_inputs(phase1, prose):
    """Deterministic construction verification; no candidate search or scoring."""
    need(type(phase1) is list and len(phase1) == 10 and type(prose) is list and len(prose) == 10, "public source counts differ")
    def key(rng, lag):
        return {"A": "".join(rng.shuffled(AZ)), "B": "".join(rng.shuffled(AZ)), "c": rng.below(26),
                "primer": [rng.below(26) for _ in range(lag)]}
    def enc(row, plaintext=None, resets=None):
        return encrypt(row["plaintext"] if plaintext is None else plaintext, row["A"], row["B"], row["L"],
                       row["s1"], row["s2"], row["c"], row["primer"], resets)
    rows = []
    for j in range(10):
        lag, signs = j // 2 + 1, SIGN_PAIRS[j % 4]
        rng = Stream(f"positive/{j:02d}/key")
        row = {"name": f"P{j:02d}", "class": "positive", "L": lag, "s1": signs[0], "s2": signs[1],
               "plaintext": letters(phase1[j]["plaintext"]), **key(rng, lag)}
        row.update(ciphertext=enc(row), streams=[rng.record()])
        rows.append(row)
    for lag in range(1, 6):
        rng = Stream(f"uniform/{lag}/text")
        signs = (1, -1) if lag % 2 else (-1, 1)
        ciphertext = "".join(AZ[rng.below(26)] for _ in range(97))
        rows.append({"name": f"U_{lag}", "class": "uniform", "L": lag, "s1": signs[0], "s2": signs[1],
                     "ciphertext": ciphertext, "plaintext": None, "streams": [rng.record()]})
        rng = Stream(f"shuffle/{lag}/key")
        signs = (1, 1) if lag % 2 else (-1, -1)
        row = {"name": f"S_{lag}", "class": "shuffled", "L": lag, "s1": signs[0], "s2": signs[1],
               "plaintext": None, "base_plaintext": normalize(prose[lag - 1]), **key(rng, lag)}
        base = enc(row, row["base_plaintext"])
        route_rng = Stream(f"shuffle/{lag}/route")
        route = route_rng.shuffled(range(97))
        row.update(unshuffled_ciphertext=base, route=route, ciphertext="".join(base[i] for i in route),
                   streams=[rng.record(), route_rng.record()])
        rows.append(row)
    for lag in range(1, 6):
        rng = Stream(f"reset/{lag}/key")
        signs = SIGN_PAIRS[(lag - 1) % 4]
        row = {"name": f"R_{lag}", "class": "reset_rival", "L": lag, "s1": signs[0], "s2": signs[1],
               "plaintext": normalize(prose[lag + 4]), "cut": 48, **key(rng, lag)}
        delta = [rng.below(25) + 1 for _ in range(lag)]
        a = alphabet(row["A"])
        new_primer = [(signs[1] * a[row["plaintext"][48 + j - lag]] + row["c"] + d) % 26 for j, d in enumerate(delta)]
        resets = dict(zip(range(48, 48 + lag), new_primer))
        row.update(reset_deltas=delta, reset_primer=new_primer, ciphertext=enc(row, resets=resets), streams=[rng.record()])
        need(row["ciphertext"] != enc(row), "reset did not change ordinary encryption")
        restored, _ = decrypt(row["ciphertext"], row["A"], row["B"], lag, *signs, row["c"], row["primer"], resets)
        same(restored, row["plaintext"], "reset inverse")
        rows.append(row)
    order = Stream("case-order")
    rows = order.shuffled(rows)
    challenges = []
    for index, row in enumerate(rows):
        row["id"] = f"D{index:03d}"
        challenges.append({key: row[key] for key in ("id", "ciphertext", "L", "s1", "s2")})
        challenges[-1]["streams"] = [stream_names(row["id"], s) for s in range(4)]
    truth = {"schema": "r106-phase2-public-truth-v1", "scope": "EXPOSED_DEVELOPMENT_ONLY", "seed_prefix": PREFIX.decode(),
             "order_stream": order.record(), "phase1_text_source_commit": PHASE1_COMMIT, "phase1_text_file_sha256": PHASE1_INPUT_SHA,
             "registration_commit": REGISTRATION, "public_texts_sha256": TEXT_SHA,
             "unshuffled_generation_order": "P00..P09,U_1,S_1,..,U_5,S_5,R_1..R_5", "cases": rows}
    return {"schema": "r106-phase2-challenges-v1", "cases": challenges}, truth


def resource_complete(value, mode):
    keys(value, ("status", "reason", "exit_code", "wall_seconds", "max_rss_mb", "aggregate_peak_rss_mb",
                 "per_process_peak_rss_mb", "cpu_seconds", "samples", "sample_interval_s", "budget",
                 "semantics", "wrapper", "command"), "aggregate resource receipt")
    wall, cpu, ram = BUDGETS[mode]
    same(value["budget"], {"max_wall_seconds": wall, "max_ram_mb": ram, "max_cpu_seconds": cpu}, "aggregate budget")
    need(value["wrapper"] == "audit/run_bounded_agg.py", "aggregate wrapper differs")
    for field in ("wall_seconds", "cpu_seconds", "aggregate_peak_rss_mb", "max_rss_mb", "per_process_peak_rss_mb"):
        metric(value[field], 0, sys.float_info.max, "aggregate " + field)
    integer(value["samples"], 0, 10**9, "aggregate samples")
    same(value["max_rss_mb"], value["aggregate_peak_rss_mb"], "aggregate RSS alias")
    same(value["sample_interval_s"], 0.25, "aggregate sampling interval")
    same(value["semantics"], "aggregate over the job's process group: sampled resident memory and CPU time; "
         "per-process RLIMIT_AS = max_ram_mb; wall clock of the whole job", "aggregate resource semantics")
    need(type(value["exit_code"]) is int and value["status"] in ("COMPLETE", "INCOMPLETE"), "aggregate status/exit schema")
    if value["status"] == "INCOMPLETE":
        need(type(value["reason"]) is str and value["reason"], "incomplete reason missing")
        return False
    need(value["reason"] is None and value["exit_code"] == 0 and value["samples"] > 0, "COMPLETE resource receipt contradicts itself")
    return value["wall_seconds"] <= wall and value["cpu_seconds"] <= cpu and value["aggregate_peak_rss_mb"] <= ram


def expected_output_paths(mode):
    prefix = BASE + OUTPUT_DIR[mode]
    outer = {BASE + mode + "_resources.json", BASE + mode + "_ATTEMPT.json"}
    if mode == "joint":
        root = {"STARTED.json", "CONTROLS.json", "PROGRESS.json", "CASE_RESULTS.json", "ANSWERS.json", "JOB_RESULT.json"}
        children = {f"D{i:03d}/" + name for i in range(25) for name in
                    ("STDOUT.txt", "STDERR.txt", "RESOURCES.json", "CASE_STARTED.json", "PROGRESS.json", "IMPROVEMENTS.jsonl", "FINAL_STATES.json", "CASE_RESULT.json")}
    elif mode == "baseline":
        root = {"STARTED.json", "JOB_RESULT.json", "RESULTS.json", "PROGRESS.json"}
        children = {name + "/" + file for name in ("P00", "P09") for file in
                    ("BASELINE_INPUT.json", "STDOUT.txt", "STDERR.txt", "RESOURCES.json", "CASE_STARTED.json", "BASELINE_RESULT.json")}
    else:
        root, children = {"STARTED.json", "REPORT.json", "PROGRESS.json", "JOB_RESULT.json"}, set()
    return {prefix + name for name in root | children} | outer


class Bundle:
    def __init__(self, store, revision, mode):
        if revision is None:
            raise Incomplete(mode + " freeze is absent")
        need(revision == RESULT_COMMITS[mode], "result freeze differs from the explicitly published sequence")
        self.store, self.revision, self.mode = store, store.commit(revision), mode
        self.prefix = BASE + OUTPUT_DIR[mode]
        store.ancestor(READY, revision)
        self.pins, self.manifest_sha = store.verify_manifest(revision, BASE + OUTPUT_MANIFEST[mode],
            expected_sha=EVALUATION_MANIFEST_SHA if mode == "evaluation" else None)
        outer = {BASE + mode + "_resources.json", BASE + mode + "_ATTEMPT.json"}
        need(all(path.startswith(self.prefix) or path in outer for path in self.pins), "unscoped output path")
        same(sorted(self.pins), sorted(store.tree(revision, self.prefix) | outer), "complete frozen output tree")
        self.resources = store.json(revision, BASE + mode + "_resources.json")
        if not resource_complete(self.resources, mode):
            raise Incomplete(mode + " aggregate resource failure overrides all result claims")
        same(sorted(self.pins), sorted(expected_output_paths(mode)), "registered complete output file set")
        self.start, self.result = self.read("STARTED.json"), self.read("JOB_RESULT.json")
        self.attempt = store.json(revision, BASE + mode + "_ATTEMPT.json")

    def read(self, name):
        need(self.prefix + name in self.pins, "required frozen output missing")
        return self.store.json(self.revision, self.prefix + name)

    def lines(self, name):
        need(self.prefix + name in self.pins, "required JSONL missing")
        raw = self.store.blob(self.revision, self.prefix + name)
        for line in raw.splitlines(keepends=True):
            need(line.endswith(b"\n") and 0 < len(line) <= 16384 and line.strip(), "invalid/oversized JSONL row")
            yield parse(line)


def check_bundle(bundle, readiness_raw, ready, joint=None, baseline=None):
    mode, start, result, attempt = bundle.mode, bundle.start, bundle.result, bundle.attempt
    need(start["schema"] == "r106-phase2-job-start-v1" and start["mode"] == mode and result["status"] == "COMPLETE", "job start/result schema")
    same(start["joint_freeze"], joint, "declared prior joint freeze")
    same(start["baseline_freeze"], baseline, "declared prior baseline freeze")
    integer(start["pid"], 1, 2**31 - 1, "controller PID")
    same(start["pgid"], start["pid"], "controller process-group leader")
    same(start["retries_allowed"], 0, "job retries")
    provenance = start["provenance"]
    expected = {"source_commit": SOURCE, "readiness_commit": READY, "readiness_sha256": sha(readiness_raw),
                "registration_commit": REGISTRATION, "manifests": MANIFEST_PINS, "review": ready["review"],
                "runtime": RUNTIME, "scope": "EXPOSED_SYNTHETIC_DEVELOPMENT_ONLY",
                "model_provenance": "Full training provenance unresolved"}
    same({key: provenance[key] for key in expected}, expected, "job provenance")
    command = attempt["command"]
    need(type(command) is list and len(command) >= 9 and type(command[0]) is str and command[0].startswith("/"), "job command schema")
    suffix = "/r106/phase2/jobs2.py"
    need(type(command[2]) is str and command[2].endswith(suffix), "job command script differs")
    execution_root = command[2][:-len(suffix)]
    need(execution_root.startswith("/") and str(PurePosixPath(execution_root)) == execution_root and ".." not in PurePosixPath(execution_root).parts, "unsafe execution root")
    expected_command = [command[0], "-I", execution_root + suffix, "--run", mode,
                        "--readiness", execution_root + "/" + BASE + "RUN_READINESS.json", "--readiness-commit", READY]
    if joint is not None:
        expected_command += ["--joint-freeze", joint]
    if baseline is not None:
        expected_command += ["--baseline-freeze", baseline]
    same(command, expected_command, "fixed job command")
    same(bundle.resources["command"], command, "resource/attempt command")
    need(attempt["schema"] == "r106-phase2-exclusive-attempt-v1" and attempt["mode"] == mode
         and attempt["readiness_commit"] == READY and attempt["readiness_sha256"] == sha(readiness_raw)
         and attempt["retry_allowed"] is False, "attempt claim differs")
    same(start["claim_sha256"], bundle.pins[BASE + mode + "_ATTEMPT.json"], "attempt claim hash")
    qa = {"joint": "QA_MANIFEST.json", "baseline": "BASELINE_QA.json", "evaluation": "EVALUATION_QA.json"}[mode]
    expected_wrapper = [command[0], "-I", execution_root + "/audit/run_bounded_agg.py", "--manifest",
                        execution_root + "/" + BASE + qa, "--log", execution_root + "/" + BASE + mode + "_resources.json", "--", *command]
    same(provenance["wrapper_command"], expected_wrapper, "frozen wrapper invocation")
    return execution_root, command[0]


def check_case_resource(bundle, ident, execution_root, python):
    resource, started = bundle.read(ident + "/RESOURCES.json"), bundle.read(ident + "/CASE_STARTED.json")
    need(resource["schema"] == "r106-phase2-case-resources-v1" and resource["status"] == "COMPLETE"
         and resource["reason"] is None and resource["exit_code"] == 0, "case resource failure")
    same(resource["budget"], {"max_wall_seconds": 60.0, "max_cpu_seconds": 60, "max_ram_mb": 2048}, "case budget")
    for field, cap in (("wall_seconds", 60), ("cpu_seconds", 60), ("aggregate_peak_rss_mb", 2048), ("wait4_peak_rss_mb", 2048)):
        metric(resource[field], 0, cap, field)
    integer(resource["samples"], 1, 10**8, "case samples")
    same(resource["sample_interval_s"], 0.02, "case sample interval")
    same(resource["observed_pgids"], [bundle.start["pgid"]], "case group observations")
    same(resource["expected_pgid"], bundle.start["pgid"], "case expected group")
    same(resource["unexpected_descendants"], [], "unexpected descendants")
    same(resource["cleanup"], "DIRECT_CHILD_REAPED_NO_EXPECTED_DESCENDANTS", "case cleanup")
    for field, expected in (("numerical_threads", 1), ("workers", 1), ("retries", 0)):
        same(resource[field], expected, field)
    integer(resource["worker_pid"], 1, 2**31 - 1, "worker PID")
    same(started, {"case": ident, "worker_pid": resource["worker_pid"], "controller_pid": bundle.start["pid"],
                   "pgid": bundle.start["pgid"], "retries_allowed": 0}, "worker start identity")
    same(resource["command"], [python, "-I", execution_root + "/" + BASE + "jobs2.py", "--worker", bundle.mode,
                              "--case", ident, "--parent-pid", str(bundle.start["pid"]), "--parent-pgid", str(bundle.start["pgid"])], "worker command")
    return resource


def check_joint(bundle, challenges, truth_by_id, table, execution):
    controls = bundle.read("CONTROLS.json")
    expected_controls = {"schema": "r106-phase2-controls-v1", "status": "PASS", "counts": CONTROL_COUNTS,
                         "proposal_types": [1280, 160, 80, 80], "scope": "ARTIFICIAL_ALGEBRA_AND_ADAPTER_CONTROLS_ONLY",
                         "reference_sha256": REFERENCE_SHA, "kernel_sha256": KERNEL_SHA, "model_sha256": MODEL_SHA}
    same(controls, expected_controls, "mandatory controls")
    reports, all_finals, all_results, history_total = [], [], [], 0
    for row in challenges:
        ident, planted = row["id"], truth_by_id[row["id"]]
        result, finals = bundle.read(ident + "/CASE_RESULT.json"), bundle.read(ident + "/FINAL_STATES.json")
        keys(result, ("schema", "case", "status", "starts", "nomination", "counters", "worker_solve_seconds",
                      "resource_status", "S105_calls", "model_sha256"), "case result")
        resource = check_case_resource(bundle, ident, *execution)
        need(type(finals) is list and len(finals) == 9 and type(result["starts"]) is list and len(result["starts"]) == 4, "case state/start count")
        need(result["schema"] == "r106-phase2-case-result-v1" and result["case"] == ident and result["status"] == "COMPLETE", "case result identity")
        same(result["S105_calls"], 0, "joint S105 calls")
        same(result["model_sha256"], MODEL_SHA, "case model")
        same(result["resource_status"], "PENDING_EXTERNAL_CASE_WATCHDOG", "case provisional resource marker")
        metric(result["worker_solve_seconds"], 0, resource["wall_seconds"], "worker solve duration")
        for state in finals:
            witness(state, row, table)
        history = iter(bundle.lines(ident + "/IMPROVEMENTS.jsonl"))
        pending = next(history, None)
        history_count, accepted_total, starts_report = 0, 0, []
        for start in range(4):
            stats = result["starts"][start]
            keys(stats, ("start", "T0", "proposals", "proposal_types", "accepted", "accepted_types", "strict_improvements",
                         "best_proposal", "best_integer_score", "final_integer_score", "streams"), "start result")
            same(stats["start"], start, "start order")
            same(stats["T0"], T0[start], "starting temperature")
            same(stats["proposals"], 25000, "proposal count")
            same(stats["proposal_types"], [20000, 2500, 1250, 1250], "move counts")
            need(type(stats["accepted_types"]) is list and len(stats["accepted_types"]) == 4, "accepted-type count")
            for count, maximum in zip(stats["accepted_types"], stats["proposal_types"]):
                integer(count, 0, maximum, "accepted type")
            integer(stats["accepted"], 0, 25000, "accepted count")
            same(stats["accepted"], sum(stats["accepted_types"]), "accepted total")
            expected_initial = recount_streams(row, start, stats["streams"])
            need(pending is not None, "initial retained state absent")
            initial = pending
            witness(initial, row, table)
            same((initial["A"], initial["B"], initial["c"], initial["starts"]), expected_initial, "independent initial state")
            same((initial["start"], initial["proposal"], initial["event"], initial["nomination"]),
                 (start, -1, "initial_best", NOM_NONE), "initial retention marker")
            last, improved = initial, 0
            history_count += 1
            pending = next(history, None)
            while pending is not None and pending["start"] == start:
                witness(pending, row, table)
                integer(pending["proposal"], 0, 24999, "retained proposal")
                need(pending["proposal"] > last["proposal"] and pending["integer_score"] > last["integer_score"], "strict retention order differs")
                same((pending["event"], pending["nomination"]), ("strict_improvement_best", NOM_NONE), "retained marker")
                last, improved = pending, improved + 1
                history_count += 1
                pending = next(history, None)
            best, end = finals[2 * start:2 * start + 2]
            same(best, {**last, "event": "final_start_best"}, "final best/last retention copy")
            same((end["start"], end["proposal"], end["event"], end["nomination"]),
                 (start, 24999, "final_start_state", NOM_NONE), "final current-state marker")
            same(stats["strict_improvements"], improved, "strict improvement count")
            need(improved <= stats["accepted"], "more improvements than acceptances")
            same((stats["best_proposal"], stats["best_integer_score"], stats["final_integer_score"]),
                 (best["proposal"], best["integer_score"], end["integer_score"]), "start summary")
            need(best["integer_score"] >= end["integer_score"], "final state exceeds retained best")
            accepted_total += stats["accepted"]
            pt = planted["plaintext"]
            starts_report.append({"start": start, "best_integer_score": best["integer_score"], "final_integer_score": end["integer_score"],
                                  "best_matches": match_count(best["plaintext"], pt) if pt is not None else None,
                                  "final_matches": match_count(end["plaintext"], pt) if pt is not None else None})
        need(pending is None, "extra/unordered retained history")
        expected_counters = {"schema": "r106-phase2-case-progress-v1", "case": ident, "status": "COMPLETE",
                             "completed_starts": 4, "completed_proposals": 100000, "proposal_types": [80000, 10000, 5000, 5000],
                             "accepted": accepted_total, "retained_states": history_count, "final_states": 9,
                             "active_start": 3, "local_proposal": 24999, "streams": result["starts"][3]["streams"]}
        same(result["counters"], expected_counters, "case complete counters")
        same(bundle.read(ident + "/PROGRESS.json"), expected_counters, "case final progress")
        bests = finals[0:8:2]
        winner = min(range(4), key=lambda s: (-bests[s]["integer_score"], s))
        top = bests[winner]
        agreements = [match_count(top["plaintext"], state["plaintext"]) for state in bests]
        nominated = top["integer_score"] >= -4300000 and max(agreements[s] for s in range(4) if s != winner) >= 90
        same(finals[8], {**top, "event": "best_across_four_starts", "nomination": "NOMINATED_FOR_DEVELOPMENT_REVIEW" if nominated else "NOT_NOMINATED"}, "cross-start winner/tie/copy")
        same(result["nomination"], {"nominated": nominated, "winner_start": winner, "agreements_to_winner": agreements,
                                    "score_threshold_integer": -4300000, "agreement_threshold": 90}, "nomination rule")
        matches = match_count(top["plaintext"], planted["plaintext"]) if planted["plaintext"] is not None else None
        reports.append({"case": ident, "name": planted["name"], "class": planted["class"], "L": row["L"],
                        "integer_score": top["integer_score"], "top_matches": matches,
                        "endpoints": {str(n): matches >= n if matches is not None else None for n in (80, 90, 95, 97)},
                        "nominated": nominated, "winner_start": winner, "start_agreements": agreements,
                        "starts": starts_report, "retained_witnesses": history_count + 9, "case_resources": resource})
        all_finals.extend(finals)
        all_results.append(result)
        history_total += history_count
    counters = {"status": "COMPLETE", "completed_cases": 25, "completed_starts": 100, "completed_proposals": 2500000,
                "retained_states": history_total, "final_states": 225, "proposal_types": [2000000, 250000, 125000, 125000], "S105_calls": 0}
    same(bundle.read("ANSWERS.json"), all_finals, "combined answers")
    same(bundle.read("CASE_RESULTS.json"), all_results, "combined case results")
    same(bundle.read("PROGRESS.json"), counters, "joint progress")
    same(bundle.result, {"schema": "r106-phase2-joint-result-v1", "status": "COMPLETE", "counters": counters,
                         "controls": controls, "candidate_count": 25, "retained_final_state_count": 225,
                         "resource_status": "PENDING_AGGREGATE_WRAPPER", "recovery_verdict": "NOT_EVALUATED_BEFORE_FREEZE",
                         "truth_access": "PROCEDURAL_SEPARATION_ONLY_NO_TRUTH_FILE_READ_BY_SEARCH"}, "joint result")
    return reports, history_total


def check_baselines(bundle, joint, truth_rows, table, reports, execution):
    by_name = {row["name"]: row for row in truth_rows}
    combined, results = [], []
    for name in ("P00", "P09"):
        truth = by_name[name]
        check_case_resource(bundle, name, *execution)
        seed = int.from_bytes(hashlib.sha256(PREFIX + b"/baseline/" + name.encode("ascii")).digest(), "big")
        supplied = {key: truth[key] for key in ("id", "ciphertext", "B", "L", "s1", "s2")}
        supplied.update(baseline_name=name, seed=seed)
        same(bundle.read(name + "/BASELINE_INPUT.json"), supplied, "true-B baseline input")
        result = bundle.read(name + "/BASELINE_RESULT.json")
        state, returned = result["state"], result["solver_return"]
        keys(result, ("schema", "status", "S105_calls", "trace_argument", "seed", "state", "witness", "solver_return", "solver_sha256"), "baseline result")
        same({key: result[key] for key in ("schema", "status", "S105_calls", "trace_argument", "seed", "solver_sha256")},
             {"schema": "r106-phase2-S105-baseline-v1", "status": "COMPLETE", "S105_calls": 1, "trace_argument": None,
              "seed": seed, "solver_sha256": S105_SHA}, "unchanged baseline invocation")
        same(state["B"], truth["B"], "supplied B")
        same(state["baseline_name"], name, "baseline endpoint")
        same(result["witness"], witness(state, truth, table, baseline=True), "baseline full witness copy")
        keys(returned, ("score", "plaintext", "A", "c", "offsets", "grid_size"), "S105 return")
        same(returned, {"score": state["integer_score"] / 10000.0, "plaintext": state["plaintext"], "A": state["A"],
                        "c": state["c"], "offsets": state["starts"], "grid_size": 26**state["L"]}, "S105 adapter and integer score")
        matches = match_count(state["plaintext"], truth["plaintext"])
        joint_report = next(row for row in reports if row["name"] == name)
        combined.append({"name": name, "case": truth["id"], "integer_score": state["integer_score"], "matches": matches,
                         "joint_matches": joint_report["top_matches"], "endpoints": {str(n): matches >= n for n in (80, 90, 95, 97)},
                         "interpretation": "DESCRIPTIVE_SUPPLIED_B_CONTROL_NOT_A_NEW_S105_GATE"})
        results.append(result)
    same(bundle.read("RESULTS.json"), results, "combined baseline results")
    same(bundle.read("PROGRESS.json"), {"status": "COMPLETE", "completed_baselines": 2, "S105_calls": 2}, "baseline progress")
    same(bundle.result, {"schema": "r106-phase2-baseline-result-v1", "status": "COMPLETE", "S105_calls": 2,
                         "joint_answer_freeze": joint.revision, "joint_manifest_sha256": joint.manifest_sha,
                         "recovery_verdict": "NOT_EVALUATED_BEFORE_BASELINE_FREEZE", "resource_status": "PENDING_AGGREGATE_WRAPPER"}, "baseline result")
    return combined


def outcome(reports):
    positive = [row for row in reports if row["class"] == "positive"]
    decoys = [row for row in reports if row["class"] in ("uniform", "shuffled")]
    rivals = [row for row in reports if row["class"] == "reset_rival"]
    same((len(positive), len(decoys), len(rivals)), (10, 10, 5), "outcome denominators")
    endpoints = {str(n): sum(row["top_matches"] >= n for row in positive) for n in (80, 90, 95, 97)}
    lag = {str(i): sum(row["top_matches"] >= 90 for row in positive if row["L"] == i) for i in range(1, 6)}
    recovery = endpoints["90"] >= 6 and endpoints["97"] >= 2 and all(value >= 1 for value in lag.values())
    good = sum(row["nominated"] and row["top_matches"] >= 90 for row in positive)
    wrong = sum(row["nominated"] and row["top_matches"] < 90 for row in positive)
    false_decoys = sum(row["nominated"] for row in decoys)
    rival_dispositions = [{"name": row["name"], "case": row["case"], "matches": row["top_matches"],
                           "interpretation": "EXACT_EQUIVALENT_PLAINTEXT" if row["top_matches"] == 97 else "PARTIAL_OR_WRONG_PLAINTEXT",
                           "written_scope_disposition": "REQUIRED_BEFORE_VALIDATION"} for row in rivals if row["nominated"]]
    admitted = good >= 4 and wrong == 0 and false_decoys == 0 and not rival_dispositions
    return {"development_verdict": "DEV_NO_POWER_V1" if not recovery else "DEV_PASS" if admitted else "RECOVERY_PASS_VALIDATION_BLOCKED",
            "positive_endpoints": endpoints, "positive_90_by_lag": lag, "recovery_bar_pass": recovery,
            "correct_positive_nominations_at_least90": good, "wrong_positive_nominations_below90": wrong,
            "operational_decoy_nominations": false_decoys, "rivals_requiring_disposition": rival_dispositions,
            "rival_endpoints": {str(n): sum(row["top_matches"] >= n for row in rivals) for n in (80, 90, 95, 97)}}


def artificial_controls():
    """One analytic toy witness and seven deliberate corruptions; no data I/O."""
    class ToyScores:
        def __getitem__(self, index):
            integer(index, 0, 26**4 - 1, "toy quadgram index")
            return 12
    challenge = {"id": "ARTIFICIAL", "ciphertext": "FG" + "D" * 95, "L": 2, "s1": 1, "s2": -1}
    state = {"A": AZ, "B": AZ, "b": list(range(26)), "c": 3, "starts": [0, 0], "primer": [5, 6],
             "ranks": [0] * 97, "plaintext": "A" * 97, "integer_score": 94 * 12, "L": 2, "s1": 1, "s2": -1,
             "case": "ARTIFICIAL", "start": 0, "proposal": -1, "event": "initial_best", "nomination": NOM_NONE}
    table = ToyScores()
    witness(state, challenge, table)
    rejected = 0
    for kind in range(7):
        bad = parse(canonical(state))
        if kind == 0:
            bad["primer"][1] += 1
        elif kind == 1:
            bad["plaintext"] = bad["plaintext"][:-1] + "B"
        elif kind == 2:
            bad["integer_score"] += 1
        elif kind == 3:
            bad["starts"][0] = 1
        elif kind == 4:
            bad["b"][0], bad["b"][1] = bad["b"][1], bad["b"][0]
        elif kind == 5:
            bad["ranks"][2] = 1
        else:
            bad["A"] = "A" + AZ[:-1]
        try:
            witness(bad, challenge, table)
        except AuditFailure:
            rejected += 1
        else:
            raise AuditFailure("corrupt artificial witness was accepted")
    same(rejected, 7, "artificial corruption rejection count")
    return {"schema": "r106-phase2-recount-artificial-controls-v1", "status": "PASS", "full_toy_witnesses": 1,
            "corrupt_witnesses_rejected": rejected, "registered_data_reads": 0, "optimizer_calls": 0}


def check_wrapper_paths(parent):
    need(any(Path(part).resolve() == ROOT / "audit/run_bounded_agg.py" for part in parent),
         "direct aggregate wrapper path required")
    for flag, expected in (("--manifest", HERE / "QA_MANIFEST.json"), ("--log", HERE / "RECOUNT_RESOURCES.json")):
        need(parent.count(flag) == 1 and parent.index(flag) + 1 < len(parent)
             and Path(parent[parent.index(flag) + 1]).resolve() == expected, "recount wrapper path differs")


def source_gate(store, audit_commit, review_commit):
    store.ancestor(SOURCE, audit_commit)
    store.ancestor(audit_commit, review_commit)
    store.ancestor(review_commit, store.run("rev-parse", "HEAD").decode().strip())
    need(audit_commit != review_commit, "recount source and review must be separate freezes")
    pins, source_sha = store.verify_manifest(audit_commit, AUDIT + "SOURCE.sha256", AUDIT_FILES)
    for path, digest in pins.items():
        local = ROOT / path
        need(local.is_file() and not local.is_symlink() and sha(local.read_bytes()) == digest, "local recount source differs from freeze")
    need(sha((HERE / "SOURCE.sha256").read_bytes()) == source_sha, "local recount source manifest differs")
    review_path = AUDIT + "SOURCE_REVIEW.json"
    review_raw = store.blob(review_commit, review_path)
    review = parse(review_raw)
    need(review.get("schema") == "r106-phase2-recount-source-review-v1"
         and review.get("decision") == "APPROVE_POST_FREEZE_RECOUNT"
         and review.get("audit_source_commit") == audit_commit and review.get("audit_source_manifest_sha256") == source_sha,
         "named recount source review does not bind this source")
    need(review.get("independence") in ("SAME_MODEL_CODE_REVIEW", "DIFFERENT_MODEL_OR_PERSON")
         and type(review.get("reviewer")) is str and review["reviewer"]
         and type(review.get("reviewer_model_or_person")) is str and review["reviewer_model_or_person"], "review identity/label required")
    same(parse((HERE / "QA_MANIFEST.json").read_bytes())["resource_budget"], AUDIT_BUDGET, "recount budget")
    need(sha((ROOT / "audit/run_bounded_agg.py").read_bytes()) == WRAPPER_SHA, "local aggregate wrapper changed")
    parent = [part.decode() for part in Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0") if part]
    check_wrapper_paths(parent)
    need(os.getpgrp() == os.getpid(), "recount must lead the accounted wrapper process group")
    return {"audit_source_commit": audit_commit, "audit_source_manifest_sha256": source_sha,
            "audit_source_sha256": pins, "review_commit": review_commit, "review_sha256": sha(review_raw), "review": review,
            "wrapper_command": parent}


def author_gate(store):
    for before, after in ((REGISTRATION, SOURCE), (SOURCE, REVIEW), (REVIEW, READY)):
        store.ancestor(before, after)
        need(before != after, "author freeze stages must be distinct")
    need(sha(store.blob(REGISTRATION, BASE + "PREREGISTRATION.md")) == REGISTRATION_SHA, "canonical registration differs")
    # Source and manifest metadata only first. Data blobs are checked after all
    # successful output freezes and chronology have been admitted below.
    for name, expected in MANIFEST_PINS.items():
        raw = store.blob(SOURCE, BASE + name)
        need(sha(raw) == expected, "fixed author manifest differs: " + name)
        manifest(raw, PATH_SETS[name])
    store.verify_manifest(SOURCE, BASE + "SOURCE.sha256", SOURCE_FILES, MANIFEST_PINS["SOURCE.sha256"])
    raw = store.blob(READY, BASE + "RUN_READINESS.json")
    ready = parse(raw)
    need(ready.get("schema") == "r106-phase2-readiness-v1" and ready.get("status") == "APPROVED_FOR_ONE_PHASE2_SEQUENCE"
         and ready.get("registration_commit") == REGISTRATION and ready.get("source_commit") == SOURCE, "author readiness differs")
    same({name: ready[name] for name in MANIFEST_PINS}, MANIFEST_PINS, "readiness manifest pins")
    review = ready["review"]
    need(review["decision"] == "APPROVE_PHASE2_SOURCE_AND_SEQUENCE" and review["source_commit"] == SOURCE
         and review["commit"] == REVIEW and review["independence"] == "SAME_MODEL_CODE_REVIEW"
         and review["independent_reference_path"] == "r106/reference106.py"
         and review["independent_reference_sha256"] == REFERENCE_SHA
         and review["independent_reference_status"] == "REVIEWED_SEPARATE_CODE_PATH", "author source review differs")
    need(sha(store.blob(REVIEW, path_ok(review["path"]))) == review["sha256"], "author review bytes differ")
    return raw, ready


def recount(store, args, report):
    report["audit_provenance"] = source_gate(store, args.audit_commit, args.review_commit)
    report["auditor_controls"] = artificial_controls()
    readiness_raw, ready = author_gate(store)
    joint = Bundle(store, args.joint_freeze, "joint")
    joint_execution = check_bundle(joint, readiness_raw, ready)
    baseline = Bundle(store, args.baseline_freeze, "baseline")
    store.ancestor(joint.revision, baseline.revision)
    need(joint.revision != baseline.revision, "baseline freeze must follow joint freeze")
    baseline_execution = check_bundle(baseline, readiness_raw, ready, joint=joint.revision)
    evaluation = Bundle(store, args.evaluation_freeze, "evaluation")
    store.ancestor(baseline.revision, evaluation.revision)
    need(baseline.revision != evaluation.revision, "evaluation freeze must follow baseline freeze")
    check_bundle(evaluation, readiness_raw, ready, joint=joint.revision, baseline=baseline.revision)
    report["input_freezes"] = {bundle.mode: {"commit": bundle.revision, "manifest_sha256": bundle.manifest_sha,
                                                   "files": len(bundle.pins), "resource_status": "COMPLETE"}
                              for bundle in (joint, baseline, evaluation)}
    for name in ("INPUTS.sha256", "TRUTH.sha256", "BUILD_INPUTS.sha256"):
        store.verify_manifest(SOURCE, BASE + name, PATH_SETS[name], MANIFEST_PINS[name])
    phase1 = store.json(SOURCE, "r106/public_fixtures.json")["profile"]
    prose_raw = store.blob(SOURCE, BASE + "PUBLIC_TEXTS.md").decode("utf-8")
    blocks = re.findall(r"```json\n(.*?)\n```", prose_raw, re.S)
    need(len(blocks) == 1, "registered public prose JSON block differs")
    expected_challenge, expected_truth = reconstruct_inputs(phase1, parse(blocks[0]))
    challenges = store.json(SOURCE, BASE + "inputs/challenges.json")
    truth = store.json(SOURCE, BASE + "public_truth/TRUTH.json")
    same(challenges, expected_challenge, "independently reconstructed challenges")
    same(truth, expected_truth, "independently reconstructed public truth")
    table = load_scores(store.blob(SOURCE, "k4kit/data/quad_log10.f32"))
    reports, total_history = check_joint(joint, challenges["cases"], {row["id"]: row for row in truth["cases"]}, table, joint_execution)
    baselines = check_baselines(baseline, joint, truth["cases"], table, reports, baseline_execution)
    decision = outcome(reports)
    expected_evaluation = {"schema": "r106-phase2-evaluation-v1", "status": "COMPLETE", **decision,
        "scope": "EXPOSED_DEVELOPMENT_ONLY_NO_TARGET_OR_CONCEALED_CERTIFICATION",
        "verified_retained_and_final_witnesses": total_history + 225, "verified_baseline_witnesses": 2,
        "registered_control_counts": CONTROL_COUNTS, "cases": reports, "baselines": baselines,
        "joint_freeze": joint.revision, "baseline_freeze": baseline.revision,
        "manifest_sha256": {"joint": joint.manifest_sha, "baseline": baseline.manifest_sha},
        "resource_status": "PENDING_EVALUATION_WRAPPER", "independent_recount": "REQUIRED_SEPARATELY",
        "replay_limit": "All saved witnesses and deterministic stream draw counts checked; transient 2.5m candidate states are not replayed or claimed saved",
        "key_interpretation": "No literal planted-key equality requirement; gauges and unused letters admit equivalent keys"}
    same(evaluation.read("REPORT.json"), expected_evaluation, "independent evaluation reconstruction")
    same(evaluation.result, expected_evaluation, "evaluation job-result copy")
    same(evaluation.read("PROGRESS.json"), {"status": "COMPLETE", "evaluated_cases": 25,
         "verified_witnesses": total_history + 225, "verified_baseline_witnesses": 2}, "evaluation progress")
    report.update(status="PASS", decision=decision, cases=reports, baselines=baselines,
                  verified_counts={"cases": 25, "starts": 100, "registered_proposal_count": 2500000,
                                   "retained_history_rows": total_history, "final_state_rows": 225,
                                   "baseline_rows": 2, "all_witness_rows": total_history + 227,
                                   "positions_per_witness": 97, "transient_proposals_replayed": 0},
                  fixed_input_construction="MATCH", frozen_evaluation="MATCH", model_sha256=MODEL_SHA,
                  source_manifest_sha256=MANIFEST_PINS["SOURCE.sha256"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-commit", required=True)
    parser.add_argument("--review-commit", required=True)
    parser.add_argument("--joint-freeze", required=True)
    parser.add_argument("--baseline-freeze")
    parser.add_argument("--evaluation-freeze")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    need(not os.path.lexists(args.report), "report already exists; never overwrite evidence")
    report = {"schema": "r106-phase2-independent-recount-v1", "status": "GATE_FAILED", "independence": LABEL,
              "started_utc": datetime.now(timezone.utc).isoformat(), "errors": [], "registered_solver_calls": 0,
              "target_access": False, "source_authored_without_result_access": True,
              "audit_resource_status": "PENDING_EXTERNAL_WRAPPER_RECEIPT",
              "runtime": {"python": platform.python_version(), "implementation": platform.python_implementation(),
                          "system": platform.system(), "machine": platform.machine()},
              "limitations": ["Exposed development; no different-model/person scientific review or concealed recovery certification.",
                              "Every saved witness and deterministic stream count is checked. Transient scores and acceptance decisions are not replayed; completeness relies on the frozen source and recorded work contract.",
                              "Git hashes bind local immutable blobs. Publishing/fetching commits and enforcing the one run across hosts remain coordinator responsibilities.",
                              "PASS requires the enclosing 300-second/2048-MiB wrapper to finish COMPLETE; this report precedes that receipt."],
              "requested_freezes": {"joint": args.joint_freeze, "baseline": args.baseline_freeze, "evaluation": args.evaluation_freeze}}
    store = GitStore()
    try:
        recount(store, args, report)
    except Incomplete as exc:
        report["status"] = "INCOMPLETE"
        report["errors"].append(str(exc))
    except Exception as exc:
        report["errors"].append(type(exc).__name__ + ": " + str(exc))
    finally:
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        report["verified_frozen_files"] = store.verified
        with args.report.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write("\n")
    print(json.dumps({"status": report["status"], "errors": report["errors"], "report": str(args.report)}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
