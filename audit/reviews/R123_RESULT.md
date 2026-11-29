# R123: L211, a two-table portfolio for S105's search, development phase on fresh plants (P15): DEV_PASS (synthetic)

Affected ledger IDs: L211

Validation:
- **Order of commits:**
  - pre-registration 0b2bf5c, pushed alone;
  - source 312fb6c;
  - development run, selection and frozen output hashes 033b580;
  - then the result note.
- **Freshness.**
  - No new window shares a 20-letter run with R120's 80 plants. CI checks this, and it was checked again
    independently.
  - No window contains a clue word.
  - No window was rejected.
- **Judge table.** The D4 judge table is byte-identical to R122's D4 table: sha256 a109fdb6…, recorded in both
  `r122/dev/RESULTS_D4.json` and `r123/dev/RESULTS.json`.
- **Selection recomputed.** A script written separately from `select123.py` gives the same table: A 17/34/2, B 9/25/26,
  P1 17/35/25, P2 10/28/26 (U exact / U ≥ 90 / G ≥ 90).
- **Resources.** One job, COMPLETE under `audit/run_bounded_agg.py`, with zero retries.
- **No K4 input.**
- **CI.** `r123-dev.yml`:
  - checks the hashes;
  - recomputes the selection;
  - rebuilds the 80 plants and checks freshness;
  - re-solves 4 plants with both searches and compares them with the frozen rows.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext was generated. The figure is still R111's primary candidate, 1/24.
2. **Capability, on fresh development windows of seen texts, with the cell supplied:**
   - S105: 17/40 exact and 34/40 at ≥ 90 unmasked; 2/40 at ≥ 90 respelled.
   - S123 (P1): 17/40, 35/40 and **25/40**, at twice S105's cost.
3. **Coverage:** none.

## Points for the auditor
1. **Design history.** The portfolio, the judge and the D4 table were designed after R122's results on R120's plants
   were seen. R123's plants were drawn fresh and solved only after the pre-registration and source were pushed. No
   configuration was added.
2. **Seen texts.** The fresh windows come from the same two development texts used in R120–R122. Acceptance on unseen
   books, with new masks, is R124's job.
3. **Cell supplied.** These plants test recovery with the cipher's cell given. A blind run searches 20 cells and needs
   an acceptance threshold, which R124 must calibrate on development data before any acceptance book is solved.
4. **R122's diagnosis does not fully replicate.** On these plants, search B's unmasked misses are mostly scoring misses,
   not stage-3 misses. This affects R122's descriptive suggestion ("the loss moved to the search"), not the verdict of
   either round.
5. **Judge errors.** On 4 plants, the judge picked the worse of a ≥ 90 answer and a < 90 answer. With a perfect pick the
   portfolio would recover 37 unmasked and 27 respelled plants.
6. **Cost.** Each cell costs about twice S105's search: roughly 14 s CPU per plant in this run, against about 7 s for
   S105.
