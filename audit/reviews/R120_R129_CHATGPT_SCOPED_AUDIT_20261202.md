# R120–R129 scoped independent audit — 2 December 2026

**Reviewer:** ChatGPT (GPT-6), different model from Claude Code experiment builder.
**Baseline:** merged PR #143, merge commit `0dfd8a93c3c5a5633e60fef0ec99502ac6ade75d`.
**Outcome:** **PARTIAL / COUNTS REPRODUCED; SCIENTIFIC CLOSEOUT NOT GRANTED.**
**Input boundary:** Evaluation-only. No new K4 candidate, optimizer run, key search or external submission. The published K4 letters were used solely to independently recount already-frozen R127/R129 candidate agreements, never to generate or rank candidates. This review must never be supplied to blind candidate generation.

## Summary

R129's primary result is correctly **INCONCLUSIVE**, not ABOVE_CHANCE or CHANCE by its registered bars. R127's primary 5/24 candidate is the same fixed candidate; the extra 300 shuffled inputs have 5 top-cell matches >=5/24, giving the registered add-one Monte Carlo p of 6/301 = 0.0199336. The best-of-20 diagnostic is 80/301 = 0.265781, and K4's language score ranks 242/331 among original and shuffled searches. Nothing in R120–R129 is a K4 solution. Closing additional null extensions is reasonable.

Independently recomputed the main saved per-case counts for R120, R122–R124, R127–R129, the numerical summaries for R128, and the declared outcomes of gates R125–R127. No discrepancy in the checked counts or selection rules. This audit **has not** independently rerun the stochastic search, reproduced R121's exact complete feasibility engine, checked the independent cryptanalytic equations for R128, or independently reproduced 97-character cipher witnesses for all retained candidates. Do not close audit batches C4–C6, promote exact claims as independently certified, or unblock R106 on this note.

## Recount method and results

### Synthetic solver development, R120/R122/R123

Read frozen `RESULTS_*.json` rows directly, count witness-marked successes at >=90/97 and exactly 97/97 separately by text form. Independently choose the two-search winner in R123 using the larger frozen D4 judge score, breaking ties to A, and compare every chosen text to the retained synthetic truth.

| Round | Independent check | Outcome |
|---|---|---|
| R120 | All 8 configurations × 80 dev rows; baseline 15/40 exact and 33/40 >=90 unmasked, 6/40 >=90 respelled; selected C2 17/40, 31/40, 4/40 | All saved summaries agree; NO_DEV_PASS supported |
| R122 | All 4 configurations × 80 rows; D1 7/40 exact and 24/40 >=90 unmasked, 20/40 >=90 respelled; selected D2 18/40, 31/40, 5/40 | All saved summaries agree; NO_DEV_PASS supported |
| R123 | 80 fresh development rows; independently reconstructed D4 picks: 35 A, 45 B; zero disagreement between selected output and saved letter counts/truth | S123: 17/40 exact and 35/40 >=90 unmasked; 7/40 exact and 25/40 >=90 respelled; DEV_PASS counts supported |

R120's extra C5/C6 specifications were written before those executions but committed with their results, not separately pushed. Preserve as exploratory development, not independently preregistered confirmatory tests. R122's D4 specification was separately pushed before execution. R123's samples were fresh windows but from previously used development books.

### R124 independent saved-result recount

- Recounted **240 held-out practice rows** (60 each U/G/H/J) from `r124/armc/RESULTS.json`. Recomputed pick from each pair's D4 score and compared selected plaintext with saved truth. **0 pick discrepancies; 0 letter-count discrepancies**.
- `S105/S123` >=90 results: U **56/57**, G **9/36**, H **12/32**, J **9/29**. Exact-recovery results for S123 U/G/H/J: **26/10/10/9**. All match the saved evaluation.
- Recounted `r124/armf/RESULTS.json`: **12 plants and 12 nulls**, true setting top in **12/12** plants, >=90 output in **9/12**, recovered-and-above-threshold **9/9**, **0/12** nulls accepted, **11/12** plants accepted, 0 recorded witness failures and 0 top-score mismatches.
- All five registered bars passed as reported. **Scope:** 12 nulls at acceptance are too few to establish a low population false-positive rate. With 0/12, the two-sided exact 95% upper bound is about 26.5%; this is a sample-size qualification, not a violation of the registered gate. Arm C supplied the true structural cell. The blind arm is only 12 plants.

### R125–R127 gates and target

- Checked frozen gate verdicts and recorded criteria: R125 **NO-GO** (both positives below 90/97); R126 **NO-GO** (5/8 positives recovered, bar 6); R127 **GO** (7/8 detected, 6/8 recovered, plus null criteria). The first two stopped before K4 contact. Later registration changed gate design after failures; these gates must not be narrated as one untouched test or as independently demonstrating high power. The changes and user authorization are disclosed.
- Independently recounted all **31 R127 items** from the frozen `k4/CANDIDATES.json` and the post-freeze published positions. The primary preselected K4 output: **5/24**. Among 30 matched nulls: **0 at >=5** (add-one 1/31). Secondary best over 20 cells: **7/30** nulls reach >=5 (8/31). The chosen top scores and saved K4 clue report agree; zero recorded witness failures.
- R127 language-score decision remains **NO_SIGNAL**, not a candidate, with `T(K4)=-472.2454` below the calibrated threshold (about -434.95).

