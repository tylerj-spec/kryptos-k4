"""Frozen phase-2 constants, counter streams, serialization and readiness checks.

No truth loading, candidate generation or target-input API is provided here.
"""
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
PHASE1 = HERE.parent
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
PREFIX = b"R106-P2-DEV-v1"
REGISTRATION_COMMIT = "aef301645ad6fc8c5f056b44fb6ada20be122b3b"
REGISTRATION_SHA256 = "dbc0f2191fe74749d9e0ed96117f7c4820ff9a9898eb1b11c8f94fc58b9bc0ca"
TEXTS_SHA256 = "13c15b38b14367ec04608fca2e7faa878e3f9a6ab775cc4289fd70654a35a6de"
PHASE1_COMMIT = "ca848a6e534e90730969c255bc26fe3c1d8c0759"
PHASE1_FIXTURES_SHA256 = "334630280a0338d3d580c518edd704aa56d2517a539d4114950d26a657f62d67"
KERNEL_SHA256 = "782c3525a828760b8dcf5c8404b0a12ba95d83c7f875a4e2755eac01278c2b6f"
REFERENCE_SHA256 = "24f5b2db2ecf09034bbbb9a64850d752e893244111d12928901bbf2a3027ad37"
S105_SHA256 = "ba31ac473b072280c198b326690fb242591aed25681a673f676dad77a13368c0"
MODEL_SHA256 = "d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43"
WRAPPER_SHA256 = "95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7"
MODEL_PATH = ROOT / "k4kit/data/quad_log10.f32"
T0 = (3.5, 10.0, 30.0, 100.0)
PER_START = 25000
PER_CASE = 100000
TYPE_COUNTS = [20000, 2500, 1250, 1250]
RUNTIME = {"python_version": "3.12.16", "numpy_version": "2.3.5",
           "system": "Linux", "machine": "x86_64", "byteorder": "little"}
BUDGETS = {"joint": {"max_wall_seconds": 1800, "max_cpu_seconds": 1800,
                     "max_ram_mb": 2048, "max_candidates": 2500000, "max_retries": 0},
           "baseline": {"max_wall_seconds": 180, "max_cpu_seconds": 180,
                        "max_ram_mb": 2048, "max_retries": 0},
           "evaluation": {"max_wall_seconds": 300, "max_cpu_seconds": 300,
                          "max_ram_mb": 2048, "max_retries": 0}}
QA_NAMES = {"joint": "QA_MANIFEST.json", "baseline": "BASELINE_QA.json",
            "evaluation": "EVALUATION_QA.json"}
OUTPUT_NAMES = {"joint": "joint_v1", "baseline": "baselines_v1", "evaluation": "evaluation_v1"}
RESOURCE_NAMES = {k: k + "_resources.json" for k in BUDGETS}
SOURCE_FILES = {"r106/phase2/" + n for n in (
    "protocol2.py", "build2.py", "search2.py", "controls2.py", "jobs2.py",
    "evaluate2.py", "freeze2.py", "test_engineering2.py", "README.md", "ENVIRONMENT.json",
    "QA_MANIFEST.json", "BASELINE_QA.json", "EVALUATION_QA.json", "ENGINEERING_QA.json", "PREPARATION_QA.json")}
SOURCE_FILES |= {"r106/kernel106.py", "r106/reference106.py", "r105/solve105.py", "audit/run_bounded_agg.py"}
INPUT_FILES = {"r106/phase2/inputs/challenges.json", "k4kit/data/quad_log10.f32"}
TRUTH_FILES = {"r106/phase2/public_truth/TRUTH.json"}
BUILD_FILES = {"r106/phase2/PREREGISTRATION.md", "r106/phase2/PUBLIC_TEXTS.md", "r106/public_fixtures.json"}


class GateFailure(RuntimeError):
    pass


