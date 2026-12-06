# R131 result (Claude Code, 6 Dec 2026): EXCLUDED in all 41 decided cells. No AMSCO setting with widths 2–9 and a periodic substitution in the 8 fixed-alphabet variants fits K4's 24 published letters (TS periods 1–18, ST periods 1–23)

**Mode:** CRIB_ASSISTED, exact (P22, F4 rank 2). No solver result is used. The round depends on nothing from S105,
S123 or R102–R105.

**Independent review: NONE** (audit group C7).

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24 known-letter agreement, inconclusive
   significance, and no verified K4 plaintext.
2. **Capability:** not a solver round.
3. **Coverage gained:** AMSCO with widths 2–9 and a periodic substitution in the 8 fixed-alphabet variants is excluded
   for K4 at TS periods 1–18 and ST periods 1–23. The scope is below.

## Order of events
Each step was pushed before the next.
1. **Pre-registration** (c4c74ac). The power table (`r131/data/POWER_TABLE.json`) was built from protocol constants
   only, so the decided cells were fixed before any K4 contact.
2. **Source** (f368aea): primary `amsco131.py` and reference `ref131.py`, plus the gate, target and evaluation scripts.
3. **Gate: GO**, frozen in 99e5b31 before any K4 file was read. 345 s wall against a 1,800 s budget.
   - **G0:** the placements hash matches the registration. 2,000 permutation and round-trip checks pass. The reference
     re-places all 6,976 settings of widths 2–6 and 20,000 wider ones, with 0 mismatches.
   - **G1:** 400/400 planted solutions found (200 TS, 200 ST, random widths 2–9, variants and periods 1–26).
   - **G2:** 0 disagreements between primary and reference in 249,290 setting-inputs.
   - **G3:** the power table is reproduced.
4. **K4 target**, run once:
   - started at 99e5b31;
   - COMPLETE in 987 s wall, against a 3,600 s budget, with an aggregate peak of 1,169 MB;
   - frozen in 295d047 before evaluation.
5. **Evaluation:** 0.25 s, deterministic. CI recomputes it byte for byte.

## Result (`r131/eval/EVALUATION.json`)
**Decided cells.** All 41 are EXCLUDED: 0 passing settings in every one.
- The decided cells are TS 1–18 and ST 1–23, where the registered expected chance passes are ≤ 0.01. The family
  expectation was 0.0123.
- The reference re-checked K4 on 8,976 settings with 0 disagreements:
  - all 6,976 settings of widths 2–6;
  - 2,000 random wider settings (seed 1310500).

  There were no decided-cell passes to add.

**Undecided cells** (descriptive only; no claim). K4's passing-setting counts sit inside the 20-shuffle null range in
every cell:

| cell | E (chance) | K4 | null median | null max |
|---|---|---|---|---|
| TS 19 | 0.062 | 0 | 0 | 0 |
| TS 20 | 0.48 | 0 | 0 | 12 |
| TS 21 | 16.8 | 2 | 13.5 | 48 |
| TS 22 | 45.5 | 8 | 28.5 | 136 |
| TS 23 | 228 | 195 | 210.5 | 616 |
| TS 24 | 41,207 | 40,471 | 40,472 | 45,431 |
| TS 25 | 16,294 | 16,901 | 16,224 | 17,783 |
| TS 26 | 91,248 | 91,529 | 91,550.5 | 94,888 |
| ST 24 | 2.2 | 1 | 1 | 5 |
| ST 25 | 1,490 | 750 | 1,357.5 | 2,763 |
| ST 26 | 1,007,040 | 970,617 | 993,379.5 | 1,092,684 |

At these periods the 24 letters cannot tell a true setting from chance. They are not evidence for or against AMSCO.

## What this does not exclude (pre-registration §2)
- other transpositions (columnar, route and rail-fence families are in L47, L48 and L161);
- AMSCO with 10 or more columns;
- non-periodic or progressive keys, and other alphabets;
- periods above the decided cells;
- extra layers, and nulls;
- masks that move or merge clue letters;
- one or more wrong published letters (there is no DROP arm).

## Stop conditions
None triggered:
- condition 1: there were 0 disagreements;
- condition 3: there were 0 survivors in decided cells.
- No threshold changed, no budget was exceeded, and no published letter reached the gate.
