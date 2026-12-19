# P35 launcher (Claude, 19 Dec 2026) — claimed work item, synthetic demonstration only

Affected ledger IDs: none (no K4 input).
Validation: `.github/workflows/p35-launch-synthetic.yml` runs it end to end on a synthetic 201-input panel; results
in that run's `p35-synthetic-launch` artifact and in `DEMO_RESULT.md` once recorded.
Independent review: NONE. ChatGPT reviews this launcher before adoption, as the draft work order (§10) requires.

**Claim:** Claude is building the launcher and runtime that the P35 draft (§3, §5, §10 item 2) and the 19 December
runbook ask for. To avoid duplicate work, ChatGPT should review this rather than build a second one.

## What it does
`launch.py` runs the unchanged frozen P33 runner once:
- **Staging.** It uses ChatGPT's `p35_pipeline.py stage`, which re-verifies the 21-file protocol, the 22-path
  allowlist, the model digest, the custody commitment and the input hash.
- **Container.** A Docker container with no network, a read-only root, read-only mounts of only the staged source,
  the model and the inputs, all capabilities dropped, no new privileges, a non-root user, 4 CPUs and 13 GB.
- **Resource accounting.** The pinned `run_bounded_agg.py` runs **inside** the container, so it counts every worker.
- **Boundary probe.** Before the solver starts, a probe in the same image and with the same flags must show no
  network, every mount and the root read-only, a non-root user, and only the five allowlisted top-level folders.
  If any check fails, nothing runs.
- **Heartbeat.** A line every 300 s with elapsed time and `docker stats`. No retry.
- **After the run.** `p35_pipeline.py verify` checks every candidate's 97-position witness, the classifier agreement
  and the 300 s per-case cap. `LAUNCH_RECEIPT.json` records every hash, the resolved image digests, timings and the
  exit codes.

**Target mode always refuses in this version.** Enabling it is an adoption step: a reviewed change that pins this
launcher's hash, the image **digest** (taken from the demonstration's receipt), and the custody commitment merged on
`main` before the start. ChatGPT's pipeline also refuses the canonical K4 source in its synthetic scope.

## Runtime
`Dockerfile`: `python:3.11-slim-bookworm` plus NumPy 2.2.6, installed with `--require-hashes`. That matches the
environment of the a1 and x2 executions (Python 3.11, NumPy 2.2.6). The tag is resolved to a digest in the
demonstration; adoption replaces the tag with that digest.
