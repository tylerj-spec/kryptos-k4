#!/usr/bin/env python3
"""R106 phase1 preparation or the single registered, readiness-locked job.

--prepare generates public fixture bytes only. --run requires frozen manifests,
Git chronology, a source-specific review and the aggregate wrapper. Same-model
engineering review is labeled honestly; this phase does not promote a claim.
Never invoke --run for a quick test or use this as a general ciphertext solver.
"""
import time
PROGRAM_START = time.perf_counter()

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import fixturegen106 as gen
import reference106 as ref

REGISTRATION_COMMIT = "20cd1d7e71b59b0e6953f9a919da7531a9cb46ab"
REGISTRATION_SHA256 = "510ec9d5d900da7d53b1cf0a494a8517c71b682d51176b6d3b61bfc3040505df"
SOURCE_PATHS = {
    "r106/reference106.py", "r106/fixturegen106.py", "r106/kernel106.py",
    "r106/phase1.py", "r106/test_engineering106.py", "r106/QA_MANIFEST.json",
    "r106/ENVIRONMENT.json", "audit/run_bounded_agg.py",
}
INPUT_PATHS = {"r106/PREREGISTRATION.md", "r106/public_fixtures.json",
               "k4kit/data/quad_log10.f32"}
STATE_FIELDS = ("A", "B", "b", "c", "starts", "primer", "ranks", "plaintext",
                "integer_score", "L", "s1", "s2")


class GateFailure(RuntimeError):
    pass


def need(condition, message):
    if not condition:
        raise GateFailure(message)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic_json(path, value):
    started = time.perf_counter()
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w") as out:
        json.dump(value, out, sort_keys=True, indent=2)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    os.replace(tmp, path)
    return time.perf_counter() - started


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], stderr=subprocess.PIPE)


def checked_manifest(name, expected):
    paths = {}
    for line in (HERE / name).read_text().splitlines():
        sha, path = line.split(maxsplit=1)
        path = path.strip()
        need(path in expected and path not in paths, f"unexpected/duplicate {name} path")
        need(len(sha) == 64 and digest(ROOT / path) == sha, f"{name} mismatch: {path}")
        paths[path] = sha
    need(set(paths) == expected, f"incomplete {name}")
    return paths


