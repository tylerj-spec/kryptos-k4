#!/usr/bin/env python3
"""P35 launcher (Claude, 19 Dec 2026). Runs the UNCHANGED frozen P33 runner once, inside an isolated container,
under the pinned aggregate resource wrapper, on a prepared 201-input panel. Standard library only.

  python3 -I audit/p35/launcher/launch.py --mode synthetic --prepared PREP --model LM6.bin --image IMAGE --out OUT

Order inside one call:
 1. refuse target mode unless an adopted registration pins this launcher, the image digest and the custody commit
    (not yet adopted: target mode always refuses in this version);
 2. stage the 22 allowlisted source files with ChatGPT's reviewed `p35_pipeline.py stage` (it re-verifies every
    pin, the custody commitment and the input hash);
 3. boundary checks in the same image and flags: no network, read-only source/model/inputs, read-only root;
 4. the single run: `run_bounded_agg.py` (inside the container, so it accounts for every worker) wrapping
    `run_frozen.py`; a heartbeat line every 300 s; no retry;
 5. `p35_pipeline.py verify` on the outputs (every candidate's 97-position witness, classifier agreement, 300 s
    per-case reported CPU cap), and LAUNCH_RECEIPT.json with every hash, the resolved image digest and timings.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIPE = ROOT / "audit/p35/draft_implementation/p35_pipeline.py"
HEARTBEAT = 300
EXPECTED_PYTHON = (3, 11)
EXPECTED_NUMPY = "2.2.6"
DOCKER_FLAGS = ["--network", "none", "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                "--pids-limit", "256", "--memory", "13g", "--cpus", "4", "--tmpfs", "/tmp:rw,size=256m",
                "--shm-size", "256m", "-e", "PYTHONDONTWRITEBYTECODE=1", "-e", "OMP_NUM_THREADS=1",
                "-e", "OPENBLAS_NUM_THREADS=1", "-e", "MKL_NUM_THREADS=1"]


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, **kw):
    print("+", " ".join(map(str, cmd)), flush=True)
    return subprocess.run([str(c) for c in cmd], **kw)


def worker_count(value):
    """The CPU quota is not a worker-count limit; enforce the latter separately."""
    if type(value) is bool:
        raise ValueError("workers must be an integer from 1 to 4")
    n = int(value)
    if str(n) != str(value) or not 1 <= n <= 4:
        raise ValueError("workers must be an integer from 1 to 4")
    return n


def canonical_mount_path(value):
    path = Path(value).expanduser().resolve(strict=True)
    if any(c in str(path) for c in (":", "\n", "\r")):
        raise ValueError("unsupported Docker bind-mount path")
    return path


def validate_mount_layout(stage, model, out):
    """Compare real paths, including symlinked parents, before constructing mounts.

    A writable ancestor/descendant alias defeats a separate read-only mount.
    The fresh output directory and every read-only root must therefore be
    disjoint. This does not claim protection against a malicious host changing
    paths after validation; the reviewed launcher and host are trusted.
    """
    stage, model, out = map(canonical_mount_path, (stage, model, out))
    if not stage.is_dir() or not out.is_dir() or not model.is_file():
        raise ValueError("invalid staging/model/output mount type")
    readonly = [stage, model]
    for name in ("source", "monitor", "inputs"):
        p = canonical_mount_path(stage / name)
        if not p.is_dir() or stage not in p.parents:
            raise ValueError("staged root escapes its staging directory")
        readonly.append(p)
    for path in readonly:
        if path == out or path in out.parents or out in path.parents:
            raise ValueError("read-only staging/model overlaps writable output")
    return stage, model, out


def resolve_image(image):
    inspected = run(["docker", "image", "inspect", image], capture_output=True, text=True)
    if inspected.returncode:
        raise ValueError("runtime image inspection failed")
    values = json.loads(inspected.stdout)
    if len(values) != 1 or not re.fullmatch(r"sha256:[0-9a-f]{64}", values[0].get("Id", "")):
        raise ValueError("runtime image has no immutable image ID")
    value = values[0]
    return {"ref_requested": image, "id": value["Id"], "repo_digests": value.get("RepoDigests", [])}


def docker_base(stage, model, out, image):
    stage, model, out = validate_mount_layout(stage, model, out)
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
        raise ValueError("Docker must run the resolved immutable image ID")
    uid = f"{os.getuid()}:{os.getgid()}"
    return ["docker", "run", "--rm", *DOCKER_FLAGS, "--user", uid,
            "-v", f"{stage}/source:/w:ro", "-v", f"{stage}/monitor:/m:ro", "-v", f"{stage}/inputs:/in:ro",
            "-v", f"{model}:/model/lm6.bin:ro", "-v", f"{out}:/out:rw", image]


def boundary_ok(checks):
    mounts = checks.get("mount_options", {})
    return (checks.get("network", "").startswith("BLOCKED") and checks.get("uid", 0) != 0
            and checks.get("interfaces") == ["lo"]
            and all(checks.get(p, "").startswith("READ-ONLY")
                    for p in ("/w/probe", "/m/probe", "/in/probe", "/probe", "/model/lm6.bin"))
            and all("ro" in mounts.get(p, []) for p in ("/", "/w", "/m", "/in", "/model/lm6.bin"))
            and "rw" in mounts.get("/out", [])
            and checks.get("visible_top") == [".github", "audit", "k4kit", "r118", "r59"]
            and checks.get("output_initially_empty") is True and checks.get("output_writable") is True
            and tuple(checks.get("python_major_minor", [])) == EXPECTED_PYTHON
            and checks.get("numpy") == EXPECTED_NUMPY
            and checks.get("thread_environment") == {k: "1" for k in
                                                     ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")})


def boundary_checks(stage, model, out, image):
    """Check observed mount flags and runtime as well as attempted access.

    Fixtures can exercise this helper, but are not an adopted production bundle.
    """
    probe = ("import json, socket, os\n"
             "r = {}\n"
             "try:\n socket.create_connection(('140.82.112.3', 443), timeout=3); r['network'] = 'OPEN'\n"
             "except OSError as e:\n r['network'] = 'BLOCKED: ' + type(e).__name__\n"
             "for p in ('/w/probe', '/m/probe', '/in/probe', '/probe'):\n"
             " try:\n  open(p, 'w').write('x'); r[p] = 'WRITABLE'\n"
             " except OSError as e:\n  r[p] = 'READ-ONLY: ' + type(e).__name__\n"
             "r['uid'] = os.getuid()\n"
             "try:\n fd = os.open('/model/lm6.bin', os.O_WRONLY); os.close(fd); r['/model/lm6.bin'] = 'WRITABLE'\n"
             "except OSError as e:\n r['/model/lm6.bin'] = 'READ-ONLY: ' + type(e).__name__\n"
             "r['visible_top'] = sorted(os.listdir('/w'))\n"
             "r['interfaces'] = sorted(os.listdir('/sys/class/net'))\n"
             "r['mount_options'] = {}\n"
             "for line in open('/proc/self/mountinfo'):\n"
             " fields = line.split(); r['mount_options'][fields[4]] = fields[5].split(',')\n"
             "r['output_initially_empty'] = not os.listdir('/out')\n"
             "with open('/out/boundary-write-probe', 'xb') as f: f.write(b'engineering boundary probe')\n"
             "os.unlink('/out/boundary-write-probe'); r['output_writable'] = True\n"
             "r['thread_environment'] = {k: os.environ.get(k) for k in "
             "('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS')}\n"
             "import sys, numpy; r['python'] = sys.version.split()[0]; r['python_major_minor'] = list(sys.version_info[:2]); "
             "r['numpy'] = numpy.__version__\n"
             "print(json.dumps(r))\n")
    res = run(docker_base(stage, model, out, image) + ["python3", "-I", "-c", probe], capture_output=True, text=True)
    if res.returncode:
        return {"all_ok": False, "probe_exit_code": res.returncode, "probe_stderr": res.stderr}
    checks = json.loads(res.stdout.strip().splitlines()[-1])
    checks["all_ok"] = boundary_ok(checks)
    return checks


def heartbeat(stop, name, log, t0):
    while not stop.wait(HEARTBEAT):
        st = subprocess.run(["docker", "stats", "--no-stream", "--format", "{{json .}}", name],
                            capture_output=True, text=True).stdout.strip()
        line = json.dumps({"utc": now(), "elapsed_s": round(time.time() - t0), "state": "RUNNING",
                           "docker_stats": json.loads(st) if st else None})
        print("HEARTBEAT", line, flush=True)
        with open(log, "a") as f:
            f.write(line + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["synthetic", "target"], required=True)
    ap.add_argument("--prepared", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--procs", type=worker_count, default=4)
    a = ap.parse_args()
    if a.mode == "target":
        raise SystemExit("refusing: target mode needs an adopted, independently reviewed registration that pins "
                         "this launcher, the image digest and the merged custody commitment; none exists yet")
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    # The former out/stage placement created writable aliases under /out/stage.
    # Keep the entire staging tree in a separate unique sibling directory.
    stage = Path(tempfile.mkdtemp(prefix=out.name + ".stage-", dir=out.parent)) / "bundle"
    receipt = {"schema": "p35-launch-receipt-v1", "mode": a.mode, "started_utc": now(),
               "git_head": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True,
                                          text=True).stdout.strip(),
               "launcher_sha256": sha(__file__), "pipeline_sha256": sha(PIPE),
               "reference_sha256": sha(PIPE.parent / "p35_reference.py"),
               "model_sha256": sha(a.model), "docker_flags": DOCKER_FLAGS, "procs": a.procs, "retries": 0}
    r = run([sys.executable, "-I", PIPE, "stage", "--source-root", ROOT, "--prepared", a.prepared,
             "--model", a.model, "--out", stage])
    if r.returncode:
        raise SystemExit("staging refused; nothing run")
    receipt["staging_receipt_sha256"] = sha(stage / "STAGING_RECEIPT.json")
    receipt["staging_directory"] = str(stage)
    receipt["inputs_sha256"] = sha(stage / "inputs/challenges.json")
    receipt["image"] = resolve_image(a.image)
    image_id = receipt["image"]["id"]
    receipt["boundary_checks"] = boundary_checks(stage, a.model, out, image_id)
    print("BOUNDARY", json.dumps(receipt["boundary_checks"]), flush=True)
    if not receipt["boundary_checks"]["all_ok"]:
        (out / "LAUNCH_RECEIPT.json").write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
        raise SystemExit("boundary checks failed; solver not started")
    name = f"p35-{a.mode}-{os.getpid()}"
    cmd = docker_base(stage, a.model, out, image_id)
    cmd[3:3] = ["--name", name]
    cmd += ["python3", "-B", "-I", "/m/audit/run_bounded_agg.py", "--manifest", "/in/resources.json",
            "--log", "/out/resources.json", "--", "python3", "-I", "/w/audit/p33/solver/run_frozen.py",
            "/in/challenges.json", "/out/run", "--lm6", "/model/lm6.bin", "--procs", str(a.procs)]
    receipt["solver_command"] = cmd
    t0 = time.time()
    receipt["solver_started_utc"] = now()
    stop = threading.Event()
    hb = threading.Thread(target=heartbeat, args=(stop, name, out / "heartbeat.jsonl", t0), daemon=True)
    hb.start()
    res = run(cmd)
    stop.set()
    receipt.update(solver_exit_code=res.returncode, solver_finished_utc=now(), solver_wall_s=round(time.time() - t0, 1))
    # Retain public staging evidence after execution, preserving empty /out
    # during the boundary probe and keeping staging outside its writable mount.
    shutil.copyfile(stage / "STAGING_RECEIPT.json", out / "STAGING_RECEIPT.json")
    shutil.copyfile(stage / "inputs/resources.json", out / "REGISTERED_RESOURCES.json")
    shutil.copyfile(stage / "inputs/challenges.json", out / "challenges.json")
    if res.returncode == 0:
        v = run([sys.executable, "-I", PIPE, "verify", "--inputs", stage / "inputs/challenges.json",
                 "--outputs", out / "run", "--calibration", stage / "source/audit/p33/solver/CAL.json",
                 "--report", out / "verified.json"])
        receipt["verify_exit_code"] = v.returncode
    receipt["outputs"] = {str(p.relative_to(out)): sha(p) for p in sorted(out.rglob("*"))
                          if p.is_file() and "stage" not in p.relative_to(out).parts}
    receipt["status"] = "COMPLETE" if res.returncode == 0 and receipt.get("verify_exit_code") == 0 else "INCOMPLETE"
    (out / "LAUNCH_RECEIPT.json").write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
    print("STATUS", receipt["status"], flush=True)
    if receipt["status"] != "COMPLETE":
        sys.exit(1)


if __name__ == "__main__":
    main()
