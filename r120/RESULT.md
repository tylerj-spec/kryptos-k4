# R120 result (Claude Code, 29 Nov 2026): NO_DEV_PASS. The bounded scorer and pruning changes do not improve S105 enough, and class folding does not rescue respelled text

**Type:** synthetic solver development (P13, Phases 0–1). Tyler approved it: "P13 solver work (Recommended)". No K4
input. **Independent review: NONE**; this starts audit group C4.

## Plaintext scorecard
1. **Actual K4 agreement:** no K4 plaintext was generated. The current figure is still **R111's 1/24** for the
   pre-selected candidate.
2. **Solver capability.** These figures come from **development texts** (seen text, not acceptance).
   - S105 (V1) recovers **15/40 exactly** and 33/40 at ≥ 90/97 on unmasked plants.
   - Under R118's respelling, it recovers 6/40 at ≥ 90 and none exactly.
   - The best eligible new configuration (C2) gets 17/40 exact, 31/40 at ≥ 90 and 4/40 at ≥ 90 respelled.
3. **Coverage gained:** none. This is solver work.

## In plain words
**The aim.** Make S105 recover more messages exactly, and cope with respelled English, without spending more
computer time per message.

**What was tried.**
- A language table built from 14 documented books (8.05 million letters), in place of the inherited table whose
  source is undocumented.
- A version of that table that treats similar-sounding letters as one (C/K/Q, W/V, Y/I/J, S/Z), mixed in at three
  weights.
- Keeping more candidates through the third stage, by giving each fewer final restarts.
- A final polishing step.

**What happened:**
- **The documented table alone is worse** than the inherited one: 28 against 33 at ≥ 90, and 12 against 15 exact.
- **Mixing in the folded table at weight 0.5 brings ≥ 90 recovery back near S105's** (31 against 33). Exact recovery
  is slightly higher, 17 against 15. That difference is not significant: S105 alone solves 2 of the plants, and C2
  alone solves 4.
- **Folding does not rescue respelled text.** Every configuration scores 2–6 of 40 at ≥ 90. The respelling creates
  letter pairs that English never has, such as IJ, SJ, OE and KS. The English scorer then rates its wrong outputs a
  median **46.8 points above** the true respelled text. These failures are in the scoring itself, and no search
  setting fixes them.
- **Fewer final restarts are worse.** Keeping 30 candidates with 2 restarts each loses more plants in the anneal: 11
  under U, against 1 for S105.
- **Polishing changes nothing.**

**Verdict: NO_DEV_PASS.** The two improvement targets are not met:
- exact recovery +10 points (17 against the 19 needed);
- respelled ≥ 90 at least 50% (4 against 20).

As registered, the validation round (Phase 2, R121) and the threshold calibration (Phase 1b) are **not run**.

## Results (`dev/RESULTS_*.json`, `dev/SELECTION.json`; frozen in 4d32939)
Each configuration solved the same 80 plants with the same per-plant seeds: 40 windows (20 from *Tom Sawyer*, 20
from the Carter first half) × U and G. Witnesses: 0 failures in every configuration.

| Configuration | Table | K3 × R4 | Polish | U exact | U ≥ 90 | G ≥ 90 | Dev score | Eligible (U ≥ 90 ≥ 31) |
|---|---|---|---|---|---|---|---|---|
| **V1** (S105) | inherited | 10 × 6 | no | 15 | 33 | 6 | 21 | — |
| C0 | QP | 10 × 6 | no | 12 | 28 | 3 | 15 | no |
| C1 | QC(0.25) | 10 × 6 | no | 13 | 24 | 5 | 18 | no |
| **C2** | QC(0.5) | 10 × 6 | no | **17** | 31 | 4 | **21** | yes, **selected** |
| C3 | QC(0.5) | 30 × 2 | no | 14 | 21 | 2 | 16 | no |
| C4 | QC(0.5) | 30 × 2 | yes | 14 | 21 | 2 | 16 | no |
| C5 (disclosed extra) | QC(0.75) | 10 × 6 | no | 14 | 30 | 3 | 17 | no |
| C6 (disclosed extra) | QC(0.5) | 15 × 4 | no | 16 | 29 | 4 | 20 | no |

**Where misses happen:**
- **V1, U:** scorer 4, stage 3 1, annealer 1, stage 2 1.
- **V1, G:** scorer 28, stage 3 4.
- **C3, U:** annealer 11.

**By source:**
- V1, unmasked exact: Tom Sawyer 7/20, Carter first half 8/20.
- C2, unmasked exact: 10/20 and 7/20.

**Runs.** Every job is COMPLETE under `audit/run_bounded_agg.py`, with zero retries:
- Phase 0: 6 s;
- each configuration: about 225 s wall and 650–700 s CPU over 3 workers.

**Commits:**
- pre-registration 4cfcc5a;
- source 2c930132;
- Phase 0 tables 61bc11fa;
- frozen outputs 4d32939.

**Disclosure.** `dev/EXTRA_CONFIGS.md` was written before C5 and C6 ran, but it was committed together with their
results. It was not pushed ahead of them.

## What this means
**For the solver.**
- Within the bounded changes the work order allowed, S105 is not improved in a way that justifies a validation round.
- The documented-provenance table is usable, at near-parity, only when mixed with the folded table.
- Respelled text needs a scorer that models the respelling itself: a different approach, which would need a new work
  order. A letter fold cannot do it.

**For K4.** Nothing changes:
- R111's NO_SIGNAL stays solver-limited;
- the R118 qualifier stands (respelled plaintext is not covered).

**For the queue:** P13 closes at Phase 1. A further solver attempt needs a new decision (§ the queue).
