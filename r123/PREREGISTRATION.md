# R123 pre-registration (Claude Code, 29 Nov 2026): a two-table portfolio for S105's search, development phase on fresh plants (P15; synthetic; dev texts only)

**Type: synthetic solver development. No K4 input of any kind,** and no published letter, position or clue word.

**Approval.**
- R122 (L210) proposed P15.
- The 29 Nov review relayed by Tyler: "In parallel, Claude can investigate a new spelling-aware language model using
  genuinely separate training and acceptance texts."
- Tyler's standing instruction: "Please always go with recommended so you are not waiting on me".

**Independent review: NONE** (one model). R123 joins audit group C4.

**Numbering.** R122 §4 reserved "R123" for a validation round, which R122's NO_DEV_PASS cancelled. That number is used
here. The validation elements R122 §4 lists carry forward unchanged to the round after a pass here (R124): the three
fresh acceptance books, masks U, G, H and J, matched nulls, and bars fixed at registration.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext is generated. The figure is still R111's 1/24.
2. **Capability:** measured on fresh development plants only.
3. **Coverage:** none.

## 1. Why
**What R122 found** (development plants, descriptive):
- The spelling-aware table QV fixes the scoring of respelled text: G ≥ 90 rose from 6/40 to 20/40.
- But S105's search under QV loses unmasked plants, mostly at stage 3: U ≥ 90 fell from 33 to 24.
- Mixing the tables into one trades one form against the other.

**The idea.** Run both searches and pick one output. S105 keeps its unmasked strength and the QV search keeps its
respelled strength; the open question is whether a fixed rule can pick the right output.

**Why fresh plants.** R120's 80 plants have now been used by 12 configurations. An upper bound computed on them
(34/40 U, 21/40 G with an oracle pick) is not evidence.

## 2. Plants (`r123/dev123.py`)
**Texts:** the same development texts as R120 and R122 (*Tom Sawyer* body; Carter first half). No training, acceptance
or K4 text is used.

**Windows:**
- 40 windows, seed **1230901**: two per R111 cell, one from each text, in R120's cell order.
- Each window is in forms U (unmasked) and G (R118's mask), drawn by R120's `window_forms` rule (97 letters per form,
  no clue word).
- **Freshness rule:** a window is rejected if either form shares any 20-letter substring with any of R120's 80 plant
  plaintexts.

**Cipher parameters:** as R120: a sign pair for the cell's sigma, a random alphabet A, c, and the primer, all from the
same generator.

## 3. Solvers and portfolio
For each plant, two searches run on the same ciphertext:
- **A = S105 as frozen** (`r105/solve105.py`, inherited table), seed 1230902 × 1000 + i.
- **B = S120 with QV** (R122's D1: `r120/solve120.py`, K3 × R4 = 10 × 6, no polish, table `r122/data/QV.npy`), seed
  1230903 × 1000 + i.

Each output is witnessed by R114's 97-letter forward encryption. An output that fails its witness is never picked.

**Pick rules** (applied after both searches; no further solving):

| ID | Picks the output with the higher score under | Ties |
|---|---|---|
| P1 | R122's D4 table: ½ QP + ½ QV in probability (`r122/dev122_d4.py`'s `prob_mixture`) | A |
| P2 | QV | A |

A and B are reported as components.

**Cost.** A portfolio costs one S105 search plus one S120 search per cell, about **twice S105**. This is recorded as a
limitation, not hidden.

## 4. Selection and dev targets (`r123/select123.py`)
- **Eligible:** U ≥ 90 at least A's U ≥ 90 − 2.
- **Dev score** = U exact + G ≥ 90. Ties go to P1.
- **No further configuration is added.**

**Dev targets for the selected rule:**
1. G ≥ 90 **at least 20/40, and at least A's G ≥ 90 + 10**;
2. U ≥ 90 at least A's U ≥ 90 − 2;
3. U exact at least A's U exact − 2.

**Outcomes:**
- **Pass:** the selected portfolio is frozen as S123, and the validation round R124 is registered separately, with
  R122 §4's elements and a K4-free acceptance threshold fixed from development data.
- **Fail:** **NO_DEV_PASS**, and P15 stops here.

**Budget:** one job for all 80 plants and both searches, with 3 workers, under `audit/run_bounded_agg.py`:
3,600 s wall / 10,800 s CPU / 3,072 MiB, zero retries.

## 5. Limits stated in advance
- A pass shows that a fixed pick rule works on fresh development windows of seen texts, for the mask G, which uses one
  out-of-library rule.
- It does not show acceptance on unseen books, or robustness to other spellings. That is R124's job.
- **It says nothing about K4.** Any K4 run would come only after an R124 pass, as its own registration, with null
  plaintexts retained.

## 6. Order
1. This file and the manifests, pushed alone.
2. Source and SOURCE.sha256.
3. The development run and its freeze.
4. The selection, the result and the PR.
