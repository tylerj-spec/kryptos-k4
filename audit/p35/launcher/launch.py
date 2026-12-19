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
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIPE = ROOT / "audit/p35/draft_implementation/p35_pipeline.py"
HEARTBEAT = 300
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


def docker_base(stage, model, out, image):
    uid = f"{os.getuid()}:{os.getgid()}"
    return ["docker", "run", "--rm", *DOCKER_FLAGS, "--user", uid,
            "-v", f"{stage}/source:/w:ro", "-v", f"{stage}/monitor:/m:ro", "-v", f"{stage}/inputs:/in:ro",
            "-v", f"{Path(model).resolve()}:/model/lm6.bin:ro", "-v", f"{out}:/out:rw", image]


def boundary_checks(stage, model, out, image):
    """Prove the boundaries the registration relies on, in the same image with the same flags."""
    probe = ("import json, socket, os\n"
             "r = {}\n"
             "try:\n socket.create_connection(('140.82.112.3', 443), timeout=3); r['network'] = 'OPEN'\n"
             "except OSError as e:\n r['network'] = 'BLOCKED: ' + type(e).__name__\n"
             "for p in ('/w/probe', '/in/probe', '/model/probe', '/probe'):\n"
             " try:\n  open(p, 'w').write('x'); r[p] = 'WRITABLE'\n"
             " except OSError as e:\n  r[p] = 'READ-ONLY: ' + type(e).__name__\n"
             "r['uid'] = os.getuid()\n"
             "r['visible_top'] = sorted(os.listdir('/w'))\n"
             "import sys, numpy; r['python'] = sys.version.split()[0]; r['numpy'] = numpy.__version__\n"
             "print(json.dumps(r))\n")
    res = run(docker_base(stage, model, out, image) + ["python3", "-I", "-c", probe], capture_output=True, text=True)
    checks = json.loads(res.stdout.strip().splitlines()[-1])
    ok = (checks["network"].startswith("BLOCKED") and checks["uid"] != 0
          and all(checks[p].startswith("READ-ONLY") for p in ("/w/probe", "/in/probe", "/model/probe", "/probe"))
          and checks["visible_top"] == [".github", "audit", "k4kit", "r118", "r59"])
    checks["all_ok"] = ok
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
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    if a.mode == "target":
        raise SystemExit("refusing: target mode needs an adopted, independently reviewed registration that pins "
                         "this launcher, the image digest and the merged custody commitment; none exists yet")
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    stage = out / "stage"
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
    receipt["inputs_sha256"] = sha(stage / "inputs/challenges.json")
    insp = run(["docker", "image", "inspect", a.image], capture_output=True, text=True)
    info = json.loads(insp.stdout)[0]
    receipt["image"] = {"ref": a.image, "id": info["Id"], "repo_digests": info.get("RepoDigests", [])}
    base = run(["docker", "image", "inspect", "python:3.11-slim-bookworm", "--format", "{{json .RepoDigests}}"],
               capture_output=True, text=True)
    receipt["base_image_repo_digests"] = json.loads(base.stdout or "[]") if base.returncode == 0 else None
    receipt["boundary_checks"] = boundary_checks(stage, a.model, out, a.image)
    print("BOUNDARY", json.dumps(receipt["boundary_checks"]), flush=True)
    if not receipt["boundary_checks"]["all_ok"]:
        (out / "LAUNCH_RECEIPT.json").write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
        raise SystemExit("boundary checks failed; solver not started")
    name = f"p35-{a.mode}-{os.getpid()}"
    cmd = docker_base(stage, a.model, out, a.image)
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
