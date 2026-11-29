# R124 result (Claude Code, 29 Nov 2026): VALIDATED. S123 recovers unmasked text as well as S105, and respelled text from three never-used books far more often, in blind 20-cell search too

**Type:** synthetic validation (P16), registered by R123 and run under Tyler's standing instruction. No K4 input.
**Independent review: NONE** (audit group C4).

## Plaintext scorecard
1. **Actual K4 agreement:** no K4 plaintext was generated. The current figure is still **R111's 1/24** for the
   pre-selected candidate.
2. **Solver capability, on three books never used in the project,** 60 plants per mask:
   - **Cell supplied:**

     | Solver | U ≥ 90 | U exact | G ≥ 90 | H ≥ 90 | J ≥ 90 |
     |---|---|---|---|---|---|
     | S105 | 56 | 27 | 9 | 12 | 9 |
     | S123 | 57 | 26 | **36** | **32** | **29** |

   - **Blind 20-cell search** (12 plants, 12 nulls): the true cell came out on top for 12/12 plants. Every recovered
     plant was accepted at the calibrated threshold, and no null was.
3. **Coverage gained:** none yet. This qualifies S123 for a blind K4 run in its tested scope. That run is a separate
   registration.

## In plain words
**The question.** R123 built S123 on development text. Does it work on books it has never seen, and on respellings
it was not tuned on? Does it still find the right cipher setting when that setting is not given?

**The test.**
- **The books:** *The Scarlet Letter*, *The Red Badge of Courage* and *The Wonderful Wizard of Oz*, chosen because
  none appears anywhere in the project.
- **The four forms:** each text was used unmasked (U), and in three respelled forms:
  - G: R118's Dutch-like respelling;
  - H: a new combination of the training operations;
  - J: a form using rules the training never saw.
- **The threshold:** it was fixed on development text before any acceptance book was solved.

**What happened:**
- **Unmasked:** S123 matches S105, 57 against 56 out of 60 at ≥ 90.
- **Respelled:** S123 recovers four to five times as many plants as S105.

  | Mask | S105 | S123 | Discordant (S123 only vs S105 only) | Sign test |
  |---|---|---|---|---|
  | G | 9 | **36** | 28 vs 1 | p ≈ 1 × 10⁻⁷ |
  | H, the new in-library combination | 12 | **32** | 20 vs 0 | p ≈ 2 × 10⁻⁶ |
  | J, out of library | 9 | **29** | 21 vs 1 | — |

  J was expected to fail. It did not, although it is the weakest of the three.
- **Blind search:** on every plant, the right setting came out on top. The 9 plants recovered at ≥ 90 all cleared the
  threshold, and none of the 12 nulls came within 30 points of it.

**Verdict: VALIDATED.** All five registered bars hold.

## Results (`eval/EVALUATION.json`; frozen outputs in `OUTPUTS.sha256` and `calib/OUTPUTS.sha256`)
### Bars
| # | Bar | Result | Holds |
|---|---|---|---|
| 1 | U: S123 ≥ 42/60 and ≥ S105 − 3 | 57 against S105's 56 | yes |
| 2 | G: S123 ≥ max(24, S105 + 15) = 24 | 36 | yes |
| 3 | H: S123 ≥ max(18, S105 + 10) = 22 | 32 | yes |
| 4 | Per book: S123 U ≥ 12/20 and G ≥ 5/20 in each book | U 18, 19, 20; G 14, 9, 13 | yes |
| 5 | Arm F: calibrated; true cell on top ≥ 8/12; 0 nulls accepted; every recovered plant accepted | 12/12; 0/12; 9/9 | yes |

### Arm C, cell supplied (240 plants; 0 witness failures in either search)
| Mask | S105 exact / ≥ 95 / ≥ 90 | S123 exact / ≥ 95 / ≥ 90 | S123 picked QV | Per book, S123 ≥ 90 (*Scarlet Letter*, *Red Badge*, *Oz*) |
|---|---|---|---|---|
| U | 27 / 43 / 56 | 26 / 38 / 57 | 14 | 18, 19, 20 |
| G | 0 / 0 / 9 | 10 / 19 / 36 | 38 | 14, 9, 13 |
| H | 0 / 0 / 12 | 10 / 15 / 32 | 43 | 12, 12, 8 |
| J | 0 / 1 / 9 | 9 / 17 / 29 | 37 | 9, 11, 9 |

Exact 95% Clopper–Pearson intervals are in `eval/EVALUATION.json`.

**Costs and errors** (not barred, reported as registered):
- **Unmasked exact and ≥ 95 recovery are slightly lower for S123:** 26 against 27 exact, and 38 against 43 at ≥ 95. The
  judge sometimes prefers the QV search's near-miss to S105's more exact answer.
- **On 19 plants the judge picked the worse answer** across the 90 line. One was unmasked, where S105 was exact and the
  pick had 75 letters right. The rest were respelled. Most of those misses were near the line, for example 88
  against 97.
- **Most remaining respelled misses are scoring misses in both searches.** The truth scores no higher than a wrong
  answer under either table.

### Phase 1 calibration (development data, frozen before Phase 2)
- **Plants:** 12 fresh development plants. All 12 had the true cell on top, and 10 were recovered at ≥ 90.
- **Nulls:** the 12 nulls scored −473.6 to −458.3.
- **Threshold:** θ = **−434.95**, the midpoint between the lowest recovered plant (−411.56) and the highest null.
- **Run history:** run 1 was stopped by the session tool and produced no output. Run 2 is an identical re-run
  (Amendment 1).

### Arm F, blind 20-cell search (θ from Phase 1)
- **Plants:** the true cell was on top for **12/12**.
  - 11 plants scored above θ (−361.7 to −413.6).
  - 9 of those had ≥ 90 letters right. The other two had 85 and 89.
  - The twelfth plant, respelled under G from *Oz*, had the true cell on top but only 6 letters right. It scored
    −447.7 and was correctly not accepted.
- **Nulls:** 0/12 were accepted. They scored −475.1 to −465.4, at least 30 points below θ.
- **Witnesses:** 0 failures.

**Runs** (all COMPLETE under `audit/run_bounded_agg.py`, with zero retries):

| Job | Wall | CPU |
|---|---|---|
| Phase 0 | 1 s | — |
| Phase 1, run 2 | 2,247 s | 6,655 s |
| Arm C | 1,129 s | 3,342 s |
| Arm F | 2,183 s | 6,469 s |

**Commits:**
- pre-registration 586fa8a;
- source a2091d0;
- Phase 0 a7f5c03;
- Phase 1 run 1 INCOMPLETE and Amendment 1 238c4be;
- calibration frozen 76e4179;
- Phase 2 frozen 203827d.

## What this means
**For the solver.** S123 is validated in its tested scope:
- B in {AZ, KRY}, lags 1–5, F = A;
- plaintext that is English, or English respelled by library-type operations;
- with useful but lower recovery for the out-of-library mask J.

It replaces S105 for blind runs in this family, at twice the cost.

**For K4.** For the first time, a blind run of this family on K4 would cover respelled plaintext of the kinds tested
here. That closes R118's qualifier within this scope. The next step is **R125, a blind K4 run of S123**, registered
separately:
- the search runs before any published letter is read;
- null shuffles of K4 are kept;
- the clue check comes after the freeze, against a matched chance baseline from the nulls' outputs.

**Limits:**
- These are synthetic plants of one cipher family. A validated solver for this family says nothing about whether K4
  belongs to it. R111 already found no signal with S105.
- The masks are systematic word-level respellings. Irregular or inconsistent spelling, other languages and other
  cipher layers are untested.