def check_readiness(readiness_path):
    need(Path(readiness_path).is_file(), "reviewed readiness record is absent")
    ready = json.loads(Path(readiness_path).read_text())
    need(ready.get("schema") == "r106-phase1-readiness-v1", "wrong readiness schema")
    need(ready.get("status") == "APPROVED_FOR_ONE_PHASE1_JOB", "readiness is not approved")
    need(ready.get("registration_commit") == REGISTRATION_COMMIT, "registration commit mismatch")
    need(digest(HERE / "PREREGISTRATION.md") == REGISTRATION_SHA256, "registration bytes changed")
    source = checked_manifest("SOURCE.sha256", SOURCE_PATHS)
    inputs = checked_manifest("INPUTS.sha256", INPUT_PATHS)
    for name in ("SOURCE.sha256", "INPUTS.sha256"):
        need(ready.get(name) == digest(HERE / name), f"readiness does not pin {name}")
    source_commit = ready.get("source_commit", "")
    need(len(source_commit) == 40 and all(ch in "0123456789abcdef" for ch in source_commit),
         "source commit is not a full SHA")
    git("merge-base", "--is-ancestor", REGISTRATION_COMMIT, source_commit)
    git("merge-base", "--is-ancestor", source_commit, "HEAD")
    need(source_commit != REGISTRATION_COMMIT, "source must follow registration")
    need(hashlib.sha256(git("show", f"{REGISTRATION_COMMIT}:r106/PREREGISTRATION.md")).hexdigest()
         == REGISTRATION_SHA256, "Git registration bytes mismatch")
    for path, sha in {**source, **inputs}.items():
        need(hashlib.sha256(git("show", f"{source_commit}:{path}")).hexdigest() == sha,
             f"source commit does not pin {path}")
    review = ready.get("review", {})
    need(review.get("independence") in ("SAME_MODEL_CODE_REVIEW", "DIFFERENT_MODEL_OR_PERSON"),
         "review independence must be stated explicitly")
    need(review.get("decision") == "APPROVE_PHASE1_SOURCE_AND_RUN", "source review is not approval")
    need(review.get("source_commit") == source_commit, "review is not for this source commit")
    need(bool(review.get("reviewer")) and bool(review.get("reviewer_model_or_person")),
         "named reviewer required")
    need(review.get("independent_reference_path") == "r106/reference106.py"
         and review.get("independent_reference_sha256") == source["r106/reference106.py"]
         and review.get("independent_reference_status") == "REVIEWED_SEPARATE_CODE_PATH",
         "review must identify the separately written reference and its reviewed bytes")
    review_path = review.get("path", "")
    need(review_path.startswith(("audit/reviews/", "r106/reviews/"))
         and ".." not in Path(review_path).parts, "unsafe review path")
    need(digest(ROOT / review_path) == review.get("sha256"), "review file digest mismatch")
    review_commit = review.get("commit", "")
    need(len(review_commit) == 40, "review commit required")
    git("merge-base", "--is-ancestor", source_commit, review_commit)
    git("merge-base", "--is-ancestor", review_commit, "HEAD")
    need(hashlib.sha256(git("show", f"{review_commit}:{review_path}")).hexdigest()
         == review["sha256"], "review file not frozen at review commit")
    qa = json.loads((HERE / "QA_MANIFEST.json").read_text())
    need(qa["preregistration_commit"] == REGISTRATION_COMMIT
         and qa["preregistration_sha256"] == REGISTRATION_SHA256, "QA registration mismatch")
    need(qa["resource_budget"] == {"max_wall_seconds": 600, "max_cpu_seconds": 600,
                                  "max_ram_mb": 2048, "max_candidates": 10000, "max_retries": 0},
         "QA budget differs from registration")
    for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        need(os.environ.get(name) == "1", f"{name} must explicitly equal one")
    parent = Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0")
    parent_args = [p.decode(errors="replace") for p in parent if p]
    need(any(p.endswith("audit/run_bounded_agg.py") for p in parent_args),
         "the aggregate resource wrapper must be the direct parent")
    need("--manifest" in parent_args, "wrapper manifest is missing")
    manifest_argument = parent_args[parent_args.index("--manifest") + 1]
    need(Path(manifest_argument).resolve() == (HERE / "QA_MANIFEST.json").resolve(),
         "wrapper uses another QA manifest")
    return {"ready": ready, "source": source, "inputs": inputs,
            "readiness_sha256": digest(readiness_path), "parent_command": parent_args}


def reference_record(ct, A, b, c, starts, L, s1, s2, scores):
    value = ref.from_starts(ct, A, b, L, s1, s2, c, starts)
    return {"A": A, "B": value["B"], "b": list(b), "c": c, "starts": list(starts),
            "primer": value["primer"], "ranks": value["ranks"], "plaintext": value["plaintext"],
            "integer_score": ref.score(value["plaintext"], scores), "L": L, "s1": s1, "s2": s2}


def reference_proposal(ct, previous, kind, u, v, scores):
    A, b, starts = list(previous["A"]), list(previous["b"]), list(previous["starts"])
    c = previous["c"]
    if kind == 0:
        A[u], A[v] = A[v], A[u]
    elif kind == 1:
        b[u], b[v] = b[v], b[u]
    elif kind == 2:
        c = (c + v) % 26
    elif kind == 3:
        starts[u] = (starts[u] + v) % 26
    else:
        raise ValueError("invalid reference proposal")
    return reference_record(ct, "".join(A), b, c, starts, previous["L"], previous["s1"],
                            previous["s2"], scores)


def same_state(state, expected, context, label):
    actual = state.record(context)
    for field in STATE_FIELDS:
        need(actual[field] == expected[field], f"{label}: {field} disagreement")
    return actual


def rejection(function, label):
    try:
        function()
    except ValueError:
        return
    raise GateFailure(f"malformed input was accepted: {label}")


