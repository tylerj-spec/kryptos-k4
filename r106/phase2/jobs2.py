#!/usr/bin/env python3
"""Single-attempt launches and same-process-group workers for the phase-2 sequence."""
import argparse
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import protocol2 as p


def proc_table():
    rows = {}
    ticks, page = os.sysconf("SC_CLK_TCK"), os.sysconf("SC_PAGE_SIZE")
    for path in Path("/proc").iterdir():
        if not path.name.isdigit():
            continue
        try:
            fields = (path / "stat").read_text().rsplit(")", 1)[1].split()
            rss = int((path / "statm").read_text().split()[1]) * page / 2 ** 20
            rows[int(path.name)] = {"parent": int(fields[1]), "pgid": int(fields[2]), "rss": rss,
                                    "cpu": sum(int(x) for x in fields[11:15]) / ticks,
                                    "start_ticks": int(fields[19])}
        except (FileNotFoundError, ProcessLookupError, ValueError, IndexError):
            pass
    return rows


def descendants(table, root_pid):
    result = {root_pid} if root_pid in table else set()
    changed = True
    while changed:
        children = {pid for pid, row in table.items() if row["parent"] in result}
        changed = not children <= result
        result |= children
    return result


def supervised_worker(command, out, wall=60.0, cpu=60, expected_pgid=None):
    """No setsid/start_new_session: every worker stays in the enclosing wrapper's group.

    The production worker never spawns subprocesses. Descendant tracking also
    detects/cleans accidental children; identities include /proc start ticks.
    """
    pgid = os.getpgrp() if expected_pgid is None else expected_pgid
    p.need(pgid == os.getpgrp(), "supervisor group mismatch")
    before = time.monotonic()
    reason, peak_rss, peak_cpu, samples = None, 0.0, 0.0, 0
    tracked, observed_pgids, seen_children = {}, set(), set()

    def child_setup():
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))

    with (out / "STDOUT.txt").open("xb") as stdout, (out / "STDERR.txt").open("xb") as stderr:
        child = subprocess.Popen(command, stdout=stdout, stderr=stderr, preexec_fn=child_setup)
        status = usage = None
        while True:
            table = proc_table()
            members = descendants(table, child.pid)
            for pid in members:
                tracked[pid] = table[pid]["start_ticks"]
                observed_pgids.add(table[pid]["pgid"])
                if pid != child.pid:
                    seen_children.add(pid)
            samples += 1
            peak_rss = max(peak_rss, sum(table[pid]["rss"] for pid in members))
            peak_cpu = max(peak_cpu, sum(table[pid]["cpu"] for pid in members))
            now = time.monotonic()
            if observed_pgids - {pgid}:
                reason = "worker or descendant escaped the accounted process group"
            elif now - before >= wall:
                reason = "case wall ceiling reached"
            elif peak_cpu >= cpu:
                reason = "case CPU ceiling reached"
            elif peak_rss > 2048:
                reason = "case aggregate RSS ceiling exceeded"
            if reason:
                for pid in sorted(members, reverse=True):
                    try:
                        os.kill(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            got, stat, ru = os.wait4(child.pid, os.WNOHANG)
            if got:
                status, usage = stat, ru
                child.returncode = os.waitstatus_to_exitcode(stat)
                break
            time.sleep(0.02)
        table = proc_table()
        remaining = [pid for pid, born in tracked.items() if pid in table and table[pid]["start_ticks"] == born]
        for pid in remaining:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        # Only the direct child is deliberately spawned. Its existence is settled
        # by wait4; any other process is a source/accounting failure even if killed.
        if seen_children and reason is None:
            reason = "unexpected worker descendants (production worker must not fork)"
    elapsed = time.monotonic() - before
    used_cpu = max(peak_cpu, usage.ru_utime + usage.ru_stime)
    if reason is None and child.returncode != 0:
        reason = f"worker exit {child.returncode}"
    if reason is None and (elapsed > wall or used_cpu > cpu):
        reason = "case elapsed/CPU limit exceeded at completion"
    result = {"schema": "r106-phase2-case-resources-v1", "status": "COMPLETE" if reason is None else "INCOMPLETE",
              "reason": reason, "exit_code": child.returncode, "wall_seconds": elapsed,
              "cpu_seconds": used_cpu, "aggregate_peak_rss_mb": peak_rss,
              "wait4_peak_rss_mb": usage.ru_maxrss / 1024, "samples": samples,
              "sample_interval_s": 0.02, "worker_pid": child.pid, "expected_pgid": pgid,
              "observed_pgids": sorted(observed_pgids), "unexpected_descendants": sorted(seen_children),
              "cleanup": "DIRECT_CHILD_REAPED_NO_EXPECTED_DESCENDANTS" if not seen_children else "UNEXPECTED_DESCENDANTS_KILLED",
              "budget": {"max_wall_seconds": wall, "max_cpu_seconds": cpu, "max_ram_mb": 2048},
              "command": command, "numerical_threads": 1, "workers": 1, "retries": 0}
    p.atomic_json(out / "RESOURCES.json", result)
    return result


def launch(args):
    """Create a durable exclusive attempt before invoking the aggregate wrapper.

    The tiny launcher does not read inputs/models or perform recovery. Its claim
    also prevents a second wrapper invocation overwriting the first resource log.
    """
    mode = args.launch
    readiness = HERE / "RUN_READINESS.json"
    p.need(Path(args.readiness).resolve() == readiness and readiness.is_file(), "reviewed readiness absent")
    p.need(p.frozen_blob(args.readiness_commit, "r106/phase2/RUN_READINESS.json") == readiness.read_bytes(),
           "readiness must already be committed")
    p.need(not (HERE / OUTPUT_NAME(mode)).exists() and not (HERE / p.RESOURCE_NAMES[mode]).exists(),
           "attempt output or resource receipt already exists")
    child_command = [sys.executable, "-I", str(HERE / "jobs2.py"), "--run", mode,
                     "--readiness", str(readiness), "--readiness-commit", args.readiness_commit]
    if args.joint_freeze:
        child_command += ["--joint-freeze", args.joint_freeze]
    if args.baseline_freeze:
        child_command += ["--baseline-freeze", args.baseline_freeze]
    claim = {"schema": "r106-phase2-exclusive-attempt-v1", "mode": mode, "command": child_command,
             "readiness_commit": args.readiness_commit, "readiness_sha256": p.digest(readiness),
             "retry_allowed": False, "pid": os.getpid(), "created_unix_ns": time.time_ns()}
    p.write_once(HERE / (mode + "_ATTEMPT.json"), p.json_bytes(claim))
    command = [sys.executable, "-I", str(p.ROOT / "audit/run_bounded_agg.py"),
               "--manifest", str(HERE / p.QA_NAMES[mode]), "--log", str(HERE / p.RESOURCE_NAMES[mode]),
               "--", *child_command]
    return subprocess.call(command)


def OUTPUT_NAME(mode):
    return p.OUTPUT_NAMES[mode]


def worker_command(mode, ident):
    return [sys.executable, "-I", str(HERE / "jobs2.py"), "--worker", mode, "--case", ident,
            "--parent-pid", str(os.getpid()), "--parent-pgid", str(os.getpgrp())]


def run_joint(out):
    from controls2 import run_controls
    controls = run_controls()
    p.atomic_json(out / "CONTROLS.json", controls)
    cases = p.load_challenges()
    results, answers = [], []
    progress = {"status": "RUNNING", "completed_cases": 0, "completed_starts": 0,
                "completed_proposals": 0, "retained_states": 0, "final_states": 0,
                "proposal_types": [0] * 4, "S105_calls": 0}
    p.atomic_json(out / "PROGRESS.json", progress)
    for row in cases:
        case_out = out / row["id"]
        case_out.mkdir()
        p.atomic_json(out / "PROGRESS.json", {**progress, "active_case": row["id"]})
        resources = supervised_worker(worker_command("joint", row["id"]), case_out)
        p.need(resources["status"] == "COMPLETE", "case interrupted; registered job stops without retry")
        result = json.loads((case_out / "CASE_RESULT.json").read_bytes())
        states = json.loads((case_out / "FINAL_STATES.json").read_bytes())
        p.need(result["status"] == "COMPLETE" and result["counters"]["completed_proposals"] == 100000 and
               len(states) == 9, "case outputs incomplete")
        results.append(result)
        answers.extend(states)
        progress["completed_cases"] += 1
        progress["completed_starts"] += 4
        progress["completed_proposals"] += 100000
        progress["retained_states"] += result["counters"]["retained_states"]
        progress["final_states"] += 9
        progress["proposal_types"] = [a + b for a, b in zip(progress["proposal_types"], result["counters"]["proposal_types"])]
        p.atomic_json(out / "CASE_RESULTS.json", results)
        p.atomic_json(out / "ANSWERS.json", answers)
        p.atomic_json(out / "PROGRESS.json", progress)
        print(json.dumps({"case": row["id"], "completed_cases": progress["completed_cases"],
                          "proposals": progress["completed_proposals"], "case_wall_seconds": resources["wall_seconds"]}), flush=True)
    p.need(progress["completed_proposals"] == 2500000 and len(answers) == 225 and
           progress["proposal_types"] == [2000000, 250000, 125000, 125000], "job work counters differ")
    progress["status"] = "COMPLETE"
    p.atomic_json(out / "PROGRESS.json", progress)
    return {"schema": "r106-phase2-joint-result-v1", "status": "COMPLETE", "counters": progress,
            "controls": controls, "candidate_count": 25, "retained_final_state_count": 225,
            "resource_status": "PENDING_AGGREGATE_WRAPPER", "recovery_verdict": "NOT_EVALUATED_BEFORE_FREEZE",
            "truth_access": "PROCEDURAL_SEPARATION_ONLY_NO_TRUTH_FILE_READ_BY_SEARCH"}


def run_baselines(out, joint_freeze, provenance):
    from freeze2 import FrozenBundle, require_complete, frozen_truth
    p.need(joint_freeze is not None, "baselines require a frozen complete joint answer bundle")
    joint = FrozenBundle(joint_freeze, "joint")
    require_complete(joint, provenance)
    truth = frozen_truth(provenance["source_commit"])
    by_name = {row["name"]: row for row in truth["cases"]}
    results = []
    for name in ("P00", "P09"):
        planted = by_name[name]
        row = {k: planted[k] for k in ("id", "ciphertext", "B", "L", "s1", "s2")}
        row["baseline_name"] = name
        row["seed"] = int.from_bytes(__import__("hashlib").sha256((p.PREFIX.decode() + "/baseline/" + name).encode("ascii")).digest(), "big")
        case_out = out / name
        case_out.mkdir()
        p.write_once(case_out / "BASELINE_INPUT.json", p.json_bytes(row))
        resources = supervised_worker(worker_command("baseline", name), case_out)
        p.need(resources["status"] == "COMPLETE", "S105 baseline interrupted; no retry")
        result = json.loads((case_out / "BASELINE_RESULT.json").read_bytes())
        p.need(result["status"] == "COMPLETE" and result["S105_calls"] == 1, "baseline output incomplete")
        results.append(result)
        p.atomic_json(out / "RESULTS.json", results)
        p.atomic_json(out / "PROGRESS.json", {"status": "RUNNING", "completed_baselines": len(results), "S105_calls": len(results)})
    p.atomic_json(out / "PROGRESS.json", {"status": "COMPLETE", "completed_baselines": 2, "S105_calls": 2})
    return {"schema": "r106-phase2-baseline-result-v1", "status": "COMPLETE", "S105_calls": 2,
            "joint_answer_freeze": joint.commit, "joint_manifest_sha256": joint.manifest_sha256,
            "recovery_verdict": "NOT_EVALUATED_BEFORE_BASELINE_FREEZE", "resource_status": "PENDING_AGGREGATE_WRAPPER"}


def baseline_worker(row, out):
    import importlib.util
    import random
    sys.path.insert(0, str(p.PHASE1))
    import reference106 as ref
    p.need(p.digest(p.ROOT / "r105/solve105.py") == p.S105_SHA256 and p.digest(p.MODEL_PATH) == p.MODEL_SHA256,
           "baseline dependency bytes changed")
    spec = importlib.util.spec_from_file_location("frozen_s105_phase2", p.ROOT / "r105/solve105.py")
    solver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(solver)
    answer = solver.solve(row["ciphertext"], row["B"], row["L"], row["s1"], row["s2"],
                          random.Random(row["seed"]), trace=None)
    starts = list(answer["offsets"])
    b = [row["B"].index(ch) for ch in p.AZ]
    literal = ref.from_starts(row["ciphertext"], answer["A"], b, row["L"], row["s1"], row["s2"], answer["c"], starts)
    p.need(literal["plaintext"] == answer["plaintext"], "S105 returned plaintext/offset disagreement")
    scores = ref.load_scores(p.MODEL_PATH)
    integer_score = ref.score(answer["plaintext"], scores)
    p.need(integer_score == round(answer["score"] * 10000), "S105/scalar score disagreement")
    record = {**literal, "A": answer["A"], "b": b, "c": answer["c"], "starts": starts,
              "L": row["L"], "s1": row["s1"], "s2": row["s2"], "integer_score": integer_score,
              "case": row["id"], "baseline_name": row["baseline_name"]}
    witness = ref.witness(row["ciphertext"], record, scores)
    p.atomic_json(out / "BASELINE_RESULT.json", {"schema": "r106-phase2-S105-baseline-v1", "status": "COMPLETE",
                  "S105_calls": 1, "trace_argument": None, "seed": row["seed"], "state": record,
                  "witness": witness, "solver_return": answer, "solver_sha256": p.S105_SHA256})


def worker(args):
    p.need(args.worker in ("joint", "baseline"), "bad internal worker mode")
    p.need(args.parent_pid == os.getppid() and args.parent_pgid == os.getpgrp() == os.getpgid(os.getppid()),
           "internal worker must remain in its live controller group")
    parent = [x.decode() for x in Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0") if x]
    p.need(str(HERE / "jobs2.py") in parent and "--run" in parent and args.worker in parent,
           "internal worker has no authorized controller")
    p.check_dependency_bytes()
    p.check_runtime()
    out = HERE / p.OUTPUT_NAMES[args.worker] / args.case
    p.need(out.is_dir() and out.parent == HERE / p.OUTPUT_NAMES[args.worker], "fixed worker output required")
    p.write_once(out / "CASE_STARTED.json", p.json_bytes({"case": args.case, "worker_pid": os.getpid(),
                 "controller_pid": os.getppid(), "pgid": os.getpgrp(), "retries_allowed": 0}))
    try:
        if args.worker == "joint":
            rows = p.load_challenges()
            selected = [r for r in rows if r["id"] == args.case]
            p.need(len(selected) == 1, "worker cannot accept an arbitrary input")
            from search2 import solve_case
            solve_case(selected[0], out)
        else:
            p.need(args.case in ("P00", "P09"), "unregistered baseline name")
            row = json.loads((out / "BASELINE_INPUT.json").read_bytes())
            p.need(set(row) == {"id", "ciphertext", "B", "L", "s1", "s2", "baseline_name", "seed"} and
                   row["baseline_name"] == args.case, "baseline worker schema differs")
            baseline_worker(row, out)
    except BaseException as exc:
        p.atomic_json(out / "FAILURE.json", {"status": "INCOMPLETE", "error_type": type(exc).__name__,
                     "message": str(exc), "traceback": traceback.format_exc(), "retries_allowed": 0})
        raise


def run(args):
    mode = args.run
    provenance = p.check_readiness(args.readiness, args.readiness_commit, mode)
    claim = json.loads((HERE / (mode + "_ATTEMPT.json")).read_bytes())
    p.need(claim["mode"] == mode and claim["readiness_commit"] == args.readiness_commit and
           claim["command"] == [sys.executable, "-I", str(HERE / "jobs2.py"), *sys.argv[1:]], "exclusive attempt claim differs")
    out = HERE / OUTPUT_NAME(mode)
    out.mkdir()  # exclusive: a stopped attempt can never be resumed or overwritten
    p.write_once(out / "STARTED.json", p.json_bytes({"schema": "r106-phase2-job-start-v1", "mode": mode,
                 "provenance": provenance, "claim_sha256": p.digest(HERE / (mode + "_ATTEMPT.json")),
                 "pid": os.getpid(), "pgid": os.getpgrp(), "retries_allowed": 0,
                 "joint_freeze": args.joint_freeze, "baseline_freeze": args.baseline_freeze}))
    try:
        if mode == "joint":
            p.need(args.joint_freeze is None and args.baseline_freeze is None, "joint search cannot consume prior answers")
            result = run_joint(out)
        elif mode == "baseline":
            p.need(args.baseline_freeze is None, "baseline cannot consume baseline outputs")
            result = run_baselines(out, args.joint_freeze, provenance)
        else:
            from evaluate2 import evaluate
            result = evaluate(out, args.joint_freeze, args.baseline_freeze, provenance)
        p.atomic_json(out / "JOB_RESULT.json", result)
    except BaseException as exc:
        p.atomic_json(out / "FAILURE.json", {"status": "INCOMPLETE", "error_type": type(exc).__name__,
                     "message": str(exc), "traceback": traceback.format_exc(), "retries_allowed": 0})
        raise


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_mutually_exclusive_group(required=True)
    modes.add_argument("--launch", choices=tuple(p.BUDGETS))
    modes.add_argument("--run", choices=tuple(p.BUDGETS))
    modes.add_argument("--worker", choices=("joint", "baseline"), help=argparse.SUPPRESS)
    ap.add_argument("--readiness", default=str(HERE / "RUN_READINESS.json"))
    ap.add_argument("--readiness-commit")
    ap.add_argument("--joint-freeze")
    ap.add_argument("--baseline-freeze")
    ap.add_argument("--case")
    ap.add_argument("--parent-pid", type=int)
    ap.add_argument("--parent-pgid", type=int)
    args = ap.parse_args()
    if args.launch:
        return launch(args)
    if args.worker:
        worker(args)
    else:
        run(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
