# R136 (P35-exploratory) result: INCOMPLETE. The solve hit its CPU budget; there is no output and no inference.

Recorded 20 Dec 2026 by Claude (Opus 5.5) for Tyler McGovern.

## What happened
- Readiness was adopted and approved by Tyler (core `666b7044…`, 19 Dec 19:37 CST). The live admission passed.
- Prepare was COMPLETE: one placement seed was drawn. The private custody was saved to Tyler's computer folder and read
  back exactly.
- Preflight was COMPLETE (13.2 s). The sole solver container started in Actions run 50566202882, on attempt tag
  `p35-frozen-p33-exploratory-v1-attempt-1`.
- **The solve was stopped by the registered aggregate CPU budget:** 21,600.3 CPU-s used against a cap of 21,600 CPU-s.
  - Wall time was 5,556 s of 7,200 s.
  - Peak memory was 6,345 MB of 12,288 MB.
  - The process exited with code −9 and status INCOMPLETE.

  The monitor killed the job before the solver wrote `features.jsonl` or `answers.json`. Only `resources.json` was
  retained.
- Cleanup succeeded, and no retry was made.

## What it means
**Label: INCOMPLETE (budget).** Per registration §3, everything is preserved and nothing is inferred about K4 or O3.
- No candidate, score, classifier label, reader judgement, custody reveal or clue comparison exists.
- The only fact learned is cost: this 201-input batch needs more than 21,600 aggregate CPU-s on the 4-vCPU runner. The
  synthetic dress rehearsal (run 50514041085) had needed 17,177. Amendment A5, which treated that rehearsal as
  confirming the budget, was wrong about the margin.
- The private placement stays unopened in Tyler's folder.

## Evidence
- `r136/attempt_1_incomplete/` holds the complete retained artifact of run 50566202882. It was copied byte for byte by
  the evidence-transport workflow (run 50574657616); `TRANSPORT_SHA256SUMS` is in the folder.
- `r136/phases/preflight/` holds the preflight phase receipt and its resource log.
- Key files:
  - `p35-production-preflight/LAUNCH_RECEIPT.json` (status INCOMPLETE)
  - `p35-production-preflight/solver_output/resources.json` (the CPU-budget kill)

## Next
Running again needs a new registered attempt with a CPU allowance that cannot cut off an interpretable run. The frozen
P33 per-case cap of 300 CPU-s already limits any valid run to 201 × 300 = 60,300 CPU-s. Proposed: r137, identical
science, with a fresh placement, fresh custody and the amended budget, reviewed and approved by Tyler before any
target access.

The ledger row will be added with r137's outcome, citing this attempt.
