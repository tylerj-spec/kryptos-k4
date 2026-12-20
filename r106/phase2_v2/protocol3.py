"""Fixed V2 metadata, streams and admission. Import performs no data reads."""
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BASE = "r106/phase2_v2/"
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
PREFIX = b"R106-P2-DEV-v2"
REGISTRATION_COMMIT = "c79e17ae63d762952b50c797ea2c9fd124e10fe5"
REGISTRATION_SHA = "1fd9c5050c6b63cd2eedacd19719072e8e4c25cc79dfed7d0275e84c72930ced"
README_SHA = "45318b16c3d9ca39f4ca69e6e93a1eb6beb28655ab4e8abb30b64128aa8cb16f"
METHOD_REVIEW_PATH = BASE + "REGISTRATION_REVIEW.md"
METHOD_REVIEW_SHA = "cbfe2aad8d490f0b5f1484c35e67ac6f7641bf43da5a6fba9f9cb53e934eae74"
INPUT_SOURCE = "b1f71c11410b3cbbd082ee90384d9211fa59d367"
CHALLENGE_PATH = "r106/phase2/inputs/challenges.json"
CHALLENGE_SHA = "99410cf7e26d6e79ae8b35e99cfa840b07fb3633c5867e0e316c7f41e5a06dce"
TRUTH_PATH = "r106/phase2/public_truth/TRUTH.json"
TRUTH_SHA = "a07a9c20c7b691d372ad3dba5817ca724e5ce9e315adaf6efa8f375cca4cbd2e"
MODEL_PATH = "k4kit/data/quad_log10.f32"
MODEL_SHA = "d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43"
KERNEL_SHA = "782c3525a828760b8dcf5c8404b0a12ba95d83c7f875a4e2755eac01278c2b6f"
REFERENCE_SHA = "24f5b2db2ecf09034bbbb9a64850d752e893244111d12928901bbf2a3027ad37"
WRAPPER_SHA = "95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7"
DEPENDENCIES = {"r106/kernel106.py": KERNEL_SHA, "r106/reference106.py": REFERENCE_SHA, "audit/run_bounded_agg.py": WRAPPER_SHA}
RUNTIME = {"python_version": "3.12.16", "numpy_version": "2.3.5", "system": "Linux", "machine": "x86_64", "byteorder": "little"}
SOURCE_FILES = {BASE + n for n in ("protocol3.py", "retention3.py", "search3.py", "controls3.py", "jobs3.py", "freeze3.py",
    "evaluate3.py", "test_engineering3.py", "SCHEMA.md", "IMPLEMENTATION.md", "ENVIRONMENT.json", "QA_MANIFEST.json",
    "ENGINEERING_QA.json", "EVALUATION_QA.json", "REGISTRATION.json", "README.md")} | set(DEPENDENCIES)
INPUT_PINS = {CHALLENGE_PATH: CHALLENGE_SHA, MODEL_PATH: MODEL_SHA}
TRUTH_PINS = {TRUTH_PATH: TRUTH_SHA}
BUDGETS = {"joint": {"max_wall_seconds": 1800, "max_cpu_seconds": 1800, "max_ram_mb": 2048, "max_retries": 0},
           "evaluation": {"max_wall_seconds": 300, "max_cpu_seconds": 300, "max_ram_mb": 2048, "max_retries": 0}}
QA_NAMES = {"joint": "QA_MANIFEST.json", "evaluation": "EVALUATION_QA.json"}
OUTPUT_NAMES = {"joint": "joint_v2", "evaluation": "evaluation_v2"}
ORDER = (("primary", 0), ("diagnostic", 0), ("primary", 1), ("diagnostic", 1))
STATE_FIELDS = ("A", "B", "b", "c", "starts", "primer", "ranks", "plaintext", "integer_score", "L", "s1", "s2")
META_FIELDS = ("case", "arm", "start", "event", "event_sequence", "state_id", "global_proposal", "block", "local_proposal", "source_state_id")
CONTROL_COUNTS = {"lag_sign_settings":20,"initial_states":80,"proposals":4480,"independent_scores":4560,
    "full_witnesses":4560,"outer_decisions":80,"corrupt_primer_rejections":20,"invalid_lag_rejections":2,"case_stream_receipts":440}

class Failure(ValueError):
    pass

def need(value, message):
    if not value:
        raise Failure(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def digest(path):
    return sha(Path(path).read_bytes())

def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()

def parse(raw):
    def pairs(items):
        out = {}
        for k, v in items:
            need(k not in out, "duplicate JSON key")
            out[k] = v
        return out
    def number(token):
        value = float(token)
        need(math.isfinite(value), "nonfinite JSON number")
        return value
    def invalid(_):
        raise Failure("nonfinite JSON constant")
    return json.loads(raw, object_pairs_hook=pairs, parse_float=number, parse_constant=invalid)

def write_once(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())

def atomic(path, raw):
    path = Path(path)
    temp = path.with_name(path.name + ".tmp")
    with temp.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)

