#!/usr/bin/env python3
"""Short deployment controls only: no P33 optimizer, real model or target input.

Host mode builds a deliberately minimal staging fixture and a dummy model file.
It uses the launcher's exact Docker flags and immutable image selection. Each
container first checks the boundary, then runs the unchanged aggregate wrapper
on a deliberate child-process wall, CPU or aggregate-memory violation. A live
supervisor remains inside that same namespace to check that no worker survives.

The fixture is NOT a 22-file solver bundle and cannot satisfy target admission.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

WRAPPER_SHA = "95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7"
CASES = {
    "wall": {"budget": {"max_wall_seconds": 1, "max_cpu_seconds": 8, "max_ram_mb": 256},
             "reason": "wall-clock budget exceeded", "children": 1},
    "cpu": {"budget": {"max_wall_seconds": 15, "max_cpu_seconds": 1, "max_ram_mb": 256},
            "reason": "aggregate CPU budget exceeded", "children": 1},
    "memory": {"budget": {"max_wall_seconds": 15, "max_cpu_seconds": 8, "max_ram_mb": 256},
               "reason": "aggregate memory budget exceeded", "children": 2},
}


def write_json(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def proc_info(pid):
    try:
        text = Path(f"/proc/{pid}/stat").read_text()
    except (FileNotFoundError, ProcessLookupError):
        return None
    fields = text[text.rindex(")") + 2:].split()
    return {"pid": int(pid), "state": fields[0], "pgid": int(fields[2]), "start_ticks": int(fields[19])}


def child(kind):
    if kind == "cpu":
        value = 0
        while True:
            value = (value * 1664525 + 1013904223) & 0xffffffff
    if kind == "memory":
        # Each process remains below 256 MiB RLIMIT_AS; together they exceed
        # the aggregate 256 MiB RSS cap. Touch every page to make it resident.
        memory = bytearray(160 * 1024 * 1024)
        for i in range(0, len(memory), 4096):
            memory[i] = 1
    time.sleep(60)


def job(kind):
    children = [subprocess.Popen([sys.executable, "-I", __file__, "child", kind])
                for _ in range(CASES[kind]["children"])]
    identities = [proc_info(os.getpid())] + [proc_info(p.pid) for p in children]
    write_json("/out/workers.json", {"pgid": os.getpgrp(), "workers": identities})
    for process in children:
        process.wait()


def reap_available():
    reaped = []
    while True:
        try:
            pid, status = os.waitpid(-1, os.WNOHANG)
        except ChildProcessError:
            break
        if pid == 0:
            break
        reaped.append({"pid": pid, "status": status})
    return reaped


def supervisor(kind):
    command = [sys.executable, "-I", "/m/audit/run_bounded_agg.py", "--manifest", "/in/resources.json",
               "--log", "/out/resources.json", "--", sys.executable, "-I", __file__, "job", kind]
    result = subprocess.run(command, capture_output=True, text=True, timeout=25)
    Path("/out/worker_stdout.txt").write_text(result.stdout)
    Path("/out/worker_stderr.txt").write_text(result.stderr)
    resources = json.loads(Path("/out/resources.json").read_text())
    workers = json.loads(Path("/out/workers.json").read_text())
    reaped, survivors = [], []
    deadline = time.monotonic() + 2
    while True:
        reaped.extend(reap_available())
        survivors = []
        for entry in Path("/proc").iterdir():
            if entry.name.isdigit():
                current = proc_info(int(entry.name))
                if current and current["pgid"] == workers["pgid"] and current["state"] != "Z":
                    survivors.append(current)
        if not survivors or time.monotonic() >= deadline:
            break
        time.sleep(.05)
    same_recorded_processes = []
    for original in workers["workers"]:
        current = proc_info(original["pid"])
        if current and current["start_ticks"] == original["start_ticks"] and current["state"] != "Z":
            same_recorded_processes.append(current)
    expected = CASES[kind]
    ok = (result.returncode != 0 and resources["status"] == "INCOMPLETE"
          and resources["reason"].startswith(expected["reason"])
          and resources["budget"] == expected["budget"]
          and len(workers["workers"]) == 1 + expected["children"]
          and not survivors and not same_recorded_processes)
    report = {"schema": "p35-launcher-resource-fault-v1", "case": kind, "all_ok": ok,
              "expected_reason_prefix": expected["reason"], "wrapper_returncode": result.returncode,
              "resource_log": resources, "worker_identities": workers,
              "surviving_group_members": survivors, "surviving_recorded_workers": same_recorded_processes,
              "reaped_by_supervisor": reaped, "wrapper_sha256": WRAPPER_SHA,
              "solver_executed": False, "target_executed": False, "production_admissible": False,
              "scope": "SYNTHETIC_DEPLOYMENT_ENGINEERING"}
    write_json("/out/FAULT_RESULT.json", report)
    print(json.dumps(report), flush=True)
    if not ok:
        raise SystemExit("resource failure or child cleanup did not meet the engineering contract")


def fixture(root, kind, wrapper):
    stage, model, output = root / "stage", root / "dummy-model.bin", root / "output"
    for name in (".github", "audit", "k4kit", "r118", "r59"):
        (stage / "source" / name).mkdir(parents=True)
    (stage / "monitor" / "audit").mkdir(parents=True)
    (stage / "inputs").mkdir()
    output.mkdir()
    # No actual solver, ciphertext or corpus is copied into this fixture.
    shutil.copyfile(__file__, stage / "source" / "engineering_fault_probe.py")
    shutil.copyfile(wrapper, stage / "monitor" / "audit" / "run_bounded_agg.py")
    write_json(stage / "inputs" / "resources.json", {"resource_budget": CASES[kind]["budget"]})
    model.write_bytes(b"DUMMY ENGINEERING FILE: NOT THE REGISTERED LANGUAGE MODEL\n")
    # The boundary's expected top-level listing includes only these five dirs.
    (stage / "source" / "engineering_fault_probe.py").rename(stage / "source" / "audit" / "engineering_fault_probe.py")
    return stage, model, output


def host():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import launch as L
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--image", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    wrapper = L.ROOT / "audit/run_bounded_agg.py"
    if hashlib.sha256(wrapper.read_bytes()).hexdigest() != WRAPPER_SHA:
        raise SystemExit("unchanged aggregate wrapper pin does not match")
    image = L.resolve_image(args.image)
    summary = {"scope": "SYNTHETIC_DEPLOYMENT_ENGINEERING", "production_admissible": False,
               "target_executed": False, "solver_executed": False, "real_model_used": False,
               "image": image, "cases": {}}
    for kind in CASES:
        case_root = out / kind
        case_root.mkdir()
        stage, model, output = fixture(case_root, kind, wrapper)
        boundary = L.boundary_checks(stage, model, output, image["id"])
        write_json(case_root / "BOUNDARY_RESULT.json", boundary)
        if not boundary["all_ok"]:
            raise SystemExit("synthetic boundary probe failed: " + kind)
        name = f"p35-engineering-{os.getpid()}-{kind}"
        command = L.docker_base(stage, model, output, image["id"])
        command[3:3] = ["--name", name]
        command += ["python3", "-I", "/w/audit/engineering_fault_probe.py", "supervisor", kind]
        try:
            result = L.run(command, capture_output=True, text=True, timeout=45)
        finally:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, text=True, timeout=10)
        (case_root / "container_stdout.txt").write_text(result.stdout)
        (case_root / "container_stderr.txt").write_text(result.stderr)
        report = json.loads((output / "FAULT_RESULT.json").read_text())
        summary["cases"][kind] = {"all_ok": report["all_ok"], "reason": report["resource_log"]["reason"],
                                  "container_returncode": result.returncode,
                                  "surviving_group_members": report["surviving_group_members"]}
        if result.returncode or not report["all_ok"]:
            write_json(out / "ENGINEERING_RESULT.json", summary)
            raise SystemExit("synthetic resource probe failed: " + kind)
    summary["all_ok"] = all(case["all_ok"] for case in summary["cases"].values())
    write_json(out / "ENGINEERING_RESULT.json", summary)
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in {"supervisor", "job", "child"} and sys.argv[2] in CASES:
        {"supervisor": supervisor, "job": job, "child": child}[sys.argv[1]](sys.argv[2])
    else:
        host()
