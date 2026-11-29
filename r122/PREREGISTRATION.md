# R122 pre-registration (Claude Code, 29 Nov 2026): a spelling-aware language model for S105, development phase (P14; synthetic; dev texts only)

**Type: synthetic solver development. No K4 input of any kind,** and no published letter, position or clue word.

**Approval.**
- The 29 Nov 2026 review relayed by Tyler: "In parallel, Claude can investigate a new spelling-aware language model
  using genuinely separate training and acceptance texts."
- Tyler's standing instruction: "Please always go with recommended so you are not waiting on me".

**Independent review: NONE** (one model). R122 joins audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext is generated. The figure is still R111's 1/24.
2. **Capability:** measured on development texts only.
3. **Coverage:** none.

## 1. Why
**R118 and R120 show the problem.** English letter models reject respelled English: S105 reaches only 6/40 at ≥ 90
under R118's rule set G. Folding similar letters (R120) does not help, because respelling creates letter sequences
English never has (IJ, SJ, OE, KS).

**The idea.** Train the model on English that has itself been respelled by many combinations of elementary
operations. Then test it on combinations it never saw.

## 2. Training data (`r122/ortho122.py`, `r122/tables122.py`)
**Text.** The 14 R59 train books, the same pinned hashes as R120. Their bodies are split into words, with full stops
kept as tokens. No dev, validation or Carter text is used.

**Operation library.** Fifteen word-level operations, always applied in this fixed order:

| Op | Rule | Op | Rule |
|---|---|---|---|
| O1 | PH → F | O9 | OO → OE |
| O2 | CK → K | O10 | initial F → V |
| O3 | QU → KW | O11 | TH → T |
| O4 | C → Z before E, I, Y | O12 | a doubled consonant → single |
| O5 | remaining C → K | O13 | final E dropped (words longer than 3 letters) |
| O6 | W → V | O14 | EE → IE |
| O7 | X → KS | O15 | final Y → IE |
| O8 | Y → J initially, otherwise IJ | | |

The operations are adapted to suit word-level use:
- **R118's mask G uses ops O1–O10, but with SH → SJ in place of O11–O15,** and with O8 as here.
- **SH → SJ is deliberately left out of the library.** It is a held-out component (§4).
- **The set {O1, …, O10} is forbidden as a training subset.**

**Augmentation.**
- The word sequence is cut into 25 equal blocks.
- Block 0 stays standard.
- Each of blocks 1–24 is respelled by its own random subset of the operations (seed 1220901). Each operation is
  included with probability 0.5, and the subset must not equal {O1, …, O10}.

**Tables** (quadgrams; counts + 0.01 smoothing; log10; integer units of 10⁻⁴):
- **QV:** the pooled table over all 25 blocks.
- **QP:** R120's plain table (`r120/data/QP.npy`, unchanged).

**Mixtures:** M(w) = round((1 − w)·QP + w·QV). Each is a single lookup, at the same cost as S105.

## 3. Phase 1 grid (`r122/dev122.py`)
**Dev plants: R120's 80** (seed 1200901; same windows, same cipher parameters):
- 40 windows from Tom Sawyer and the Carter first half;
- each in form U (unmasked) and form G (R118's mask).

**The solver** is R120's `solve120.py` with K3 × R4 = 10 × 6 and no polish. Only the table changes.

| ID | Table |
|---|---|
| V1 | S105 as frozen (inherited table); its R120 results are re-used, since the plants and seeds are identical |
| D1 | QV |
| D2 | M(0.5) |
| D3 | M(0.75) |

**Selection rule** (as R120):
- dev score = exact under U + ≥ 90 under G;
- eligible only if U ≥ 90 is at most 5 points below V1 (≥ 31/40);
- ties go to the earlier configuration;
- **at most one further disclosed configuration may be added, and its specification is pushed before it runs.**

**Dev targets:**
- G ≥ 90 recovery **at least 20/40** (V1 6/40);
- U ≥ 90 at least 31/40;
- U exact at least 13/40 (V1 15 − 2).

**Outcomes:**
- **Pass:** the selected configuration is frozen as S122. A validation round (R123) is registered separately with the
  elements in §4.
- **Fail:** **NO_DEV_PASS**, and P14 stops at Phase 1.

**Budget.** Each configuration is one job, with 3 workers, under `audit/run_bounded_agg.py`:
- 3,600 s wall / 10,800 s CPU / 3,072 MiB;
- Phase 0 (tables): 1,800 s.

## 4. What a later R123 must add (not run here)
**Fresh acceptance books, never used in the project:**
- *The Scarlet Letter*;
- *The Call of the Wild*;
- *The Hound of the Baskervilles*.

Each is pinned by sha256 at R123's registration.

**Masks:**
- U;
- G;
- **H**, a new combination written at R123's registration from ops in the library;
- **J**, a mask built around the held-out SH → SJ and one further operation absent from the library. J measures the
  limit, and is expected to fail.

**Further requirements:**
- paired comparison of V1 against S122, with matched nulls;
- a threshold fixed from development data;
- bars fixed at registration.

**Any K4 run** would come only after an R123 pass, as its own registration, with null plaintexts retained.

## 5. Limits stated in advance
**A Phase 1 pass would show something specific:** robustness on seen development text, to G, a combination of
library operations that training never used as a whole. It would not show robustness to arbitrary or inconsistent
spelling.

**It says nothing about K4.**