class Stream:
    def __init__(self, domain):
        self.domain, self.words_consumed, self.counter, self.position, self.words = domain, 0, 0, 0, ()
    def word(self):
        if self.position == len(self.words):
            raw = hashlib.sha256(PREFIX + b"\0" + self.domain.encode("ascii") + b"\0" + self.counter.to_bytes(8, "big")).digest()
            self.words = tuple(int.from_bytes(raw[i:i + 4], "big") for i in range(0, 32, 4))
            self.counter += 1
            self.position = 0
        value = self.words[self.position]
        self.position += 1
        self.words_consumed += 1
        return value
    def below(self, n):
        need(type(n) is int and 1 <= n <= 2**32, "invalid modulus")
        limit = 2**32 - 2**32 % n
        while True:
            w = self.word()
            if w < limit:
                return w % n
    def alphabet(self):
        a = list(AZ)
        for i in range(25, 0, -1):
            j = self.below(i + 1)
            a[i], a[j] = a[j], a[i]
        return "".join(a)
    def record(self):
        return {"domain": self.domain, "words_consumed": self.words_consumed, "blocks_generated": self.counter, "buffer_position": self.position}

class Streams:
    def __init__(self):
        self.values = {}
    def new(self, domain):
        need(domain not in self.values, "RNG domain reused")
        self.values[domain] = Stream(domain)
        return self.values[domain]
    def records(self):
        return {k: v.record() for k, v in sorted(self.values.items())}

def linear(T0, t, count):
    need(type(t) is int and type(count) is int and count >= 2 and 0 <= t < count, "temperature coordinate")
    return 0.05 + (T0 - 0.05) * (1 - t / (count - 1))

def accept(old, new, word, temperature):
    need(type(word) is int and 0 <= word < 2**32 and math.isfinite(temperature) and temperature > 0, "acceptance input")
    return new >= old or math.log((word + .5) / 2**32) < (new - old) / (10000 * temperature)

def move(kind, lag, rng):
    if kind < 2:
        u, w = rng.below(26), rng.below(25)
        return kind, u, w if w < u else w + 1
    return (kind, 0, 1 + rng.below(25)) if kind == 2 else (kind, rng.below(lag), 1 + rng.below(25))

def conditional_kind(t):
    return 0 if t % 18 < 16 else 2 if t % 18 == 16 else 3

def joint_kind(t):
    return 0 if t % 20 < 16 else 1 if t % 20 < 18 else 2 if t % 20 == 18 else 3

def git(*args):
    proc = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, timeout=30)
    need(proc.returncode == 0, "Git read failed: " + args[0])
    return proc.stdout

def commit(value):
    need(type(value) is str and re.fullmatch(r"[0-9a-f]{40}", value), "full commit required")
    need(git("rev-parse", value + "^{commit}").decode().strip() == value, "commit identity differs")
    return value

def ancestor(before, after):
    git("merge-base", "--is-ancestor", commit(before), commit(after))

def blob(revision, path, expected=None):
    need(type(path) is str and not Path(path).is_absolute() and ".." not in Path(path).parts and "\\" not in path, "unsafe Git path")
    spec = commit(revision) + ":" + path
    need(0 <= int(git("cat-file", "-s", spec)) <= 128*2**20, "frozen file exceeds128MiB")
    raw = git("show", spec)
    need(expected is None or sha(raw) == expected, "frozen bytes differ: " + path)
    return raw

def manifest(raw, expected=None):
    pins = {}
    for line in raw.decode("ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})[ \t]+([^ \t]+)", line)
        need(match is not None, "malformed manifest")
        digest_, path = match.groups()
        need(path not in pins and not Path(path).is_absolute() and ".." not in Path(path).parts, "duplicate/unsafe manifest path")
        pins[path] = digest_
    need(pins and (expected is None or set(pins) == set(expected)), "manifest path set differs")
    return pins

def manifest_bytes(paths):
    return "".join(digest(ROOT / path) + "  " + path + "\n" for path in sorted(paths)).encode()