### R128 route-layer aggregates

Independently recounted all 26 route records in `r128/eval/EVALUATION.json`:
- Part A, autokey then route: **1,572** cells inconsistent, **64** at DROP; **no** completely excluded route.
- Part B, route then Slidefair: **6,244** excluded cells; **2** completely excluded routes (`k25_first_inverse`, `k49_first_inverse`), **11** NO_POWER routes, 13 PARTIAL.
- All match the published summary. The original B-family null-max LEAD flag is vacuous because NO_POWER null routes produce a maximum of 768; no positive lead may be inferred.
- **Scope:** recounted aggregate records, not an independent rederivation or target replay of the two cipher checkers. The 11 NO_POWER routes must not be called excluded.

### R129 full 300-null recount

Read all six committed `r129/nulls/CHUNK_0.json` through `CHUNK_5.json` (50 records each), and the frozen R127 original, controls and official post-freeze observation definition. Independently performed the comparisons without importing `r129/evaluate129.py`.

- **300/300** records have 97-letter ciphertext permutations of the original letter multiset; no duplicate among 300 and no overlap with R127's 30 retained shuffled inputs or its original.
- Every record has 20 distinct structural cells, valid uppercase 97-letter retained plaintexts, a present top cell with maximal score, `T` equal to that top score, and 0 *reported* witness failures. No metadata, selection or length discrepancies.
- Independent distribution of **preselected top-cell known-position matches**: **0:59, 1:98, 2:71, 3:46, 4:21, 5:4, 6:1**. Exactly **5** reach R127's 5/24, so registered p = **(1+5)/(300+1)=0.0199336**, **INCONCLUSIVE**.
- **79/300** nulls have best-over-20 agreement >=5, so secondary add-one p = **80/301=0.265781**.
- **222/300** new nulls have language score >= K4; combined with the older **19/30**, total **241/330**, K4 rank **242/331**.
- All quantities agree with `r129/eval/EVALUATION.json`.

**Inference qualifications:** The observed null tail fraction 5/300 = 0.01667 is the ordinary unbiased sample proportion; the add-one p = 6/301 is a valid conservative rank-style Monte Carlo p under exchangeability, **not itself an unbiased estimator of the underlying tail probability**. The sentence in R129's prose calling the latter “the unbiased one” should not be repeated. The 300 new permutations more precisely estimate the conditional shuffle null for the **same fixed R127 candidate**; they are not 300 independent K4 validations. The p-value does not correct for earlier adaptive selections and many historical K4 tests. Shuffle nulls also cannot measure the likelihood of every alternative cipher mechanism.

**Evidence limit:** R129 retains plaintext and score for each of 20 outputs per null, but not all cipher key/witness metadata needed for independent re-encryption of all **6,000** saved outputs from artifacts alone. The saved worker marks zero failures, and CI re-solved one registered shuffle exactly. These are useful checks, not 6,000 independently verified witnesses.

## Decision and remaining audits

**Decision:** Preserve R129's registered **INCONCLUSIVE** label; close additional null extension of this same R127 lead. It provides no positive cipher-family evidence and does not advance K4 toward 24/24.

**Remaining substantive audits (not closed by this recount):**
1. **Critical dependency:** independently verify R102–R105, especially R105's objective, search assumptions, full 97-letter forward witness and gate; R106 stays blocked.
2. **C4:** independent algorithm and scoring review of R120–R124, including corpus/held-out provenance, key/primer witness retention, adaptive development history and gate calibrator.
3. **C5:** independent R127 full-pipeline source/freeze chronology review and R128 cipher-equation/reference independence; explicitly review R125/R126/R127 gate changes and their evidential scope.
4. **C6:** independent implementation of R129 shuffle generation/seed reproducibility and the 20-cell solver witness, source/manifest hashes and publication chronology. Primary saved-output arithmetic is independently recounted here.
5. **R121:** separately rederive the finite complete feasibility proof; do not interpret eight crib-consistent settings as positive keys or seed a blind decoder from them.

**Workflow:** Stop further *dependent K4* searches on S123 pending foundational review; independent, newly justified construction research can continue. Do not tune a blind method to R127's 5/24 or matched positions. Preserve every original frozen artifact and historical registration.

### Inputs inspected

`r120/dev/RESULTS_{V1,C0..C6}.json`, `r122/dev/RESULTS_{D1..D4}.json`, `r123/dev/RESULTS.json`, `r124/armc/RESULTS.json`, `r124/armf/RESULTS.json`, `r124/eval/EVALUATION.json`, `r125/holdout/GATE.json`, `r126/holdout/GATE.json`, `r127/holdout/GATE.json`, `r127/k4/CANDIDATES.json`, `r127/k4/CLUE_CHECK.json`, `r127/k4/EVALUATION.json`, `r128/eval/EVALUATION.json`, six R129 null chunk files, `r129/eval/EVALUATION.json`, R129 registration and scripts, official ciphertext and post-freeze published observation definition. Review calculations used a separate JS implementation for counting, selection and comparing saved outputs; no original optimizer was run.
