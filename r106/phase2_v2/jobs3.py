#!/usr/bin/env python3
"""One claimed V2 job; one same-group case worker; no retry or resume."""
import argparse
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import protocol3 as p

def proc_table():
    out = {}
    tick, page = os.sysconf("SC_CLK_TCK"), os.sysconf("SC_PAGE_SIZE")
    for token in os.listdir("/proc"):
        if not token.isdigit():
            continue
        try:
            raw = Path(f"/proc/{token}/stat").read_text()
            f = raw[raw.rindex(")")+2:].split()
            out[int(token)] = {"ppid": int(f[1]), "pgid": int(f[2]), "born": f[19],
                              "cpu": sum(int(v) for v in f[11:15])/tick, "rss": int(f[21])*page/2**20}
        except (FileNotFoundError, ProcessLookupError, ValueError, IndexError):
            pass
    return out

def descendants(table, pid):
    found = {pid} if pid in table else set()
    while True:
        more = {q for q,r in table.items() if r["ppid"] in found}
        if more <= found:
            return found
        found |= more

def supervised_worker(command, out, *, wall=60.0, cpu=60, engineering=False):
    """The after-write completion is returned to the controller's CASE_RESULTS.

    Resource-file serialization and fsync are included in this final wall/CPU
    observation. A late cap failure cannot produce a COMPLETE aggregate job.
    """
    begun, own_cpu, pgid = time.monotonic(), time.process_time(), os.getpgrp()
    out = Path(out)
    out.mkdir(exist_ok=False)
    samples, peak_rss, peak_cpu, reason = 0, 0.0, 0.0, None
    tracked, groups, extra = {}, set(), set()
    def setup():
        resource.setrlimit(resource.RLIMIT_CPU, (cpu,cpu))
    with (out/"STDOUT.txt").open("xb") as stdout, (out/"STDERR.txt").open("xb") as stderr:
        child = subprocess.Popen(command,stdout=stdout,stderr=stderr,preexec_fn=setup)
        while True:
            table = proc_table()
            members = descendants(table,child.pid)
            for pid in members:
                tracked[pid] = table[pid]["born"]
                groups.add(table[pid]["pgid"])
                if pid != child.pid:
                    extra.add(pid)
            samples += 1
            peak_rss = max(peak_rss,sum(r["rss"] for r in table.values() if r["pgid"] == pgid))
            peak_cpu = max(peak_cpu,sum(table[pid]["cpu"] for pid in members)+(time.process_time()-own_cpu))
            log_bytes = sum((out/n).stat().st_size for n in ("STDOUT.txt","STDERR.txt"))
            if groups-{pgid}:
                reason = "case process escaped aggregate group"
            elif time.monotonic()-begun >= wall:
                reason = "case wall ceiling reached"
            elif peak_cpu >= cpu:
                reason = "case CPU ceiling reached"
            elif peak_rss > 2048:
                reason = "case aggregate RSS exceeded"
            elif log_bytes > 1024*1024-65536:
                reason = "unexpected logs exhaust reserved case-output allowance"
            if reason:
                for pid in sorted(members,reverse=True):
                    try:
                        os.kill(pid,signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            got, status, usage = os.wait4(child.pid,os.WNOHANG)
            if got:
                child.returncode = os.waitstatus_to_exitcode(status)
                break
            time.sleep(.02)
        table = proc_table()
        for pid,born in tracked.items():
            if pid in table and table[pid]["born"] == born:
                try:
                    os.kill(pid,signal.SIGKILL)
                except ProcessLookupError:
                    pass
    if extra and reason is None:
        reason = "unexpected case descendants"
    if child.returncode != 0 and reason is None:
        reason = f"case worker exit {child.returncode}"
    accounting = None
    for name in ("FAILURE.json","RETENTION_LIMIT_FAILURE.json","CASE_RESULT.json"):
        if (out/name).is_file():
            accounting = p.parse((out/name).read_bytes()).get("output_accounting")
            break
    if not engineering and accounting is None and reason is None:
        reason = "final serialized-byte accounting missing"
    log_bytes = sum((out/n).stat().st_size for n in ("STDOUT.txt","STDERR.txt"))
    if accounting is not None:
        p.need(type(accounting["worker_serialized_bytes"]) is int and accounting["worker_serialized_bytes"] >= 0, "invalid byte counter")
        if accounting["full_state_rows"] > 10000 or accounting["worker_serialized_bytes"]+log_bytes > 64*2**20-65536:
            reason = "case output hard cap exceeded"
        if reason is None and (accounting["reserved_full_state_rows"] != 0 or
                               accounting["full_state_rows"] > 9984 or accounting["worker_serialized_bytes"]+log_bytes > 63*2**20):
            reason = "successful case used reserved failure allowance"
    child_cpu = usage.ru_utime+usage.ru_stime
    used_cpu = max(peak_cpu,child_cpu+time.process_time()-own_cpu)
    wall_now = time.monotonic()-begun
    if reason is None and (wall_now > wall or used_cpu > cpu):
        reason = "case end-to-end cap exceeded before resource retention"
    row = {"schema":"r106-v2-case-resources-v1","status":"COMPLETE" if reason is None else "INCOMPLETE",
        "reason":reason,"exit_code":child.returncode,"wall_seconds_before_receipt_write":wall_now,"cpu_seconds_before_receipt_write":used_cpu,
        "aggregate_peak_rss_mb":peak_rss,"wait4_peak_rss_mb":usage.ru_maxrss/1024,"samples":samples,"sample_interval_s":.02,
        "worker_pid":child.pid,"controller_pid":os.getpid(),"expected_pgid":pgid,"observed_pgids":sorted(groups),
        "unexpected_descendants":sorted(extra),"cleanup":"DIRECT_CHILD_REAPED_NO_EXPECTED_DESCENDANTS" if not extra else "UNEXPECTED_DESCENDANTS_KILLED",
        "budget":{"max_wall_seconds":wall,"max_cpu_seconds":cpu,"max_ram_mb":2048},"command":command,
        "workers":1,"numerical_threads":1,"retries":0,"worker_output_accounting":accounting,"external_log_bytes":log_bytes,
        "resource_serialized_bytes":0,"case_output_cumulative_bytes":None}
    for _ in range(16):
        raw = p.encode(row)
        total = accounting["worker_serialized_bytes"]+log_bytes+len(raw) if accounting is not None else None
        if row["resource_serialized_bytes"] == len(raw) and row["case_output_cumulative_bytes"] == total:
            break
        row["resource_serialized_bytes"],row["case_output_cumulative_bytes"] = len(raw),total
    else:
        raise p.Failure("resource serialization accounting failed")
    p.need(len(raw) <= 65536 and (total is None or total <= 64*2**20), "resource receipt exceeds reserved cap")
    p.write_once(out/"RESOURCES.json",raw)
    completion_wall = time.monotonic()-begun
    completion_cpu = max(peak_cpu,child_cpu+time.process_time()-own_cpu)
    complete = reason is None and completion_wall <= wall and completion_cpu <= cpu
    return {"schema":"r106-v2-case-completion-v1","case":out.name,"status":"COMPLETE" if complete else "INCOMPLETE",
            "reason":reason if reason else None if complete else "case cap exceeded while retaining resource receipt",
            "wall_seconds_including_resource_write":completion_wall,"cpu_seconds_including_resource_write":completion_cpu,
            "resource_sha256":p.sha(raw),"case_output_cumulative_bytes":total,"resource_serialized_bytes":len(raw)}

def launch(args):
    mode = args.launch
    ready = HERE/"RUN_READINESS.json"
    p.need(Path(args.readiness).resolve() == ready and ready.is_file(), "reviewed readiness absent")
    raw = ready.read_bytes()
    p.need(p.blob(args.readiness_commit,p.BASE+"RUN_READINESS.json") == raw,"readiness not frozen")
    p.need(not (HERE/p.OUTPUT_NAMES[mode]).exists() and not (HERE/(mode+"_resources.json")).exists(), "attempt output already exists")
    child = [sys.executable,"-B","-I",str(HERE/"jobs3.py"),"--run",mode,"--readiness",str(ready),"--readiness-commit",args.readiness_commit]
    if args.joint_freeze:
        child += ["--joint-freeze",args.joint_freeze]
    claim = {"schema":"r106-v2-exclusive-attempt-v1","mode":mode,"command":child,"readiness_commit":args.readiness_commit,
             "readiness_sha256":p.sha(raw),"retry_allowed":False,"created_unix_ns":time.time_ns(),"pid":os.getpid()}
    p.write_once(HERE/(mode+"_ATTEMPT.json"),p.encode(claim))
    environment = dict(os.environ)
    environment.update({k:"1" for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS")})
    command = [sys.executable,"-B","-I",str(p.ROOT/"audit/run_bounded_agg.py"),"--manifest",str(HERE/p.QA_NAMES[mode]),
               "--log",str(HERE/(mode+"_resources.json")),"--",*child]
    return subprocess.call(command,env=environment)

def worker(args):
    p.need(args.parent_pid == os.getppid() and args.parent_pgid == os.getpgrp() == os.getpgid(os.getppid()),"worker escaped controller group")
    parent = [x.decode() for x in Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0") if x]
    p.need(str(HERE/"jobs3.py") in parent and "--run" in parent and "joint" in parent,"no authorized controller")
    for path,h in p.manifest((HERE/"SOURCE.sha256").read_bytes(),p.SOURCE_FILES).items():
        p.need(p.digest(p.ROOT/path) == h,"source changed before case")
    rows = p.load_challenges()
    p.need(args.case in {r["id"] for r in rows},"unknown registered case")
    row = next(r for r in rows if r["id"] == args.case)
    from search3 import solve_case
    out = HERE/p.OUTPUT_NAMES["joint"]/args.case
    p.need(out.is_dir(),"case directory absent")
    identity = {"case":args.case,"worker_pid":os.getpid(),"controller_pid":os.getppid(),"pgid":os.getpgrp(),"retries_allowed":0}
    solve_case(row,out,identity)

def run_joint(out):
    from controls3 import run_controls
    control = run_controls()
    p.write_once(out/"CONTROLS.json",p.encode(control))
    rows = p.load_challenges()
    results,answers = [],[]
    totals = {"completed_cases":0,"completed_trajectories":0,"kernel_proposals":0,"acceptance_words":0,
              "proposal_types":[0]*4,"outer_decisions":0,"full_state_rows":0,"arm_winners":0,"new_S105_calls":0}
    for row in rows:
        command = [sys.executable,"-B","-I",str(HERE/"jobs3.py"),"--worker","--case",row["id"],
                   "--parent-pid",str(os.getpid()),"--parent-pgid",str(os.getpgrp())]
        completion = supervised_worker(command,out/row["id"])
        results.append(completion)
        p.atomic(out/"CASE_RESULTS.json",p.encode(results))
        p.need(completion["status"] == "COMPLETE","case incomplete; entire job stops without retry")
        raw = (out/row["id"]/"CASE_RESULT.json").read_bytes()
        result = p.parse(raw)
        p.need(result["status"] == "COMPLETE" and result["counts"]["kernel_proposals"] == result["counts"]["acceptance_words"] == 864800,
               "registered paired work incomplete")
        completion["worker_result_sha256"] = p.sha(raw)
        for arm in ("primary","diagnostic"):
            answers.append({"case":row["id"],"arm":arm,**result["arms"][arm]})
        totals["completed_cases"] += 1
        totals["completed_trajectories"] += 4
        for field in ("kernel_proposals","acceptance_words","outer_decisions"):
            totals[field] += result["counts"][field]
        totals["proposal_types"] = [a+b for a,b in zip(totals["proposal_types"],result["counts"]["proposal_types"])]
        totals["full_state_rows"] += result["output_accounting"]["full_state_rows"]
        totals["arm_winners"] += 2
        p.atomic(out/"CASE_RESULTS.json",p.encode(results))
        p.atomic(out/"ANSWERS.json",p.encode(answers))
        p.atomic(out/"PROGRESS.json",p.encode({"status":"RUNNING","counts":totals}))
    p.need(totals["kernel_proposals"] == totals["acceptance_words"] == 21620000 and totals["proposal_types"] == [18248000,1091000,1140500,1140500],"job totals differ")
    p.atomic(out/"PROGRESS.json",p.encode({"status":"COMPLETE","counts":totals}))
    return {"schema":"r106-v2-joint-result-v1","status":"COMPLETE","counts":totals,"controls":control,
            "recovery_verdict":"NOT_EVALUATED_BEFORE_FREEZE","truth_access":"PROCEDURAL_SEPARATION_NO_TRUTH_READ_BY_SEARCH",
            "resource_status":"PENDING_AGGREGATE_WRAPPER"}

def run(args):
    mode = args.run
    provenance = p.check_readiness(args.readiness,args.readiness_commit,mode)
    claim = p.parse((HERE/(mode+"_ATTEMPT.json")).read_bytes())
    expected = [sys.executable,"-B","-I",str(HERE/"jobs3.py"),*sys.argv[1:]]
    p.need(claim["command"] == expected and claim["retry_allowed"] is False and claim["mode"] == mode,"exclusive claim differs")
    out = HERE/p.OUTPUT_NAMES[mode]
    out.mkdir(exist_ok=False)
    p.write_once(out/"STARTED.json",p.encode({"schema":"r106-v2-job-start-v1","mode":mode,"provenance":provenance,
        "pid":os.getpid(),"pgid":os.getpgrp(),"claim_sha256":p.digest(HERE/(mode+"_ATTEMPT.json")),
        "joint_freeze":args.joint_freeze,"retries_allowed":0}))
    try:
        if mode == "joint":
            p.need(args.joint_freeze is None,"search cannot consume an earlier answer freeze")
            result = run_joint(out)
        else:
            from evaluate3 import evaluate
            result = evaluate(out,args.joint_freeze,provenance)
        p.write_once(out/"JOB_RESULT.json",p.encode(result))
    except BaseException as error:
        p.write_once(out/"FAILURE.json",p.encode({"status":"INCOMPLETE","error_type":type(error).__name__,"message":str(error)[:4096],"retries_allowed":0}))
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--launch",choices=tuple(p.BUDGETS))
    choice.add_argument("--run",choices=tuple(p.BUDGETS))
    choice.add_argument("--worker",action="store_true")
    parser.add_argument("--readiness",type=Path,default=HERE/"RUN_READINESS.json")
    parser.add_argument("--readiness-commit")
    parser.add_argument("--joint-freeze")
    parser.add_argument("--case")
    parser.add_argument("--parent-pid",type=int)
    parser.add_argument("--parent-pgid",type=int)
    args = parser.parse_args()
    try:
        if args.launch:
            return launch(args)
        worker(args) if args.worker else run(args)
        return 0
    except BaseException as error:
        print(type(error).__name__+": "+str(error)[:4096],file=sys.stderr,flush=True)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
