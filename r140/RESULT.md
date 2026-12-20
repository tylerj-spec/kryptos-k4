# R140 result: the joint two-permutation search has no funnel (JOINT_NO_FUNNEL)

Development only, on the spent R94/R138/R139 panels; no K4 contact. One counted bounded run (`RESOURCE_LOG.json`):
COMPLETE in 1,870 s wall and 3,692 CPU-s, peak 253 MB, within 5,400 / 10,800 / 2,048 MB, with zero retries. Registration
382fbf1; runner and manifest 86ed56b.

The frozen R138 solver (R139 settings, 12,000 sweeps, both permutations free) was started from the true pair with
exactly k entries of each permutation displaced.

| k displaced per permutation | RX2-O (48): recovered ≥95/97 | start → end, mean correct letters | Two free alphabets (20): recovered | start → end |
|---|---|---|---|---|
| 2 | 45/48 | 83 → 97 | 19/20 | 83 → 97 |
| 4 | 43/48 | 70 → 93 | 15/20 | 67 → 90 |
| 6 | 9/48 | 57 → 45 | 7/20 | 60 → 68 |
| 8 | 2/48 | 47 → 27 | 2/20 | 47 → 33 |
| 10 | **0/48** | 37 → **12** | **0/20** | 36 → **16** |
| 13 | 0/48 | 26 → 9 | 0/20 | 24 → 9 |

- At k = 10, 67 of 68 runs ended with fewer correct letters than they started with, at about chance level (median
  12–13).
- At k = 8, 56 of 68 ended worse than they started.
- 257 of the 262 misses at k ≥ 4 found a text scoring below the truth: search failures, not objective failures.
- The other misses score at or above the truth:
  - the known 92–94/97 near-misses (D_005, D_042, D_044) and U13 at 93/97;
  - **D_044 at k = 4 and k = 6, with only 30 and 19 letters correct.** For this one case a far-wrong text reaches the
    truth's score. It is the case that R138's one-swap check already flagged (1/48).

## Predictions
| | Prediction | Result |
|---|---|---|
| P1 | Line B ≥18/20 at k ≤ 4 | **No:** 19/20 at k = 2 but 15/20 at k = 4. The basin is narrower than predicted |
| P2 | k = 8: ≤10/20 (B), ≤24/48 (A) | Yes: 2/20, 2/48 |
| P3 | k ≥ 10: ≤2/20 (B), ≤5/48 (A) | Yes: 0 in every cell |
| P4 | k ≥ 10: mean end below mean start | Yes, on both lines |
| P5 | ≥90% of misses below the truth's score | Yes: 257 of 266 misses overall |

P2, P3 and P4 hold, so the registered decision is **JOINT_NO_FUNNEL**.

## What it means
- **The objective does not reward partial correctness.** A state with 35–47% of the letters right is not uphill
  from a random state under this objective. The search walks away from it, back to chance level.
- **The basin is tiny.** It reaches about k = 4–6 displaced entries per permutation out of 26. All pairs within
  k ≤ 8 of the truth, counting the 26 equivalent shifts, are about 1e-31 of the joint key space; within k ≤ 6 about
  7e-37. No feasible number of restarts or sweeps lands there by chance.
- **Why earlier joint searches failed.** This explains L138, L139, R97 v1/v2 and R139's 0/20. More effort or more
  restarts of the same kind of local search will not fix it.
- **The answer is still identifiable.** L138 and R138 showed the truth outscores everything found. The difficulty is
  finding it, not recognising it.

## Consequences for the work (recommendations; no exclusion)
- **Two fully free permutations at 97 letters** (`docs/CIPHER_TYPES_TESTED.md` §17 item 1, the RX2-O joint line and
  the deferred S3 items of the construction shortlist): closed for local search over permutations with this objective.
  Reopen only with a different kind of method, for example an exact or constraint-propagation method, or with
  structure that shrinks the space.
- **The useful capability stands:** with one side supplied or enumerable (a keyword-built or sculpture alphabet), the
  conditional solver recovers the other (R138/R139: 47/48, 19/20, 20/20). Families with one structured and one free
  alphabet are searchable blind; two free alphabets are not.
- **R106 V2** (PR #197, another session's registered development job) searches the same kind of joint problem, two free
  alphabets with plaintext feedback. R140 predicts it will not recover plaintexts from a blind start. That registered
  job is unaffected and should run as registered.

No cipher family is excluded, and nothing is said about K4. Outputs: `out/funnel.out0.tsv`, `out/funnel.out1.tsv`
(hashes in `RESULTS.json`); inputs `out/funnel.in*.tsv`.
