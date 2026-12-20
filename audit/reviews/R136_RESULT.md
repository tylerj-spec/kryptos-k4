# R136 result note: INCOMPLETE (aggregate CPU budget); no output, no inference

Affected ledger IDs: none yet. An INCOMPLETE run with no output is not a result (registration §3). The row comes with the
next attempt's outcome and cites this run.
Validation: the solver monitor's own log `r136/attempt_1_incomplete/p35-production-preflight/solver_output/resources.json`
shows status INCOMPLETE, 21,600.34 CPU-s against a 21,600 cap, 5,555.953 s wall and exit −9. Every transported file
matches `TRANSPORT_SHA256SUMS`, and `LAUNCH_RECEIPT.json` agrees.
Independent review: NONE. This note only reports a resource stop; nothing about K4 was evaluated.

See `r136/RESULT.md` for details and the proposed next attempt.
