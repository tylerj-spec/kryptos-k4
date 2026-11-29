# R122: L210, spelling-aware language model for S105, development phase (P14 Phases 0–1): NO_DEV_PASS (synthetic)

Affected ledger IDs: L210 (and L209, interpretation only, through `r121/audit/ERRATUM_1.md`)

Validation:
- **Order of commits:**
  - pre-registration 24a3456, pushed alone;
  - source 87c0481;
  - Phase 0 table 9659d79;
  - D4 specification and runner 021e2ea, pushed before D4 ran;
  - D1–D3 results 547be66;
  - D4 result, selection and frozen output hashes 413399b;
  - then the result note.
- **Phase 0 provenance.** QV comes from the 14 R59 train books, with the same pinned hashes as R120. The per-block
  operation subsets, token counts and the QV hash are in `r122/data/QV_MANIFEST.json`. No block's subset is empty
  or equal to G's {O1, …, O10}.
- **Resources.** Every job is COMPLETE under `audit/run_bounded_agg.py`, with zero retries.
- **No K4 input,** and no published letter, position or clue word. The dev windows exclude the clue words, as in R120.
- **CI.** `r122-dev.yml`:
  - checks the registration, source, table and output hashes;
  - recomputes the selection from the frozen results;
  - re-solves the first plants under D1 and D4 and compares them with the frozen rows.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext was generated. The figure is still R111's primary candidate, 1/24.
2. **Capability, on development texts only** (40 plants per form; U = unmasked, G = R118's respelling):
   - S105: 15/40 exact and 33/40 at ≥ 90 under U; 6/40 at ≥ 90 under G.
   - QV alone (D1): 7, 24 and **20/40**.
   - Selected D2: 18, 31 and 5/40.
3. **Coverage:** none.

## Summary
**The registered verdict is NO_DEV_PASS.** The selection rule allows only D2, which keeps unmasked recovery but not
the respelling gain.

**The descriptive finding is narrower than a pass, but clear:**
- Training on respelled text removes the scoring failure that R120 identified. Scorer-limited G misses fall from 31 to
  4, and G recovery at ≥ 90 rises from 6 to 20 (15 against 1 discordant plants).
- The loss moves to the search. Unmasked recovery drops from 33 to 24 (1 against 10). Most of the losses are at the
  short stage-3 anneal, where the truth scores higher than what the solver returned.

## Points for the auditor
1. **The extra configuration was chosen after seeing results.** D4 was chosen after D1–D3 were seen, on the same
   development plants. Its specification and runner were pushed first (`r122/dev/D4_SPEC.md`), as the
   pre-registration requires. It did not change the verdict.
2. **The development plants have been reused.** The same 80 plants have now been used by 12 configurations across
   R120 and R122. The proposed follow-up, P15, must use fresh development plants.
3. **The miss classification is descriptive.** Scorer-limited means the output scores at least as well as the truth,
   and search-limited means the truth scores higher. Both are computed after selection, under each configuration's own
   table. This differs from the pipeline's `lost_at` field, which records the first stage at which the true candidate
   left the shortlist.
4. **The held-out rule is not tested here.** SH → SJ was held out of the training library, and G uses it, so G is not
   fully in-library. A separate check of the held-out operation would be R123's mask J.
5. **The sign tests are exploratory.** The two-sided sign tests (p = 0.0005 for G, 0.012 for U) are on development
   data, after selection.
6. **R121 Erratum 1 is in the same PR.** It withdraws R121's suggestion to seed blind recovery with the 8
   crib-selected FEASIBLE vectors. No frozen R121 file changes.
