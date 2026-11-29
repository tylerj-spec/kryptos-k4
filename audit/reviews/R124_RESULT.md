# R124: L212, validation of S123 on three never-used books, with four masks and a calibrated blind 20-cell arm (P16): VALIDATED (synthetic)

Affected ledger IDs: L212

Validation:
- **Order of commits:**
  - pre-registration 586fa8a, pushed alone;
  - source a2091d0;
  - Phase 0 books a7f5c03;
  - Phase 1 run 1 INCOMPLETE and Amendment 1 238c4be;
  - calibration frozen 76e4179, **before any acceptance book was solved**;
  - Phase 2 frozen 203827d;
  - then the evaluation and the result.
- **Books.** Their titles appear nowhere else in the repository (R122 Erratum 1). They match their pinned sha256 values,
  which CI checks.
- **Recomputation.** A script written separately from `evaluate124.py` recomputed every count, pick and pairing from
  the raw rows. It confirmed:
  - the D4 picks;
  - each arm-F acceptance against θ;
  - 0 witness failures.
- **Resources.** Every job is COMPLETE within its registered budget, with zero retries. Phase 1 run 1 was stopped by
  the session tool and wrote nothing. It is recorded in `calib/run1_INCOMPLETE/`, with Amendment 1.
- **No K4 input.**
- **CI.** `r124-validation.yml`:
  - checks the hashes and the books;
  - rebuilds every item and checks the calibration plants' freshness;
  - recomputes θ and the evaluation;
  - re-solves 4 arm-C plants and compares them with the frozen rows.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext was generated. The figure is still R111's primary candidate, 1/24.
2. **Capability, cell supplied, 60 plants per mask, unseen books, ≥ 90/97:**

   | Solver | U | G | H | J |
   |---|---|---|---|---|
   | S105 | 56 | 9 | 12 | 9 |
   | S123 | 57 | 36 | 32 | 29 |

   In the blind 20-cell search, the true cell was on top 12/12. All 9 recovered plants were accepted, and 0 of 12 nulls.
3. **Coverage:** none. S123 is qualified for the blind K4 round R125.

## Points for the auditor
1. **Design lineage.** S123, its judge and the D4 table were designed on development text (R120–R123), and validated
   here on unseen books.
   - G is R118's mask, so it is no longer a new mask for the design.
   - H was chosen at registration among three candidate subsets, by a solver-free severity measure on development text.
     It is not a QV training subset.
   - J includes an operation outside the library.
2. **Costs the bars do not show.**
   - Unmasked exact and ≥ 95 recovery are slightly lower for S123 than for S105: 26 against 27, and 38 against 43.
   - The judge made 19 errors across the 90 line, one of them unmasked.
3. **Threshold margin, and the size of arm F.** θ came from 10 recovered development plants and 12 nulls. In arm F, the
   nulls' best score was 30 points below θ. Arm F is small (12 plants and 12 nulls). A K4 run should carry its own
   nulls (R125).
4. **Mask J did not fail.** It was expected to fail and recovers 29/60. The respellings tested are systematic word-level
   ones. Irregular spelling is untested.
5. **Supplied-cell scope.** Arm C supplies the cell. Arm F does not, but it is small.
6. **Dependency.** The scope of S123 inherits S105's open dependency on the batch-B audit of R105. R114 measured S105
   without relying on R105's GO, and R124 does the same for S123.
