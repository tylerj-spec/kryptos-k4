# R124 Phase 1, run 1: INCOMPLETE (stopped by the session tool, not by the registered budget)

- **Started:** 29 Nov 2026, 14:47 UTC, under `audit/run_bounded_agg.py` with `r124/budgets/CALIB_BUDGET.json` (4,500 s
  wall).
- **Stopped:** at about 1,800 s, by the Claude Code session's background-command time limit, which defaults to
  1,800,000 ms. That limit sits outside the registered runner. The bounded runner was killed with it, before it could
  write its resource log.
- **Outputs:** none. `calib/CALIBRATION.json` was never written: `calib124.py` writes only after every item is solved.
  The console log is empty (this directory).
- **Nothing was read.** No partial result exists, so none could inform the re-run.

Re-run under `r124/AMENDMENT_1.md`.
