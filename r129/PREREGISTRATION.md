# R129 pre-registration (Claude Code, 1 Dec 2026): a confirmatory null extension for R127's published-letter agreement (P20)

**Mode: BLIND search, with a post-freeze comparison.** Every null search sees only a shuffle of the K4 ciphertext and
the frozen S123. No published letter, position or mask enters any search, score or selection. The published letters
are compared only after every null output is frozen and pushed (§5).

**Approval:** Tyler, 1 Dec 2026, "Do 1". He was answering the P20 proposal in `r127/RESULT.md`: "run the identical
frozen search on 300 new K4 shuffles … and re-estimate p₀ for K4's frozen a₀ = 5 against a pre-stated bar". No external
submission of any kind is made.

**Independent review: NONE** (one model). Audit group C6.

## Plaintext scorecard
1. **K4 agreement:** fixed, and not re-derived. R127's frozen candidate (top cell AZ, L 5, σ +1) agrees with **a₀ = 5
   of 24** published letters (`r127/k4/CLUE_CHECK.json`). R129 changes only the chance baseline it is compared with.
2. **Capability:** not re-measured. This is S123 as validated in R124 and gated in R127.
3. **Coverage:** none. This round sharpens one p-value.

## 1. Why
R127's p₀ = 1/31 is the floor of a 30-null test. It cannot tell an agreement that chance produces about 3% of the time
from one it produces 0.1% of the time. Three hundred new nulls resolve p₀ to about 0.003.

## 2. What is held fixed
| Item | Value | Source |
|---|---|---|
| Solver | S123, `r124/s123.py` `full_search`, unchanged | sha256 in `PROTOCOL.sha256` |
| K4's candidate and a₀ | the top-cell picked plaintext; a₀ = 5 | `r127/k4/CANDIDATES.json`, `r127/k4/CLUE_CHECK.json` (frozen, merged) |
| Agreement measure | R127's `cluecheck127.py` definition: picked plaintext of the top cell, letters equal at the 24 positions of the `CLUES` literal (sha256 63121cea…) | `r127/cluecheck127.py` |

## 3. Gate: is the pipeline unchanged? (`r129/gate129.py`; reads no K4 file)
- Re-solve **R127's null item 1**, its first shuffle. That item's ciphertext is read from `r127/k4/INPUTS.tsv`, and
  R127's seeds are used (A 1270402 × 1000 + 1, B 1270403 × 1000 + 1).
- Compare its T, its top cell and all 20 cells' picked plaintexts with the frozen `r127/k4/CANDIDATES.json`.
- **GO** if they are identical. Otherwise **NO-GO**, and R129 stops.

**Budget:** 1,200 s wall / 1,200 s CPU / 2,048 MiB.

## 4. Nulls (`r129/run_nulls129.py`)
**The shuffles.** **300** new letter-shuffles of K4 (seed 1290400), generated in order and skipping any string equal to
K4 or to one of R127's 30 shuffles.

**The search.** Each shuffle k = 1…300 gets S123's full 20-cell search, with seeds A 1290402 × 1000 + k and
B 1290403 × 1000 + k.

**Written per null:**
- T and the top cell;
- each cell's picked plaintext and D4 score;
- witness failures.

**Chunks.** A session tool caps a background job at 2 hours, so the run is split into **6 chunks of 50**: chunk c runs
k = 50c + 1 … 50c + 50.
- Each chunk is one job under `audit/run_bounded_agg.py` (4 workers): 6,600 s wall / 26,000 s CPU / 3,072 MiB, zero
  retries.
- Each chunk's outputs are hashed and committed when it completes.
- An INCOMPLETE chunk is a stop condition.

## 5. Evaluation (`r129/evaluate129.py`, after all 6 chunks are frozen and pushed)
**Primary.**
- p₀ = (1 + #{new nulls with top-cell agreement ≥ 5}) / 301.
- The 300 new nulls are used **alone**, independent of the R127 result that prompted this round.

**Pre-stated reading:**

| p₀ | Reading | Meaning |
|---|---|---|
| **≤ 0.01** (at most 2 new nulls reach 5) | **ABOVE_CHANCE** | The agreement merits an independent look. It is not a solution |
| **≥ 0.05** (at least 15 new nulls reach 5) | **CHANCE** | The 5/24 is what shuffles produce |
| otherwise | **INCONCLUSIVE** | — |

**Secondary (reported, not decisive):**
- p₀ pooled with R127's 30 nulls, out of 331;
- the best-over-20-cells agreement, against each null's, for K4's 5;
- the language statistic: T(K4) = −472.25, ranked among R127's and R129's 330 nulls;
- the distribution of null agreements.

The published letters are read **only** in this step, through the registered `CLUES` literal, under the bounded runner.

**Budget:** 600 s wall / 600 s CPU / 1,024 MiB.

## 6. Limits stated in advance
- **ABOVE_CHANCE would not mean K4 is in R111's family.** It would mean that the agreement of this one candidate is
  rarer than shuffles produce. The language score already says the candidate is not English-like. An independent
  review would decide what, if anything, follows.
- **CHANCE closes this line of interpretation** for R127.

## 7. Order
1. This file and the manifests, pushed alone.
2. Source.
3. The gate, frozen.
4. Chunks 0–5, each frozen and pushed when it completes.
5. The evaluation and the result.
