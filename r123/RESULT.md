# R123 result (Claude Code, 29 Nov 2026): DEV_PASS. Running S105 and a spelling-aware search side by side, and picking with a fixed judge, recovers respelled development text without losing unmasked recovery

**Type:** synthetic solver development (P15). It was proposed by R122 and run under Tyler's standing instruction. No
K4 input. **Independent review: NONE** (audit group C4).

## Plaintext scorecard
1. **Actual K4 agreement:** no K4 plaintext was generated. The current figure is still **R111's 1/24** for the
   pre-selected candidate.
2. **Solver capability,** on **fresh development windows** of seen texts, 40 plants per form, with the cipher's cell
   supplied (as in R114):
   - S105 alone recovers 17/40 exactly and 34/40 at ≥ 90/97 unmasked, but **2/40** at ≥ 90 under R118's respelling G.
   - The selected portfolio P1 (S123) recovers **17/40 exactly, 35/40 at ≥ 90 unmasked, and 25/40 at ≥ 90 under G**.
   - Each message costs twice S105's search.
3. **Coverage gained:** none. This is solver work. No blind K4 run has used S123.

## In plain words
**The problem.** S105's English statistics fail on respelled English. R122's spelling-aware table QV handles
respelled text, but loses ordinary text.

**What was tried.** Both searches run on each message:
- **A:** S105 as frozen;
- **B:** the same search under QV.

Each search's answer must re-encrypt to the exact ciphertext, and a fixed judge picks between them. The registered
judge P1 scores both answers with R122's D4 table, a half-and-half probability mixture of the plain and respelled
models. The answer it scores higher wins, and ties go to S105.

**Fresh test plants.** The plants are 40 new windows from the development texts, in unmasked and respelled form.
None shares a 20-letter run with any of the 80 plants used before.

**What happened:**
- **Respelled text:** S105 alone recovers 2 of 40. The portfolio recovers 25, with 24 against 1 discordant plants
  (two-sided sign test p ≈ 1.5 × 10⁻⁶).
- **Unmasked text:** no loss. Exact recovery is 17 against 17, and recovery at ≥ 90 is 35 against 34.
- **Every registered target is met** (§ Results), so the verdict is **DEV_PASS**.

## Results (`dev/RESULTS.json`, `dev/SELECTION.json`; hashes in `dev/OUTPUTS.sha256`)
**Setup:**
- 80 plants: 40 windows from seed 1230901, × U and G.
- No window was rejected by the freshness rule.
- Witnesses: 0 failures in either search.

| ID | What | U exact | U ≥ 90 | G exact | G ≥ 90 | Picks B (U / G) |
|---|---|---|---|---|---|---|
| A | S105 as frozen | 17 | 34 | 0 | 2 | — |
| B | S120 + QV (R122's D1) | 9 | 25 | 7 | 26 | — |
| **P1 (selected)** | judge = D4 table | **17** | **35** | 7 | **25** | 12 / 33 |
| P2 | judge = QV | 10 | 28 | 7 | 26 | 28 / 35 |

**Selection.**
- A rule is eligible if its U ≥ 90 is at least A's 34 − 2 = 32.
- P1 (35) is eligible. P2 (28) is not.
- P1 is selected, with dev score 17 + 25 = 42.

**Targets for P1:**

| Target | Bar | P1 | Met |
|---|---|---|---|
| G ≥ 90 | ≥ max(20, A's 2 + 10) = 20 | 25 | yes |
| U ≥ 90 | ≥ A's 34 − 2 = 32 | 35 | yes |
| U exact | ≥ A's 17 − 2 = 15 | 17 | yes |

**Paired against A** (plants solved by one only):
- U exact: 1 against 1;
- U ≥ 90: 3 against 2;
- G ≥ 90: 24 against 1.

**Where the judge is wrong.** Of the plants where at least one search reached ≥ 90, P1 picked the worse answer on 4.
Two are unmasked (91 against 85, and 90 against 82), and two are respelled (95 against 76, and 90 against 89; the
last missed the bar by one letter). With a perfect pick, the portfolio would recover 37/40 unmasked and 27/40
respelled.

**Other diagnostics:**
- **Search B's unmasked misses on these fresh plants are mostly scoring misses:** scorer 9, stage 3 3, stage 2 2,
  annealer 1.
  - This is unlike R122's development plants, where most were at stage 3.
  - R122's suggestion that "the loss moved to the search" therefore does not replicate in full. It is a descriptive
    statement about seen plants and selects nothing here.
- **Search A's respelled misses:** scorer 36, stage 3 2.
- **Median letters correct under P1:** 96 unmasked, 92.5 respelled.
- **By source, at ≥ 90 under P1:** unmasked, Carter 18 and Tom Sawyer 17; respelled, Carter 13 and Tom Sawyer 12.

**Run.** One job, COMPLETE under `audit/run_bounded_agg.py`, with zero retries: 380 s wall, 1,107 s CPU over 3
workers, peak 1,012 MB.

**Commits:**
- pre-registration 0b2bf5c;
- source 312fb6c;
- frozen outputs 033b580.

## What this means
**For the solver.** S123 is frozen as:
- S105 as frozen;
- plus S120 under QV (K3 × R4 = 10 × 6, no polish);
- each output witnessed;
- the pick by the D4 table, with ties to S105.

On development text it removes the respelling failure R118 found, for R118's mask G, without an unmasked loss, at
twice the cost.

**Limits:**
- The plants are fresh windows, but of **seen texts**: the same two development texts used throughout R120–R123.
- The cell (the alphabet B, the lag L and the sign pattern) is **supplied**. A blind run must also find the right
  cell among 20, which needs an acceptance threshold that has not yet been set.
- G uses one rule left out of QV's training library (SH → SJ). Other respellings are untested.
- The judge and the D4 table were designed after R122's development results were seen. They were fixed before these
  fresh plants were drawn and solved.

**Next, as registered.** The validation round **R124** is registered separately, with R122 §4's elements:
- three never-used acceptance books, pinned at registration;
- masks U, G, a new in-library combination H, and an out-of-library mask J built around SH → SJ;
- paired comparison against S105 with matched nulls;
- a K4-free acceptance threshold fixed from development data;
- bars fixed at registration.

**For K4.** Nothing changes yet:
- R111's NO_SIGNAL stays solver-limited.
- R118's qualifier still stands: no blind K4 run has covered respelled plaintext.
- Any K4 run with S123 would come only after an R124 pass, as its own registration, with null plaintexts retained.
