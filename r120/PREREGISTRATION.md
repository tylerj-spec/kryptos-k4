# R120 pre-registration (Claude Code, 28 Nov 2026): S120 development, Phases 0–1 of the P13 work order (synthetic; dev texts only)

**Type: synthetic solver development. No K4 input of any kind,** and no published letter, position or clue word.

**Approval:** Tyler, 28 Nov 2026, answering the approvals question: "P13 solver work (Recommended), Please always go
with recommended so you are not waiting on me". This is P13, the work order in
`audit/reviews/S120_SOLVER_WORK_ORDER_DRAFT_20261128.md`.

**Independent review: NONE** (one model). R120 starts audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext is generated. The current figure is still R111's 1/24.
2. **Capability:** measured here on **development texts only**. These are not acceptance results.
3. **Coverage:** none.

## 1. Phase 0: tables with documented provenance (`r120/tables120.py`)
**Source.** The 14 books with role "train" in `r59/corpus/build_corpus.py`, fetched from the pinned GITenberg URLs.
- Each must match its pinned sha256.
- Only the body is used: R59's `body_letters` rule between the START and END markers.
- **Not used:** Carter, the NLTK corpora, and any dev or holdout book.

**Tables** (counts, add-0.01 smoothing, log10, integer units of 10⁻⁴, as R114's `quad_table`):
- **QP:** plain quadgrams.
- **QF:** quadgrams after the registered **fold**: C, K, Q → K; W, V → V; Y, I, J → I; S, Z → S. All other letters
  map to themselves.
- **QC(w) = round((1 − w)·QP[q] + w·QF[fold(q)])**, for every quadgram index q.
  - This is a single lookup table, so the scoring cost per step equals S105's.

The table hashes and the corpus manifest go in `r120/data/`.

## 2. The S120 solver (`r120/solve120.py`)
**Stages.** S105's stages 1–4, unchanged in logic, with three parameters:
- the score table;
- the stage-3 size **K3**;
- the stage-4 restarts **R4**.

K3 × R4 is held at 60, S105's value (10 × 6), so the stage-4 cost is unchanged. Stage 3 (200 candidates × 12,000
iterations) is unchanged.

**Optional polish:** deterministic steepest ascent over all 325 letter swaps of the final alphabet, under the same
table, until no swap improves the score.

**Witness.** Every returned output carries its primer, plaintext and alphabet. It must pass R114's full 97-letter
forward witness, or it is recorded as failed.

## 3. Phase 1: the registered development grid (`r120/dev120.py`)
**Dev plants** (seed 1200901). Two windows per R111 cell (B ∈ {AZ, KRY} × L 1–5 × σ ±1):
- one from *The Adventures of Tom Sawyer* (R59's dev_pt book, pinned hash);
- one from the Carter OCR **first half**.

That is 40 windows. Each is enciphered twice with the same parameters:
- **U:** unmasked;
- **G:** R118's mask (`r118/masks118.py`, unchanged).

That gives 80 plants. Windows containing a published K4 word in either form are skipped.

**Configurations** (each solves the same 80 plants with the same solver seed, 1200902):

| ID | Table | K3 × R4 | Polish |
|---|---|---|---|
| V1 | S105 as frozen (`r105/solve105.py`, inherited table) | 10 × 6 | no |
| C0 | QP | 10 × 6 | no |
| C1 | QC(0.25) | 10 × 6 | no |
| C2 | QC(0.5) | 10 × 6 | no |
| C3 | the better of C1/C2 by the score below | 30 × 2 | no |
| C4 | as C3 | 30 × 2 | yes |

**Development score** = exact recovery under U + ≥ 90 recovery under G.
- The comparison is restricted to configurations whose U ≥ 90 is no more than 5 points below V1's.
- Ties go to the simpler configuration.
- **At most two further configurations** may be added after C4, each disclosed with its reason. These are the
  disclosed development iterations.

**Selection.** The best configuration is frozen as S120.

**Dev targets** (from the work order):
- exact recovery under U at least 10 points above V1;
- ≥ 90 recovery under G of at least 50%;
- U ≥ 90 within 5 points of V1.

If no configuration meets them, R120 reports **NO_DEV_PASS**, and Phase 2 is not registered without a new decision.

**Threshold calibration (Phase 1b, selected configuration only).**
- Run the full 20-cell search (`r111/cells111.py`'s `search`, with S120 in place of S105) on:
  - 12 dev plants (U, cycling over cells);
  - 12 dev nulls (uniform random strings and letter-shuffles of those plants).
- The **acceptance threshold** is set halfway between the null maximum and the plant minimum when they separate.
  Otherwise it is set at the null maximum plus 1.
- That threshold is carried into R121 unchanged.

**Budget.** Each configuration runs as one job, with 3 worker processes over plants, under
`audit/run_bounded_agg.py`:
- each configuration: 3,600 s wall / 10,800 s CPU / 3,072 MiB, zero retries;
- Phase 1b: 7,200 s wall / 21,600 s CPU / 3,072 MiB.

## 4. What follows
- **R121**, the Phase 2 validation, is registered separately: fresh books, a held-out mask written at registration,
  paired V1 against S120, matched nulls, and the R120 threshold.
- Nothing from R120 is a K4 result.
- **Dev texts are seen texts.** Their numbers are development evidence only.