def correctness(fixtures, kernel, model, scalar):
    need(model.tolist() == scalar, "integer conversion differs between primary and scalar readers")
    counts = {"fixtures": 0, "changed_states": 0, "plaintext_corruptions": 0,
              "ciphertext_corruptions": 0, "lost_updates": 0, "malformed_rejections": 0,
              "roundtrips": 0, "acceptance_cases": 0, "retention_cases": 0}
    per_fixture = []
    for f in fixtures:
        ct, pt, A, B = (f[k] for k in ("ciphertext", "plaintext", "A", "B"))
        L, s1, s2, c = (f[k] for k in ("L", "s1", "s2", "c"))
        k, starts = f["primer"], f["starts"]
        sigma = -s1 * s2
        b = [B.index(ch) for ch in ref.AZ]
        context = kernel.Context.create(ct, L, s1, s2)
        base = kernel.make_state(context, A, b, c, starts, model)
        expected = reference_record(ct, A, b, c, starts, L, s1, s2, scalar)
        same_state(base, expected, context, f["id"])
        need(expected["plaintext"] == pt and expected["primer"] == k, "original state mismatch")
        ref.witness(ct, expected, scalar)
        counts["roundtrips"] += 1
        changes = [(kind, u, v) for kind in (0, 1) for u, v in ((0, 25), (12, 13))]
        changes += [(2, 0, d) for d in (1, 13, 25)]
        changes += [(3, r, d) for r in range(L) for d in (1, 13, 25)]
        for kind, u, v in changes:
            proposal = kernel.propose(context, base, kind, u, v, model)
            truth = reference_proposal(ct, expected, kind, u, v, scalar)
            same_state(proposal, truth, context, f"{f['id']} changed state")
            ref.witness(ct, truth, scalar)
            counts["changed_states"] += 1
        positions = sorted({0, L - 1, L, 96})
        original_ranks = [A.index(ch) for ch in pt]
        for pos in positions:
            altered = list(pt)
            altered[pos] = ref.AZ[(ref.AZ.index(altered[pos]) + 1) % 26]
            changed = ref.encrypt("".join(altered), A, B, L, s1, s2, c, k)
            delta = A.index(altered[pos]) - original_ranks[pos]
            for i in range(97):
                predicted = (s1 * delta if i == pos else 0) + (s2 * delta if i == pos + L else 0)
                need((B.index(changed[i]) - B.index(ct[i]) - predicted) % 26 == 0,
                     "plaintext mutation propagation mismatch")
            counts["plaintext_corruptions"] += 1
            changed_ct = list(ct)
            changed_ct[pos] = B[(B.index(ct[pos]) + 1) % 26]
            _, actual_ranks = ref.decrypt("".join(changed_ct), A, B, L, s1, s2, c, k)
            for i in range(97):
                predicted = s1 * sigma ** ((i - pos) // L) if i >= pos and (i - pos) % L == 0 else 0
                need((actual_ranks[i] - original_ranks[i] - predicted) % 26 == 0,
                     "ciphertext mutation propagation mismatch")
            counts["ciphertext_corruptions"] += 1
        # Literal decoder with a deliberately omitted state update at j=L.
        stored, altered_ranks = [None] * L, []
        for i, ch in enumerate(ct):
            r = i % L
            x = (s1 * (B.index(ch) - k[i])) % 26 if i < L else (s1 * (B.index(ch) - c) + sigma * stored[r]) % 26
            altered_ranks.append(x)
            if i != L:
                stored[r] = x
        delta = original_ranks[0] - original_ranks[L]
        for i in range(97):
            predicted = sigma ** ((i - L) // L) * delta if i > L and (i - L) % L == 0 else 0
            need((altered_ranks[i] - original_ranks[i] - predicted) % 26 == 0,
                 "lost-state-update propagation mismatch")
        counts["lost_updates"] += 1
        bad = [
            (lambda: kernel.Context.create(ct[:-1], L, s1, s2), "length"),
            (lambda: kernel.Context.create(ct, 0, s1, s2), "zero lag"),
            (lambda: kernel.Context.create(ct, 6, s1, s2), "large lag"),
            (lambda: kernel.Context.create(ct, L, 0, s2), "sign"),
            (lambda: kernel.make_state(context, "", b, c, starts, model), "empty alphabet"),
            (lambda: kernel.make_state(context, A, b[:-1], c, starts, model), "inverse alphabet"),
            (lambda: kernel.make_state(context, A, b, c, starts[:-1], model), "short starts"),
            (lambda: ref.decrypt(ct, A, B, L, s1, s2, c, k[:-1]), "short primer"),
            (lambda: ref.encrypt(pt, A[:-1], B, L, s1, s2, c, k), "reference alphabet"),
        ]
        for function, label in bad:
            rejection(function, label)
            counts["malformed_rejections"] += 1
        # Check each chain's initial and final rank explicitly, including short chains.
        for r in range(L):
            last = r + ((96 - r) // L) * L
            need(int(base.ranks[r]) == starts[r] and int(base.ranks[last]) == expected["ranks"][last],
                 "chain boundary mismatch")
        for old, new, word, answer in ((0, 0, 2 ** 32 - 1, True), (0, 1, 2 ** 32 - 1, True),
                                       (0, -10000, 0, True), (0, -1000000, 2 ** 32 - 1, False)):
            need(kernel.accepted(old, new, word) == ref.accept(old, new, word) == answer,
                 "acceptance or equality rule mismatch")
            counts["acceptance_cases"] += 1
        # First-on-tie is the registered strict greater-than selection rule.
        synthetic_scores = [10, 10, 9, 11, 11]
        best_index = 0
        for index in range(1, len(synthetic_scores)):
            if synthetic_scores[index] > synthetic_scores[best_index]:
                best_index = index
        need(best_index == 3, "strict retention rule mismatch")
        counts["retention_cases"] += 1
        counts["fixtures"] += 1
        per_fixture.append({"id": f["id"], "L": L, "s1": s1, "s2": s2,
                            "changed_states": len(changes), "boundary_positions": positions,
                            "status": "PASS"})
    need(counts["fixtures"] == 20, "incomplete lag/sign coverage")
    return {"status": "PASS", "counts": counts, "fixtures": per_fixture}


def append_line(handle, value):
    started = time.perf_counter()
    handle.write(json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n")
    return time.perf_counter() - started


def sync(handle):
    started = time.perf_counter()
    handle.flush()
    os.fsync(handle.fileno())
    return time.perf_counter() - started


def retained_record(ct, state, context, scalar, fixture_id, start, proposal, role):
    record = state.record(context)
    record.update({"fixture_id": fixture_id, "start": start, "proposal": proposal, "role": role})
    record["witness"] = ref.witness(ct, record, scalar)
    return record


def runtime_details():
    details = {"platform": platform.platform(), "python_compiler": platform.python_compiler(),
               "python_executable": sys.executable, "logical_cpu_count": os.cpu_count(),
               "affinity_cpu_count": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
               "numerical_threads_requested": {name: os.environ.get(name) for name in
                   ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")}}
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                details["cpu_model"] = line.split(":", 1)[1].strip()
                break
    except OSError:
        details["cpu_model"] = None
    try:
        details["cgroup_cpu_max"] = Path("/sys/fs/cgroup/cpu.max").read_text().strip()
    except OSError:
        details["cgroup_cpu_max"] = None
    return details


def oracle_diagnostics(f, context, kernel, model, scalar):
    b = [f["B"].index(ch) for ch in ref.AZ]
    truth = kernel.make_state(context, f["A"], b, f["c"], f["starts"], model)
    original = truth.record(context)
    ref.witness(f["ciphertext"], original, scalar)
    states = [truth]
    states.append(kernel.propose(context, states[-1], 1, 0, 25, model))
    states.append(kernel.propose(context, states[-1], 1, 12, 13, model))
    result = []
    previous = original
    for n, state in enumerate(states):
        if n:
            pair = (0, 25) if n == 1 else (12, 13)
            previous = reference_proposal(f["ciphertext"], previous, 1, *pair, scalar)
        record = same_state(state, previous, context, "oracle diagnostic")
        record["witness"] = ref.witness(f["ciphertext"], record, scalar)
        changed_positions = [i for i, (a, bch) in enumerate(zip(record["plaintext"], f["plaintext"])) if a != bch]
        record.update({"B_swaps": n, "positional_agreement": 97 - len(changed_positions),
                       "affected_chain_count": len({i % f["L"] for i in changed_positions}),
                       "interpretation": "ORACLE_INITIALIZED_DEVELOPMENT_DIAGNOSTIC_ONLY"})
        result.append(record)
    return result


def run(readiness_path, out_path):
    # Readiness checks happen before the exclusive start receipt or any profiling.
    provenance = check_readiness(readiness_path)
    import kernel106 as kernel
    import numpy as np
    environment = json.loads((HERE / "ENVIRONMENT.json").read_text())
    actual_env = {"python_version": platform.python_version(), "numpy_version": np.__version__,
                  "machine": platform.machine(), "system": platform.system(),
                  "byteorder": sys.byteorder}
    need(actual_env == environment["required_runtime"], "runtime differs from frozen environment")
    machine_details = runtime_details()
    fixture_path = HERE / "public_fixtures.json"
    bundle = json.loads(fixture_path.read_text())
    need(bundle == gen.fixtures(HERE / "PREREGISTRATION.md"), "public fixture recipe mismatch")
    model_path = ROOT / "k4kit/data/quad_log10.f32"
    model, scalar = kernel.load_model(model_path), ref.load_scores(model_path)
    startup = time.perf_counter() - PROGRAM_START
    need(math.isfinite(startup) and startup > 0, "startup timing unresolved")
    out = Path(out_path)
    need(out.resolve() == (HERE / "run_phase1_v1").resolve(), "registered output directory is fixed")
    out.mkdir(parents=True, exist_ok=False)
    begun = time.perf_counter()
    writing_seconds = atomic_json(out / "STARTED.json", {"schema": "r106-phase1-start-v1", "status": "STARTED",
                "attempt": 1, "retries_allowed": 0, "provenance": provenance,
                "environment": actual_env, "machine_details": machine_details, "startup_seconds": startup,
                "timer": vars(time.get_clock_info("perf_counter")),
                "proposal_budget": 10000, "command": sys.argv})
    progress = {"status": "RUNNING", "completed_proposals": 0, "completed_fixtures": 0,
                "proposal_types": [0, 0, 0, 0], "reference_comparisons": 0,
                "retained_witnesses": 0, "final_start_witnesses": 0,
                "completed_starts": 0, "global_best_witnesses": 0,
                "nomination": "DEVELOPMENT_ONLY_NOT_NOMINATED"}
    writing_seconds += atomic_json(out / "PROGRESS.json", progress)
    results, final_states, diagnostics = [], [], []
    last_attempt = None
    try:
        reference_begin = time.perf_counter()
        controls = correctness(bundle["control"], kernel, model, scalar)
        control_seconds = time.perf_counter() - reference_begin
        writing_seconds += atomic_json(out / "CONTROLS.json", controls)
        with (out / "PROPOSALS.jsonl").open("x") as rows, (out / "RETAINED.jsonl").open("x") as retained:
            for f in bundle["profile"]:
                fixture_begin = time.perf_counter()
                setup_begin = time.perf_counter()
                context = kernel.Context.create(f["ciphertext"], f["L"], f["s1"], f["s2"])
                proposal_rng = gen.CounterStream(f"profile/{f['index']:02d}/proposals")
                accept_rng = gen.CounterStream(f"profile/{f['index']:02d}/accept")
                matrix_seconds = time.perf_counter() - setup_begin
                setup_seconds, proposal_seconds, reference_seconds = 0.0, 0.0, 0.0
                type_times, type_counts, start_rows, initials = [0.0] * 4, [0] * 4, [], []
                overall_best, overall_best_start, overall_best_proposal = None, None, None
                ref_overall, ref_overall_start = None, None
                for start in range(4):
                    setup_begin = time.perf_counter()
                    A, b, c, starts = gen.initial_state(f["index"], start, f["L"])
                    current = kernel.make_state(context, A, b, c, starts, model)
                    best = current.clone()
                    best_proposal = -1
                    if overall_best is None or current.integer_score > overall_best.integer_score:
                        overall_best = current.clone()
                        overall_best_start, overall_best_proposal = start, -1
                    start_setup = time.perf_counter() - setup_begin
                    setup_seconds += start_setup
                    ref_begin = time.perf_counter()
                    ref_current = reference_record(f["ciphertext"], A, b, c, starts, f["L"],
                                                   f["s1"], f["s2"], scalar)
                    same_state(current, ref_current, context, "initial state")
                    ref_best = dict(ref_current)
                    if ref_overall is None or ref_current["integer_score"] > ref_overall["integer_score"]:
                        ref_overall, ref_overall_start = ref_current, start
                    same_state(overall_best, ref_overall, context, "initial overall best")
                    need(overall_best_start == ref_overall_start, "initial overall tie-breaking mismatch")
                    first_record = retained_record(f["ciphertext"], best, context, scalar, f["id"],
                                                   start, -1, "initial_best")
                    writing_seconds += append_line(retained, first_record)
                    progress["retained_witnesses"] += 1
                    initials.append({"start": start, "integer_score": current.integer_score,
                                     "interpretation": "RANDOM_INITIAL_STATE_ONLY"})
                    reference_seconds += time.perf_counter() - ref_begin
                    start_cost = 0.0
                    accepted_count, retained_count = 0, 0
                    for p in range(start * 250, (start + 1) * 250):
                        timed = time.perf_counter()
                        kind, j = p % 4, p // 4
                        if kind < 2:
                            u = j % 26
                            v = (u + 1 + proposal_rng.randbelow(25)) % 26
                        elif kind == 2:
                            u, v = 0, 1 + proposal_rng.randbelow(25)
                        else:
                            u, v = j % f["L"], 1 + proposal_rng.randbelow(25)
                        old_score = current.integer_score
                        proposed = kernel.propose(context, current, kind, u, v, model)
                        word = accept_rng.word()
                        accepted = kernel.accepted(old_score, proposed.integer_score, word)
                        row = {"fixture": f["id"], "start": start, "proposal": p,
                               "type": kind, "u": u, "v": v, "old_integer_score": old_score,
                               "proposed_integer_score": proposed.integer_score,
                               "acceptance_word": word, "accepted": accepted,
                               "retained": None, "overall_retained": None, "acceptance_applied": False}
                        construction_seconds = time.perf_counter() - timed
                        need(math.isfinite(construction_seconds) and construction_seconds > 0,
                             "proposal construction timer unresolved")
                        # The literal proposed-state check precedes any state or counter mutation.
                        # Its duration is excluded from the production-cost projection.
                        ref_begin = time.perf_counter()
                        last_attempt = {"audit_row": row, "proposed_state": proposed.record(context),
                                        "pre_application_current_state": current.record(context),
                                        "pre_application_best_state": best.record(context)}
                        ref_proposed = reference_proposal(f["ciphertext"], ref_current, kind, u, v, scalar)
                        same_state(proposed, ref_proposed, context, "proposed state")
                        expected_accept = ref.accept(ref_current["integer_score"], ref_proposed["integer_score"], word)
                        need(accepted == expected_accept, "acceptance disagreement")
                        reference_seconds += time.perf_counter() - ref_begin
                        # Resume production timing for application, retention, copies and bookkeeping.
                        application_begin = time.perf_counter()
                        if accepted:
                            current = proposed
                            accepted_count += 1
                        is_retained = current.integer_score > best.integer_score
                        overall_retained = False
                        if is_retained:
                            best = current.clone()
                            best_proposal = p
                            retained_count += 1
                            if best.integer_score > overall_best.integer_score:
                                overall_best = best.clone()
                                overall_best_start, overall_best_proposal = start, p
                                overall_retained = True
                        type_counts[kind] += 1
                        progress["completed_proposals"] += 1
                        progress["proposal_types"][kind] += 1
                        row.update({"retained": is_retained, "overall_retained": overall_retained,
                                    "acceptance_applied": True})
                        application_seconds = time.perf_counter() - application_begin
                        need(math.isfinite(application_seconds) and application_seconds > 0,
                             "proposal application timer unresolved")
                        elapsed = construction_seconds + application_seconds
                        proposal_seconds += elapsed
                        start_cost += elapsed
                        type_times[kind] += elapsed
                        ref_begin = time.perf_counter()
                        last_attempt.update({"post_application_current_state": current.record(context),
                                             "post_application_best_state": best.record(context)})
                        if expected_accept:
                            ref_current = ref_proposed
                        expected_retain = ref_current["integer_score"] > ref_best["integer_score"]
                        need(is_retained == expected_retain, "retention disagreement")
                        if expected_retain:
                            ref_best = ref_current
                        expected_overall = ref_current["integer_score"] > ref_overall["integer_score"]
                        need(overall_retained == expected_overall, "overall retention disagreement")
                        if expected_overall:
                            ref_overall, ref_overall_start = ref_current, start
                        same_state(current, ref_current, context, "accepted/rejected current state")
                        same_state(best, ref_best, context, "retained best state")
                        same_state(overall_best, ref_overall, context, "overall best state")
                        need(overall_best_start == ref_overall_start, "overall tie-breaking disagreement")
                        progress["reference_comparisons"] += 1
                        row.update({"reference_agreement": True, "production_seconds": elapsed,
                                    "construction_and_decision_seconds": construction_seconds,
                                    "application_and_retention_seconds": application_seconds})
                        writing_seconds += append_line(rows, row)
                        if is_retained:
                            record = retained_record(f["ciphertext"], best, context, scalar, f["id"],
                                                     start, best_proposal, "strict_improvement_best")
                            writing_seconds += append_line(retained, record)
                            progress["retained_witnesses"] += 1
                        reference_seconds += time.perf_counter() - ref_begin
                        if progress["completed_proposals"] % 100 == 0:
                            writing_seconds += sync(rows)
                            writing_seconds += sync(retained)
                            writing_seconds += atomic_json(out / "PROGRESS.json", progress)
                        last_attempt = None
                    ref_begin = time.perf_counter()
                    best_record = retained_record(f["ciphertext"], best, context, scalar, f["id"],
                                                  start, best_proposal, "final_start_best")
                    final_record = retained_record(f["ciphertext"], current, context, scalar, f["id"],
                                                   start, (start + 1) * 250 - 1, "final_start_state")
                    final_states.extend([best_record, final_record])
                    progress["final_start_witnesses"] += 2
                    progress["completed_starts"] += 1
                    start_rows.append({"start": start, "setup_seconds": start_setup,
                                       "production_proposal_seconds": start_cost, "proposals": 250,
                                       "accepted": accepted_count, "strict_improvements": retained_count,
                                       "best_integer_score": best.integer_score,
                                       "final_integer_score": current.integer_score})
                    reference_seconds += time.perf_counter() - ref_begin
                need(type_counts == [250, 250, 250, 250], "fixture proposal counts differ")
                need(accept_rng.words_consumed == 1000, "acceptance stream count differs")
                diagnostic_begin = time.perf_counter()
                diag = oracle_diagnostics(f, context, kernel, model, scalar)
                diagnostic_seconds = time.perf_counter() - diagnostic_begin
                diagnostics.append({"fixture": f["id"], "oracle_states": diag, "random_initial_states": initials})
                overall = retained_record(f["ciphertext"], overall_best, context, scalar, f["id"],
                                          overall_best_start, overall_best_proposal, "best_across_four_starts")
                final_states.append(overall)
                progress["global_best_witnesses"] += 1
                projected = startup + matrix_seconds + setup_seconds + 100 * proposal_seconds
                need(all(math.isfinite(v) and v > 0 for v in (matrix_seconds, setup_seconds, proposal_seconds, projected)),
                     "fixture timer unresolved")
                results.append({"fixture": f["id"], "L": f["L"], "s1": f["s1"], "s2": f["s2"],
                                "matrix_setup_seconds": matrix_seconds,
                                "four_start_setup_seconds": setup_seconds,
                                "proposal_seconds": proposal_seconds, "proposal_type_seconds": type_times,
                                "proposal_type_counts": type_counts, "starts": start_rows,
                                "reference_and_audit_seconds": reference_seconds,
                                "diagnostic_seconds": diagnostic_seconds,
                                "fixture_elapsed_seconds": time.perf_counter() - fixture_begin,
                                "projected_seconds": projected, "cost_pass": projected <= 45.0,
                                "proposal_words_consumed": proposal_rng.words_consumed,
                                "acceptance_words_consumed": accept_rng.words_consumed})
                progress["completed_fixtures"] += 1
                writing_seconds += sync(rows)
                writing_seconds += sync(retained)
                writing_seconds += atomic_json(out / "PROGRESS.json", progress)
                writing_seconds += atomic_json(out / "FIXTURE_RESULTS.json", results)
                writing_seconds += atomic_json(out / "FINAL_STATES.json", final_states)
                writing_seconds += atomic_json(out / "ORACLE_DIAGNOSTICS.json", diagnostics)
                print(json.dumps({"fixture": f["id"], "completed_proposals": progress["completed_proposals"],
                                  "projected_seconds": projected, "cost_pass": projected <= 45.0}), flush=True)
        need(progress["completed_proposals"] == progress["reference_comparisons"] == 10000,
             "incomplete proposal/reference counts")
        need(progress["proposal_types"] == [2500] * 4 and progress["final_start_witnesses"] == 80
             and progress["completed_starts"] == 40 and progress["global_best_witnesses"] == 10,
             "final counters mismatch")
        need(len(results) == 10 and len(final_states) == 90, "final state/fixture count mismatch")
        ordered_costs = sorted(r["projected_seconds"] for r in results)
        verdict = "FEASIBLE_FOR_DEVELOPMENT" if all(r["cost_pass"] for r in results) else "COST_NO_GO"
        progress["status"] = "COMPLETE"
        report = {"schema": "r106-phase1-results-v1", "verdict": verdict,
                  "scope": "ENGINEERING_ONLY_NO_RECOVERY_POWER_OR_TARGET_CLAIM",
                  "machine_details": machine_details,
                  "startup_seconds": startup, "control_seconds": control_seconds,
                  "measured_phase_seconds": time.perf_counter() - begun,
                  "output_writing_seconds_before_final_receipt": writing_seconds,
                  "reference_timing_note": "Reference/audit time includes its inline JSONL writes; writing time is separately measured and overlaps that category.",
                  "fixed_array_memory_bytes": {"primary_model": int(model.nbytes),
                       "one_influence_matrix": int(context.matrix.nbytes),
                       "one_context_arrays": sum(int(getattr(context, name).nbytes) for name in
                           ("cipher", "matrix", "constant", "chain", "parity")),
                       "one_state_arrays": sum(int(getattr(current, name).nbytes) for name in
                           ("A", "b", "starts", "ranks", "plaintext", "primer")),
                       "scalar_model_estimate": sys.getsizeof(scalar) + sum(sys.getsizeof(v) for v in scalar)},
                  "production_architecture": "NumPy exact rank updates and full 94-quadgram integer rescore",
                  "proposal_count": 10000, "full_S105_calls": 0, "retries": 0,
                  "projection_cap_seconds": 45.0, "case_ceiling_seconds": 60.0,
                  "projected_max_seconds": ordered_costs[-1],
                  "projected_median_seconds": (ordered_costs[4] + ordered_costs[5]) / 2,
                  "fixtures": results, "counters": progress, "provenance": provenance,
                  "output_state_count": len(final_states), "control_counts": controls["counts"],
                  "resource_status": "PENDING_WRAPPER_RECEIPT; overrun overrides engineering verdict",
                  "model_provenance": "Pinned inherited bytes; complete training provenance unresolved"}
        writing_seconds += atomic_json(out / "PROGRESS.json", progress)
        writing_seconds += atomic_json(out / "RESULTS.json", report)
        atomic_json(out / "WRITING_TIME.json", {"output_writing_seconds_before_this_receipt": writing_seconds,
                    "note": "Includes atomic snapshots and JSONL writes/fsync; the cost of this final receipt is not included."})
        print(json.dumps({"verdict": verdict, "proposal_count": 10000,
                          "max_projected_seconds": ordered_costs[-1]}), flush=True)
    except BaseException as exc:
        progress["status"] = "GATE_FAILED" if isinstance(exc, (GateFailure, AssertionError)) else "INCOMPLETE"
        atomic_json(out / "PROGRESS.json", progress)
        atomic_json(out / "FAILURE.json", {"status": progress["status"], "error_type": type(exc).__name__,
                    "message": str(exc), "traceback": traceback.format_exc(), "progress": progress,
                    "last_attempt": last_attempt,
                    "retries_allowed": 0})
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--run", action="store_true")
    parser.add_argument("--output", required=True)
    parser.add_argument("--readiness")
    args = parser.parse_args()
    if args.prepare:
        need(digest(HERE / "PREREGISTRATION.md") == REGISTRATION_SHA256, "registration mismatch")
        print(json.dumps(gen.write_public(HERE / "PREREGISTRATION.md", args.output), sort_keys=True))
        return
    if not args.readiness:
        parser.error("--run requires --readiness; the registered job is not a quick test")
    run(args.readiness, args.output)


if __name__ == "__main__":
    main()