def check_readiness(path, revision, mode):
    need(mode in BUDGETS and Path(path).resolve() == HERE / "RUN_READINESS.json", "fixed readiness required")
    raw = Path(path).read_bytes()
    ready = parse(raw)
    need(ready.get("schema") == "r106-v2-readiness-v1" and ready.get("status") == "APPROVED_FOR_ONE_FINAL_V2_JOB", "approved readiness absent")
    need(ready.get("registration_commit") == REGISTRATION_COMMIT, "registration commit differs")
    source = commit(ready["source_commit"])
    ancestor(REGISTRATION_COMMIT, source)
    ancestor(source, revision)
    ancestor(revision, git("rev-parse", "HEAD").decode().strip())
    need(source != REGISTRATION_COMMIT and source != revision, "registration/source/readiness must be distinct")
    need(blob(revision, BASE + "RUN_READINESS.json") == raw, "readiness not already frozen")
    for name, pin in (("REGISTRATION.json", REGISTRATION_SHA), ("README.md", README_SHA)):
        need(digest(HERE / name) == pin, "registered document changed")
        blob(REGISTRATION_COMMIT, BASE + name, pin)
    for name, paths in (("SOURCE.sha256", SOURCE_FILES), ("INPUTS.sha256", INPUT_PINS)):
        frozen = blob(source, BASE + name, ready[name])
        need(frozen == (HERE / name).read_bytes(), "local manifest differs")
        pins = manifest(frozen, paths)
        if name == "INPUTS.sha256":
            need(pins == INPUT_PINS, "registered input/model pins differ")
        for file, h in pins.items():
            need(digest(ROOT / file) == h, "local pinned bytes differ: " + file)
            blob(source, file, h)
    need(manifest(blob(source, BASE + "TRUTH.sha256", ready["TRUTH.sha256"])) == TRUTH_PINS, "truth metadata differs")
    for path_, h in DEPENDENCIES.items():
        need(digest(ROOT / path_) == h, "dependency changed")
    review = ready["review"]
    need(review.get("decision") == "APPROVE_FINAL_V2_SOURCE" and review.get("source_commit") == source
         and review.get("reviewer") and review.get("reviewer_model_or_person")
         and review.get("independence") in ("SAME_MODEL_CODE_REVIEW", "DIFFERENT_MODEL_OR_PERSON"), "named source review absent")
    ancestor(source, review["commit"])
    ancestor(review["commit"], revision)
    need(review["commit"] not in (source, revision), "source/review/readiness must be separate freezes")
    blob(review["commit"], review["path"], review["sha256"])
    method = ready["method_review"]
    need(method == {"commit": REGISTRATION_COMMIT, "path": METHOD_REVIEW_PATH, "sha256": METHOD_REVIEW_SHA}, "method review differs")
    blob(REGISTRATION_COMMIT, METHOD_REVIEW_PATH, METHOD_REVIEW_SHA)
    import numpy as np
    runtime = {"python_version": platform.python_version(), "numpy_version": np.__version__, "system": platform.system(),
               "machine": platform.machine(), "byteorder": sys.byteorder}
    need(runtime == RUNTIME, "registered runtime differs")
    need(parse((HERE / QA_NAMES[mode]).read_bytes())["resource_budget"] == BUDGETS[mode], "job QA budget differs")
    parent = [s.decode() for s in Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0") if s]
    for flag, expected in (("--manifest", HERE / QA_NAMES[mode]), ("--log", HERE / (mode + "_resources.json"))):
        need(parent.count(flag) == 1 and Path(parent[parent.index(flag) + 1]).resolve() == expected, "aggregate wrapper paths differ")
    need(any(Path(s).resolve() == ROOT / "audit/run_bounded_agg.py" for s in parent) and os.getpid() == os.getpgrp(), "direct aggregate wrapper group required")
    return {"source_commit": source, "readiness_commit": revision, "readiness_sha256": sha(raw), "registration_commit": REGISTRATION_COMMIT,
            "manifests": {n: ready[n] for n in ("SOURCE.sha256", "INPUTS.sha256", "TRUTH.sha256")}, "review": review,
            "method_review": method, "runtime": runtime, "wrapper_command": parent, "scope": "EXPOSED_SYNTHETIC_DEVELOPMENT_ONLY"}

def load_challenges():
    raw = (ROOT / CHALLENGE_PATH).read_bytes()
    need(sha(raw) == CHALLENGE_SHA, "fixed challenge bytes differ")
    doc = parse(raw)
    need(set(doc) == {"schema", "cases"} and doc["schema"] == "r106-phase2-challenges-v1" and len(doc["cases"]) == 25, "challenge schema")
    for i, row in enumerate(doc["cases"]):
        need(set(row) == {"id", "ciphertext", "L", "s1", "s2", "streams"} and row["id"] == f"D{i:03d}", "case order/schema")
        need(type(row["ciphertext"]) is str and len(row["ciphertext"]) == 97 and set(row["ciphertext"]) <= set(AZ), "case text schema")
        need(type(row["L"]) is int and 1 <= row["L"] <= 5 and all(type(row[s]) is int and row[s] in (-1, 1) for s in ("s1", "s2")), "case parameters")
        expected = [{"initial": f"solve/{row['id']}/start/{s}", "proposal": f"solve/{row['id']}/proposals/{s}", "acceptance": f"solve/{row['id']}/accept/{s}"} for s in range(4)]
        need(row["streams"] == expected, "legacy stream metadata changed")
    return [{k: row[k] for k in ("id", "ciphertext", "L", "s1", "s2")} for row in doc["cases"]]
