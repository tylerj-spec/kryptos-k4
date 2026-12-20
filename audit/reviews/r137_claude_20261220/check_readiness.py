#!/usr/bin/env python3
"""Independent read-only check of the r137 readiness core (Claude, 20 Dec 2026).

Run from the repository root:  python3 -I audit/reviews/r137_claude_20261220/check_readiness.py

Reads only committed Git records. It opens no K4 ciphertext, candidate, private custody, placement or clue file:
the target path named in SOURCE_MANIFEST.json is never read.
"""
import hashlib
import json
import re
import subprocess
import sys

CORE = "audit/p35/adoption_package_draft_20261219/CORE_r137.json"
EXPECTED_CORE = "1e20e90b5536d719a0970740e39a7bcb33d4da16725919cde4e3a03cb729d0b8"
R136_RESOURCES = "r136/attempt_1_incomplete/p35-production-preflight/solver_output/resources.json"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    ok = True

    def check(cond, msg):
        nonlocal ok
        ok &= bool(cond)
        print(("PASS " if cond else "FAIL ") + msg)

    core = json.loads(open(CORE, "rb").read())
    # Canonical encoding written independently of p35_pipeline.encode: sorted keys, indent 2, trailing newline.
    raw = (json.dumps(core, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    check(sha(raw) == EXPECTED_CORE, f"readiness core digest {sha(raw)[:8]} equals the approval digest")
    check(core["round"] == "r137" and core["state"] == "ADOPTED" and core["authority"] == "D-8", "round/state/authority")

    refs = [core[k] for k in ("registration", "source_manifest", "gate_docket", "qa", "reader_roster")]
    refs += [core["runtime"][k] for k in ("fault_probe_evidence", "image_materialization_evidence", "smoke_evidence")]
    for r in refs:
        at_commit = sha(git("show", f"{r['commit']}:{r['path']}"))
        on_main = sha(git("show", f"origin/main:{r['path']}"))
        anc = subprocess.run(["git", "merge-base", "--is-ancestor", r["commit"], "origin/main"]).returncode == 0
        check(at_commit == on_main == r["sha256"] and anc, f"reference {r['path']}")

    proto = {}
    for line in git("show", "origin/main:audit/p33/PROTOCOL.sha256").decode().splitlines():
        if line.strip():
            h, name = line.split(maxsplit=1)
            proto[name.lstrip("*").strip()] = h
    manifest = json.loads(git("show", "origin/main:audit/p35/adoption_20261219/SOURCE_MANIFEST.json"))
    solver = manifest["solver_files"]
    check(len(proto) == 21 and set(solver) == set(proto) | {"audit/p33/PROTOCOL.sha256"},
          "22 solver pins = 21 frozen protocol entries + PROTOCOL.sha256")
    check(all(proto.get(p, h) == h and sha(git("show", f"origin/main:{p}")) == h for p, h in solver.items()),
          "every solver pin matches PROTOCOL.sha256 and current main")
    check(solver["audit/p33/PROTOCOL.sha256"].startswith("800da488"), "PROTOCOL.sha256 is the frozen 800da488 file")
    check(all(sha(git("show", f"origin/main:{p}")) == h for p, h in manifest["adapter_files"].items()),
          f"all {len(manifest['adapter_files'])} adapter pins match current main")

    adm = git("show", "origin/main:audit/p35/adoption_20261219/admission.py").decode()
    check('SOLVE_BUDGET = {"max_wall_seconds": 16200, "max_cpu_seconds": 64800, "max_ram_mb": 12288}' in adm,
          "admission binds the A7 solve budget")
    wf = git("show", "origin/main:.github/workflows/p35-production.yml").decode()
    check("timeout-minutes: 330" in wf, "production job ceiling 330 min (< 360 min GitHub maximum)")
    post = git("show", "origin/main:audit/p35/adoption_20261219/postfreeze.py").decode()
    check("sum(times.values()) <= 300" in post, "verification enforces the 300 CPU-s per-input cap")

    a = re.sub(r"r13[67]", "rX", git("show", "origin/main:r136/PREREGISTRATION.md").decode())
    b = re.sub(r"r13[67]", "rX", git("show", "origin/main:r137/PREREGISTRATION.md").decode())
    for section in ("## 1.", "## 2.", "## 3."):
        sa, sb = a.find(section), b.find(section)
        ea, eb = a.find("\n## ", sa + 1), b.find("\n## ", sb + 1)
        check(sa >= 0 and a[sa:ea] == b[sb:eb], f"preregistration section {section} identical to r136")

    res = json.loads(git("show", f"origin/main:{R136_RESOURCES}"))
    cores = res["cpu_seconds"] / res["wall_seconds"]
    worst = 201 * 300 / cores + 300 / (cores / 4)
    print(f"INFO r136 parallel use {cores:.3f} of 4 CPUs; worst interpretable solve ~{worst:,.0f} s wall of 16,200")
    check(worst < 16200, "a run whose every input is at the 300 CPU-s cap still fits the wall budget at r136 efficiency")
    print("ALL PASS" if ok else "FAILURES PRESENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
