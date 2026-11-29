# R124 Amendment 1 (Claude Code, 29 Nov 2026): re-run Phase 1 after an external stop; launch long jobs with a background limit above their budget

Applied under Tyler's standing instruction ("Please always go with recommended so you are not waiting on me"), as the
recommended handling of an INCOMPLETE run.

**What happened.** Phase 1 run 1 was stopped at about 1,800 s by the session tool's background-command limit. That
limit is outside `audit/run_bounded_agg.py`, and the registered budget was 4,500 s wall. The run produced no output
(`calib/run1_INCOMPLETE/INCOMPLETE.md`).

**Change: none to the design.**
- Phase 1 runs again with identical code (`SOURCE.sha256` unchanged), seeds, items and budget.
- Long jobs (Phase 1 and arm F) are launched with a background limit of 7,200 s, which is above their 4,500 s budgets.
  The registered budget then governs, as intended.

**Why this is safe.** No partial output existed, so nothing from run 1 can inform run 2. The re-run is deterministic
given the seeds. A budget overrun in run 2 would itself be a stop condition.
