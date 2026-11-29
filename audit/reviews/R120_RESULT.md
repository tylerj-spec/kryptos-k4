# R120: L208, S120 development (P13 Phases 0–1): NO_DEV_PASS (synthetic)

Affected ledger IDs: L208

Validation:
- **Order of commits:**
  - pre-registration 4cfcc5a, pushed alone;
  - source 2c93013;
  - Phase 0 tables;
  - Phase 1 outputs frozen in 4d32939;
  - then the result note.
- **Phase 0 provenance.** All 14 R59 "train" books matched their pinned sha256 values. The table hashes are in
  `r120/data/CORPUS_MANIFEST.json`.
- **Resources.** Every job is COMPLETE under `audit/run_bounded_agg.py`, with zero retries.
- **No K4 input.**
- **CI.** `r120-dev.yml` checks the hashes, recomputes the selection from the frozen results, and re-solves the first
  plants under V1 and C2.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. It starts audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext was generated. The figure is still R111's primary candidate, 1/24.
2. **Capability, on dev texts only:**
   - S105: 15/40 exact and 33/40 at ≥ 90 unmasked; 6/40 at ≥ 90 respelled.
   - The best eligible new configuration, C2: 17/40, 31/40 and 4/40.
3. **Coverage:** none.

## Summary
The bounded changes P13 allowed do not meet the development targets:
- a documented-provenance quadgram table;
- a class-folded mixture;
- stage-3 breadth against stage-4 restarts at equal cost;
- a polish step.

The validation round R121 and the threshold calibration are therefore not run.

The main lesson is that **respelled text defeats English letter scoring itself**. The wrong outputs score a median
46.8 points above the true respelled text. A 4-class letter fold does not change that.

## Points for the auditor
1. **Development data.** The selection used development texts that are seen texts. The two extra configurations,
   C5 and C6, were disclosed in a file written before they ran. That file was committed with their results, not
   pushed ahead of them.
2. **Weakness of the documented table.** The C0 shortfall (28 against 33 at ≥ 90) may come from add-0.01 smoothing
   on 8 million letters. Smoothing is not among the allowed changes, so it was not explored.
3. **Paired comparisons are small.** There are 40 plants per form. The exact-recovery difference between C2 and V1
   is 4 against 2 discordant plants, which is not significant.
