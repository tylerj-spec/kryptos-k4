# Work order (draft, for approval): S120, a bounded improvement of S105's scoring and pruning, synthetic only (Claude Code, 28 Nov 2026)

Affected ledger IDs: none. This is a planning document: nothing is run, and no row changes.

Validation: it follows §6 item 3 of `audit/reviews/R115_R119_CHATGPT_REVIEW_20261128.md`, which asks for:
- a separately specified work order;
- known training provenance;
- fresh text;
- paired controls;
- an unchanged evaluation budget;
- exact recovery and confidence calibration demonstrated before any new K4 attempt.

Failure data comes from R114 (L202) and R118 (L206).

Independent review: NONE (one model). **Status: DRAFT, which needs Tyler's approval before any phase runs.**

## Plaintext scorecard (`audit/PLAINTEXT_PROGRESS.md` convention)
1. **Actual K4 agreement:** this work order generates **no K4 plaintext**. The current figure is still R111's 1/24
   for the pre-selected candidate.
2. **Solver capability:** this is the target of the work. S105 v1 recovers 30–45% exact (R114) and 0/40 exact under
   R118's respelling.
3. **Coverage:** none. This is solver work, not an exclusion.

## 1. The problem, from frozen evidence
**R114 (unmasked, true cell supplied).** 33 of 200 Carter plants missed ≥ 90:
- 15 were lost at the stage-3 cut;
- 14 were scorer failures, where the truth scores below the output;
- 4 were lost at earlier cuts.

Exact recovery was only 90/200 overall.

**R118 (respelling G).** 35 of the 36 misses were scorer failures. ≥ 90 recovery fell from 33/40 to 4/40, and exact
recovery from 16/40 to 0/40.

**Provenance.** The inherited quadgram table `k4kit/data/quad_log10.f32` has undocumented training text. R105's
development used the whole Carter text.

## 2. Changes allowed in S120 (and nothing else)
1. **Scorer with documented provenance.** The quadgram table is rebuilt from R59's 14 "train" books, using the URLs
   and sha256 values already pinned in `r59/corpus/build_corpus.py`.
   - Add a **class-folded** quadgram term, trained on the same text after a registered letter fold, such as
     {C, K, Q}, {W, V}, {Y, I, J}, {S, Z}. It is applied identically to the candidate plaintext.
   - The score is a registered mixture of the plain and folded terms. The fold tolerates the respellings R118 tested,
     while the plain term keeps its power on ordinary English.
2. **Pruning.** Keep more stage-3 candidates, so that fewer plants are lost at the cut. Adjust the quick-anneal
   effort so that the **per-plant budget does not change** from S105's measured R114 cost (about 6.5 s CPU per
   conditional plant).
3. **A final exact-polish step:** deterministic coordinate ascent over the alphabet under the same score. It
   targets exact recovery.
4. **Complete witnesses.** Every output that enters selection or calibration keeps its primer, plaintext, alphabet
   and full 97-letter forward witness. An invalid witness is rejected before its score is used (review §4 D).

No K4 input of any kind, and no published letter, position or clue word, enters any phase.

## 3. Phases
| Phase | Data | What | Exit |
|---|---|---|---|
| **0. Provenance** | R59's train books: fetched, hash-checked, stored as a corpus manifest | Build both tables; record the hashes | Tables pinned |
| **1. Development** (unregistered, disclosed) | **Dev texts only:** Tom Sawyer (R59 dev_pt) and the Carter first half | Tune the mixture weight, the stage-3 size and the polish, in paired comparison with S105 v1 under the same plants and budget | Dev targets below, or stop and report |
| **2. Validation** (pre-registered, sealed) | **Fresh texts never used in the project:** three public-domain books pinned at registration (checked reachable: *The Scarlet Letter*, *The Call of the Wild*, *The Hound of the Baskervilles*) | Paired S105 v1 against S120 on identical plants. Arms: balanced conditional (R114 A1 design, 200 plants); full 20-cell search (24 plants); matched nulls and decoys under the same search; R118's mask G; and a **second mask rule set written at registration and never used in development** | Registered bars below |
| **3. K4 proposal** | — | Only if Phase 2 passes. A separately registered blind K4 run, to be approved by Tyler, with the three-answer scorecard. **Null plaintexts are retained,** so that known-position agreement can be calibrated (review §5) | Approval |

**Development targets for Phase 1** (dev texts only):
- exact recovery at least 10 points above v1 on unmasked plants;
- ≥ 90 recovery under mask G of at least 50%;
- unmasked ≥ 90 within 5 points of v1.

**Phase 2 bars** (fixed at registration):
- **Primary:** S120's exact recovery exceeds v1's on the paired unmasked conditional arm. The test is one-sided
  McNemar, p < 0.05.
- **Mask arms:** ≥ 90 recovery is at least 40% under G and under the held-out mask.
- **Unmasked:** ≥ 90 recovery no lower than v1 minus 5 points.
- **Full search:**
  - the true cell is on top in ≥ 80% of plants;
  - the pre-registered acceptance threshold on the top score has a false-positive rate of 0/40 on the matched nulls;
  - that threshold is fixed from Phase 1 data only.
- **Witnesses:** 0 invalid complete witnesses among retained outputs.

**Budget.** Each Phase 2 job has 3,600 s / 3,600 s / 2,048 MiB, zero retries, under `audit/run_bounded_agg.py`.

## 4. Limits stated in advance
- A Phase 2 pass would show **conditional and full-search capability on fresh English-like text** for the cells S105
  covers: B ∈ {AZ, KRY}, L 1–5, F = A. It would not show that K4 is such a cipher.
- It does not verify R105's original GO, which stays with the batch-B audit.
- A Phase 3 K4 run would rely on S120's own Phase 2 validation, not on R105's GO.
- Exclusion work (P10, P12) stays separately labelled and supplies no candidate seeds.
