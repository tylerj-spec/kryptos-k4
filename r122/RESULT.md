# R122 result (Claude Code, 29 Nov 2026): NO_DEV_PASS. A spelling-aware table fixes the scoring of respelled text, but costs unmasked recovery in the search

**Type:** synthetic solver development (P14, Phases 0–1). It comes from the 29 Nov review ("In parallel, Claude can
investigate a new spelling-aware language model using genuinely separate training and acceptance texts"), under Tyler's
standing instruction. No K4 input. **Independent review: NONE** (audit group C4).

## Plaintext scorecard
1. **Actual K4 agreement:** no K4 plaintext was generated. The current figure is still **R111's 1/24** for the
   pre-selected candidate.
2. **Solver capability,** on **development texts** (seen text, not acceptance), 40 plants per form:
   - S105 (V1) recovers 15/40 exactly and 33/40 at ≥ 90/97 unmasked, but only 6/40 at ≥ 90 under R118's respelling G.
   - The spelling-aware table alone (D1) recovers **20/40 at ≥ 90 under G**. Unmasked, it falls to 24/40 at ≥ 90 and
     7/40 exact.
   - The only eligible configuration (D2) recovers 18/40 exact and 31/40 at ≥ 90 unmasked, but 5/40 under G.
3. **Coverage gained:** none. This is solver work.

## In plain words
**The problem.** R118 and R120 showed that S105 fails on respelled English, such as K for C, V for W and IJ for Y. Its
English letter statistics prefer wrong decryptions to the true respelled text.

**What was tried.** A quadgram table (QV) trained on the same 14 books, but respelled. Each of 24 blocks of the text
was respelled by its own random combination of 15 elementary spelling operations. The exact combination used by the
test mask G was never used in training, and one of G's rules (SH → SJ) was left out of the library altogether.

**What happened:**
- **The new table fixes the scoring problem for respelled text.**
  - Under S105's table, 31 of the 34 respelled misses were scoring failures: the solver's wrong answer scored at least
    as well as the truth.
  - Under QV, only 4 of the 20 misses were.
  - G recovery at ≥ 90 rose from 6/40 to 20/40. QV recovered 15 plants S105 missed, and S105 recovered 1 that QV
    missed (two-sided sign test p = 0.0005, on development plants).
- **The new table costs unmasked recovery, mostly in the search.**
  - Unmasked recovery at ≥ 90 fell from 33/40 to 24/40 (1 against 10 discordant plants), and exact recovery fell from
    15 to 7.
  - 10 of D1's 16 unmasked misses are search failures, not scoring failures: the truth scores higher than what the
    solver returned. Most are lost at stage 3, the short anneal that cuts 200 candidates to 10.
- **Mixing the two tables does not give both.**
  - Log-linear weights 0.5 and 0.75 (D2, D3) and an equal probability-space mixture (D4) trade one form against the
    other.
  - None reaches both G ≥ 90 ≥ 20 and U ≥ 90 ≥ 31.

**Verdict: NO_DEV_PASS.**
- The registered selection picks D2, the only configuration that keeps unmasked recovery within 5 points of S105.
- D2 meets the unmasked targets: U ≥ 90 31/40, and U exact 18/40 against the 13 needed.
- It misses the respelling target: G ≥ 90 5/40, against the 20 needed.
- As registered, P14 stops at Phase 1, and the validation round R123 is **not run**.

## Results (`dev/RESULTS_*.json`, `dev/SELECTION.json`; hashes in `dev/OUTPUTS.sha256`)
All configurations solved the same 80 plants as R120 (40 windows × U and G), with the same cipher parameters and
per-plant solver seeds. The solver was S120 with K3 × R4 = 10 × 6 and no polish; only the table changed. Witnesses: 0
failures in every configuration.

| ID | Table | U exact | U ≥ 90 | G ≥ 90 | G exact | Dev score | Eligible (U ≥ 90 ≥ 31) |
|---|---|---|---|---|---|---|---|
| **V1** (S105; R120's run re-used) | inherited | 15 | 33 | 6 | 0 | 21 | — |
| D1 | QV | 7 | 24 | **20** | 6 | 27 | no |
| **D2** | M(0.5) | **18** | 31 | 5 | 0 | **23** | yes, **selected** |
| D3 | M(0.75) | 12 | 30 | 17 | 3 | 29 | no |
| D4 (disclosed extra) | ½ QP + ½ QV in probability | 11 | 28 | 18 | 3 | 29 | no |

Here M(w) = round((1 − w)·QP + w·QV), in log space. QP is R120's plain table from the same 14 books.

**Dev targets for the selected configuration (D2):**

| Target | Bar | D2 | Met |
|---|---|---|---|
| G ≥ 90 | ≥ 20/40 | 5 | **no** |
| U ≥ 90 | ≥ 31/40 | 31 | yes |
| U exact | ≥ 13/40 | 18 | yes |

### Descriptive diagnostics (computed after selection; they select nothing)
**Where the misses come from.** A miss is *scorer-limited* if the returned output scores at least as well as the truth
under that configuration's table, and *search-limited* if the truth scores higher.

| ID | U misses (scorer / search) | G misses (scorer / search) | G median letters correct |
|---|---|---|---|
| V1 | 7 (4 / 3) | 34 (**31** / 3) | 82.5 |
| D1 | 16 (6 / **10**) | 20 (4 / 16) | 90.5 |
| D2 | 9 (2 / 7) | 35 (29 / 6) | 82.5 |
| D3 | 10 (1 / 9) | 23 (14 / 9) | 85.5 |
| D4 | 12 (2 / 10) | 22 (10 / 12) | 89.0 |

**Losses by stage:**
- D1, U: stage 3 8, scorer 5, annealer 2, stage 2 1. D1, G: stage 3 11, scorer 4, annealer 4, stage 2 1.
- V1 lost 1 unmasked plant at stage 3.

**Paired against V1** (plants solved by one configuration only):

| ID | U exact | U ≥ 90 | G ≥ 90 |
|---|---|---|---|
| D1 | 2 vs 10 | 1 vs 10 | **15 vs 1** |
| D2 | 4 vs 1 | 1 vs 3 | 3 vs 4 |
| D3 | 3 vs 6 | 2 vs 5 | 12 vs 1 |
| D4 | 2 vs 6 | 1 vs 6 | 13 vs 1 |

**Upper bound for a portfolio (not a result).** Suppose both V1 and D1 were run, at twice the cost, and the better
output were somehow picked every time. Then 34/40 unmasked and 21/40 respelled plants would be recovered at ≥ 90, which
would meet every target. No rule for picking the output was tried, and these 80 plants have now been used by twelve
configurations across R120 and R122.

**Runs.**
- Every job is COMPLETE under `audit/run_bounded_agg.py`, with zero retries.
- Phase 0 built QV (2,030,864 tokens, 7,866,391 letters).
- Each configuration took about 200–225 s wall and 590–700 s CPU over 3 workers, with a peak near 950 MB.

**Commits:**
- pre-registration 24a3456;
- source 87c0481;
- Phase 0 table 9659d79;
- D4 specification and runner 021e2ea, pushed before D4 ran;
- D1–D3 results 547be66, committed before D4 ran;
- D4, selection and frozen hashes 413399b.

**Disclosure.**
- D4 was chosen after D1–D3 had been seen. Its specification and runner were pushed first, as the pre-registration
  requires (`dev/D4_SPEC.md`).
- D4 runs from a new file (`dev122_d4.py`). The registered source files are unchanged.

## What this means
**For the solver:**
- The spelling-aware table answers R120's question. The scoring failure on respelled text can be fixed by training on
  respelled text. Here that held for a combination of operations the training never used as a whole, on development
  text.
- The cost has moved to the search. A table averaged over many spellings is flatter, and S105's short stage-3 anneal
  loses true candidates under it.
- So the next solver step is a search change for QV-type tables, not another table. Examples are a longer stage 3, or
  a two-table portfolio with a registered pick rule. It would have to be developed on **fresh development plants**,
  and then validated on R123's acceptance books.

**For K4.** Nothing changes:
- R111's NO_SIGNAL stays solver-limited;
- R118's qualifier still stands: respelled plaintext is not covered by any blind K4 run.

**For the queue:** P14 closes at Phase 1. A follow-up (the search change) is proposed as P15 in
`audit/ROLLING_QUEUE.md`.