def need(value, message):
    if not value:
        raise GateFailure(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(path):
    return sha(Path(path).read_bytes())


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def atomic_json(path, value):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("wb") as f:
        f.write(json_bytes(value))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def write_once(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())


def append_json(f, value):
    f.write(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")


def sync(f):
    f.flush()
    os.fsync(f.fileno())


class CounterStream:
    def __init__(self, domain):
        self.domain = domain
        self.domain_bytes = domain.encode("ascii")
        self.counter = self.position = self.words_consumed = 0
        self.words = ()

    def word(self):
        if self.position == len(self.words):
            raw = hashlib.sha256(PREFIX + b"\0" + self.domain_bytes + b"\0" +
                                 self.counter.to_bytes(8, "big")).digest()
            self.words = tuple(int.from_bytes(raw[i:i + 4], "big") for i in range(0, 32, 4))
            self.counter += 1
            self.position = 0
        word = self.words[self.position]
        self.position += 1
        self.words_consumed += 1
        return word

    def randbelow(self, modulus):
        if type(modulus) is not int or not 1 <= modulus <= 2 ** 32:
            raise ValueError("invalid rejection-sampler modulus")
        bound = 2 ** 32 - (2 ** 32 % modulus)
        while True:
            word = self.word()
            if word < bound:
                return word % modulus

    def shuffle(self, values):
        for i in range(len(values) - 1, 0, -1):
            j = self.randbelow(i + 1)
            values[i], values[j] = values[j], values[i]
        return values

    def alphabet(self):
        return "".join(self.shuffle(list(AZ)))

    def record(self):
        return {"domain": self.domain, "words_consumed": self.words_consumed,
                "blocks_generated": self.counter, "buffer_position": self.position}


def domains(case_id, start):
    return {"initial": f"solve/{case_id}/start/{start}",
            "proposal": f"solve/{case_id}/proposals/{start}",
            "acceptance": f"solve/{case_id}/accept/{start}"}


def temperature(start, proposal):
    if type(start) is not int or not 0 <= start < 4 or type(proposal) is not int or not 0 <= proposal < PER_START:
        raise ValueError("temperature coordinate outside registered schedule")
    return 0.05 + (T0[start] - 0.05) * (1 - proposal / 24999)


def accepted(old, new, word, temp):
    if type(word) is not int or not 0 <= word < 2 ** 32 or not math.isfinite(temp) or temp <= 0:
        raise ValueError("invalid acceptance input")
    return new >= old or math.log((word + 0.5) / 2 ** 32) < (new - old) / (10000 * temp)


def proposal_args(t, L, rng):
    slot = t % 20
    kind = 0 if slot < 16 else 1 if slot < 18 else 2 if slot == 18 else 3
    if kind < 2:
        u, w = rng.randbelow(26), rng.randbelow(25)
        v = w if w < u else w + 1
    elif kind == 2:
        u, v = 0, 1 + rng.randbelow(25)
    else:
        u, v = rng.randbelow(L), 1 + rng.randbelow(25)
    return kind, u, v


def parse_manifest(raw, allowed):
    result = {}
    for line in raw.decode("ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})[ \t]+([^ \t]+)", line)
        need(match is not None, "malformed manifest line")
        value, path = match.groups()
        need(path in allowed and path not in result, "unexpected or duplicate manifest path")
        result[path] = value
    need(set(result) == set(allowed), "manifest path set differs")
    return result


def manifest_bytes(paths):
    return "".join(f"{digest(ROOT / p)}  {p}\n" for p in sorted(paths)).encode("ascii")


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], stderr=subprocess.PIPE)


def commit(value):
    need(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value), "full Git commit required")
    git("cat-file", "-e", value + "^{commit}")
    return value


def ancestor(before, after):
    git("merge-base", "--is-ancestor", commit(before), commit(after))


def frozen_blob(revision, path, expected=None):
    raw = git("show", f"{commit(revision)}:{path}")
    if expected is not None:
        need(sha(raw) == expected, f"frozen digest mismatch: {path}")
    return raw


def check_dependency_bytes():
    for path, expected in ((PHASE1 / "kernel106.py", KERNEL_SHA256),
                           (PHASE1 / "reference106.py", REFERENCE_SHA256),
                           (ROOT / "r105/solve105.py", S105_SHA256),
                           (ROOT / "audit/run_bounded_agg.py", WRAPPER_SHA256)):
        need(digest(path) == expected, f"frozen dependency changed: {path.name}")


