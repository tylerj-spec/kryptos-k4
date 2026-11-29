# R126: L214, re-registered blind K4 run of S123: GATE NO-GO (5/8); K4 not run; the S123 K4 line ends pending review

Affected ledger IDs: L214 (and L213, context)

Validation:
- **Order of commits:**
  - pre-registration 52a5f30, pushed alone after Tyler's "Yes start it";
  - source f6736a3;
  - gate run, then the gate freeze and the NO-GO manifest 47d8481.
- **No K4 input.** No target was run, and `r126/k4/` does not exist.
- **Resources.** The gate job was COMPLETE under `audit/run_bounded_agg.py`: 1,126 s, within its 2,700 s budget, with
  zero retries.
- **CI.** `r126-gate.yml`:
  - checks the hashes;
  - rebuilds the 12 gate items and their freshness;
  - recomputes the recovered set, the checks and the NO-GO;
  - confirms that no K4 output exists.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C5.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext was generated. The figure is still R111's primary candidate, 1/24.
2. **Capability:**
   - This gate: the true cell was on top 8/8, T ≥ θ 7/8, and ≥ 90 recovery 5/8.
   - Pooled over all of S123's blind sets: true cell on top 34/34, detection 31/34, full recovery 24/34.
3. **Coverage:** none.

## For the reviewer
1. **Pre-commitment.** It ends the S123 K4 line here. Nothing has been started.
2. **The gate design error, which is mine.** Both K4 gates tested full recovery at bars whose pass probability, at
   S123's pooled 71% rate, was about 0.50 (R125) and 0.57 (R126). R126 was described as having "R111's power" without
   that calculation being done.
3. **The options** are in `r126/RESULT.md`:
   - a detection gate;
   - a recovery bar fixed at a stated pass probability;
   - leaving the line closed.

   Each would be a new registration, after review.