def check_runtime():
    for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        need(os.environ.get(name) == "1", f"{name} must explicitly equal 1")
    import numpy as np
    observed = {"python_version": platform.python_version(), "numpy_version": np.__version__,
                "system": platform.system(), "machine": platform.machine(), "byteorder": sys.byteorder}
    need(observed == RUNTIME, "runtime differs from registered source environment")
    return observed


def wrapper_parent(mode):
    parent = [x.decode() for x in Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0") if x]
    need(any(Path(x).resolve() == (ROOT / "audit/run_bounded_agg.py").resolve() for x in parent),
         "aggregate wrapper must be direct parent")
    for option, path in (("--manifest", HERE / QA_NAMES[mode]), ("--log", HERE / RESOURCE_NAMES[mode])):
        need(option in parent and parent.count(option) == 1, "missing/duplicate wrapper option")
        need(Path(parent[parent.index(option) + 1]).resolve() == path.resolve(), "wrong wrapper path")
    need(os.getpgrp() == os.getpid(), "controller must lead wrapper-accounted process group")
    return parent


def check_readiness(path, readiness_commit, mode):
    need(Path(path).resolve() == (HERE / "RUN_READINESS.json").resolve(), "fixed readiness path required")
    raw = Path(path).read_bytes()
    ready = json.loads(raw)
    need(ready.get("schema") == "r106-phase2-readiness-v1" and
         ready.get("status") == "APPROVED_FOR_ONE_PHASE2_SEQUENCE", "reviewed readiness absent")
    need(ready.get("registration_commit") == REGISTRATION_COMMIT, "registration commit changed")
    need(digest(HERE / "PREREGISTRATION.md") == REGISTRATION_SHA256, "registration bytes changed")
    source_commit = commit(ready.get("source_commit"))
    readiness_commit = commit(readiness_commit)
    ancestor(REGISTRATION_COMMIT, source_commit)
    need(source_commit != REGISTRATION_COMMIT, "source must follow registration")
    ancestor(source_commit, readiness_commit)
    ancestor(readiness_commit, git("rev-parse", "HEAD").decode().strip())
    need(frozen_blob(readiness_commit, "r106/phase2/RUN_READINESS.json") == raw, "readiness is not frozen")
    frozen_blob(REGISTRATION_COMMIT, "r106/phase2/PREREGISTRATION.md", REGISTRATION_SHA256)
    ancestor(PHASE1_COMMIT, source_commit)
    frozen_blob(PHASE1_COMMIT, "r106/kernel106.py", KERNEL_SHA256)
    frozen_blob(PHASE1_COMMIT, "r106/reference106.py", REFERENCE_SHA256)
    for name, allowed in (("SOURCE.sha256", SOURCE_FILES), ("INPUTS.sha256", INPUT_FILES)):
        local = (HERE / name).read_bytes()
        need(ready.get(name) == sha(local), "readiness manifest digest mismatch")
        need(frozen_blob(source_commit, "r106/phase2/" + name) == local, "manifest absent at source freeze")
        for p, h in parse_manifest(local, allowed).items():
            need(digest(ROOT / p) == h, "local frozen bytes changed: " + p)
            frozen_blob(source_commit, p, h)
    # Only metadata is read here: search does not open builder prose or truth.
    for name in ("TRUTH.sha256", "BUILD_INPUTS.sha256"):
        frozen = frozen_blob(source_commit, "r106/phase2/" + name)
        need(ready.get(name) == sha(frozen), "build/truth manifest not pinned")
        pins = parse_manifest(frozen, TRUTH_FILES if name == "TRUTH.sha256" else BUILD_FILES)
        if name == "BUILD_INPUTS.sha256":
            need(pins == {"r106/phase2/PREREGISTRATION.md": REGISTRATION_SHA256,
                          "r106/phase2/PUBLIC_TEXTS.md": TEXTS_SHA256,
                          "r106/public_fixtures.json": PHASE1_FIXTURES_SHA256}, "build-input pins changed")
    review = ready.get("review", {})
    need(review.get("decision") == "APPROVE_PHASE2_SOURCE_AND_SEQUENCE" and
         review.get("source_commit") == source_commit, "source-specific review absent")
    need(review.get("independence") in ("SAME_MODEL_CODE_REVIEW", "DIFFERENT_MODEL_OR_PERSON"),
         "review independence label absent")
    need(review.get("reviewer") and review.get("reviewer_model_or_person"), "named reviewer required")
    need(re.fullmatch(r"[0-9a-f]{64}", review.get("sha256", "")), "review file digest required")
    need(review.get("independent_reference_path") == "r106/reference106.py" and
         review.get("independent_reference_sha256") == REFERENCE_SHA256 and
         review.get("independent_reference_status") == "REVIEWED_SEPARATE_CODE_PATH", "reference review absent")
    rp = review.get("path", "")
    need(rp.startswith(("audit/reviews/", "r106/reviews/", "r106/phase2/reviews/")) and
         ".." not in Path(rp).parts, "unsafe review path")
    rc = commit(review.get("commit"))
    ancestor(source_commit, rc)
    ancestor(rc, readiness_commit)
    frozen_blob(rc, rp, review.get("sha256"))
    prerequisite = ready.get("phase1_recount", {})
    need(prerequisite.get("status") == "PASS" and
         prerequisite.get("report_commit") == "2bfbd28830c2c79464e39681556f47e712fce1fa",
         "phase-1 passing recount prerequisite missing")
    report_path = prerequisite.get("report_path", "")
    need(report_path == "r106/recount/RECOUNT_REPORT.json", "phase-1 recount path differs")
    need(prerequisite.get("report_sha256") == "71ee27f4e540ba3dda5a585e9fef0a1df8380343b63cf0524bc7cfad8d6b8dca",
         "fixed phase-1 recount report digest differs")
    report = json.loads(frozen_blob(prerequisite["report_commit"], report_path, prerequisite["report_sha256"]))
    need(report.get("status") == "PASS" and report.get("engineering_verdict") == "FEASIBLE_FOR_DEVELOPMENT",
         "fixed phase-1 recount did not pass")
    qa = json.loads((HERE / QA_NAMES[mode]).read_bytes())
    need(qa.get("resource_budget") == BUDGETS[mode], "QA allocation changed")
    need(qa.get("preregistration_commit") == REGISTRATION_COMMIT and
         qa.get("preregistration_sha256") == REGISTRATION_SHA256, "QA registration differs")
    check_dependency_bytes()
    runtime = check_runtime()
    parent = wrapper_parent(mode)
    return {"readiness_commit": readiness_commit, "readiness_sha256": sha(raw),
            "source_commit": source_commit, "registration_commit": REGISTRATION_COMMIT,
            "manifests": {n: ready[n] for n in ("SOURCE.sha256", "INPUTS.sha256", "TRUTH.sha256", "BUILD_INPUTS.sha256")},
            "review": review, "runtime": runtime, "wrapper_command": parent,
            "scope": "EXPOSED_SYNTHETIC_DEVELOPMENT_ONLY", "model_provenance": "Full training provenance unresolved"}


def validate_challenges(bundle):
    need(set(bundle) == {"schema", "cases"} and bundle["schema"] == "r106-phase2-challenges-v1", "challenge schema")
    need(type(bundle["cases"]) is list and len(bundle["cases"]) == 25, "exactly 25 cases required")
    for j, row in enumerate(bundle["cases"]):
        need(set(row) == {"id", "ciphertext", "L", "s1", "s2", "streams"}, "unexpected challenge field")
        need(row["id"] == f"D{j:03d}", "opaque input order differs")
        need(type(row["L"]) is int and 1 <= row["L"] <= 5, "challenge lag")
        need(type(row["s1"]) is int and type(row["s2"]) is int and
             row["s1"] in (-1, 1) and row["s2"] in (-1, 1), "challenge signs")
        need(type(row["ciphertext"]) is str and len(row["ciphertext"]) == 97 and
             set(row["ciphertext"]) <= set(AZ), "challenge ciphertext shape")
        need(row["streams"] == [domains(row["id"], s) for s in range(4)], "challenge streams changed")
    return bundle["cases"]


def load_challenges():
    paths = parse_manifest((HERE / "INPUTS.sha256").read_bytes(), INPUT_FILES)
    path = "r106/phase2/inputs/challenges.json"
    raw = (ROOT / path).read_bytes()
    need(sha(raw) == paths[path], "challenge bytes changed")
    return validate_challenges(json.loads(raw))
