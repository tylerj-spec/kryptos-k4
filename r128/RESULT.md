# R128 result (Claude Code, 30 Nov 2026): two layered constructions on L161's 26 routes. "Route, then Slidefair" is excluded outright for 2 routes and has no power for 11; "autokey, then route" excludes 38–104 of 420 checkable cells per route; no lead

**Mode:** CRIB_ASSISTED / AGGREGATE_ONLY / EXCLUSION_ONLY, exploratory. This is P12 (Tyler, "Do all of them", R126's
option 3: another family). It decodes nothing. **Independent review: NONE** (audit group C5).

## Plaintext scorecard
1. **Actual K4 agreement:** no plaintext was generated. The current figure is still R127's 5/24 (`r127/RESULT.md`).
2. **Solver capability:** not a solver round.
3. **Coverage gained:** set out below.

## In plain words
**The question.** Could K4 be one of two two-step constructions built on the 26 untested K3-style rearrangements of
L161?
- **A:** a two-alphabet autokey, then a rearrangement.
- **B:** a rearrangement, then two-alphabet Slidefair.

Both were checked exactly against the 24 published letters. R119 had already tested a third construction: Slidefair,
then a rearrangement.

**What was found:**
- **B, a route then Slidefair,** is impossible outright for **2 routes**: k25 extra cell first, inverse; and k49 extra
  cell first, inverse. Every convention, period and key fails.
  - For **11 routes** the check has **no power**. The rearrangement scatters the published letters so that fewer than
    two Slidefair pairs are fully known, and nothing can be tested.
  - The other 13 routes are partly excluded. They leave 220–712 of 768 cells open, within the range their own shuffles
    give.
- **A, autokey then a route,** is not excluded for any route. Per route, 38–104 of the 420 checkable cells are
  impossible.
  - Most of these are lags 1–4, 9 and 10, as in place.
  - **About lag 9:** the cells excluded even with one letter wrong are mostly lag 9, with F = A and opposite signs, in
    every route. That exclusion is **structural**. "EAST" occurs twice in EASTNORTHEAST, 9 letters apart, and that
    forces four ciphertext letters to be equal, which almost no ciphertext satisfies. It is valid, but it says little
    about K4 in particular.
- **No lead.** No route fits better than shuffled letters.

## Results (frozen: `k4/FROZEN.sha256`; `eval/EVALUATION.json`; `eval/CROSSCHECK.json`)
### Gate, the pilot (`holdout/GATE.json`, frozen 485cf88): GO
- **G1:** 26 routes rebuilt, with 0 round-trip failures.
- **G2a, autokey:** 104 plants.
  - 0 true cells were INCONSISTENT, and 0 one-error plants were excluded at DROP.
  - 43 plants had no equations.
- **G2b, Slidefair:** 104 routed plants.
  - 0 true cells were excluded, and 0 one-error plants were excluded at DROP.
  - The median number of known pairs per plant was 2 (maximum 11).
- **G3, two implementations:** 52 cells per part, with 0 disagreements.
  - Only 9 of the autokey cells were decided by both solvers.
  - No minimum share was registered for this check.

### Part A: C = route(S3b(P)); R109's check on the un-routed ciphertext (1,152 cells per route; 420 with equations)
| Per route | Range across 26 routes |
|---|---|
| INCONSISTENT (exact) | 38–104 |
| Also with one letter wrong (DROP) | 2 per route; 6 for k14 first inverse, and 10 for k46 last inverse |
| UNDECIDED | 37–100 |
| Primary-only INCONSISTENT | 2–46 (R109's shuffle null: 2–46, so **no LEAD_A**) |

- **No route is EXCLUDED_EXACT.**
- **Pooled:** 1,572 INCONSISTENT route-cells, 64 of them at DROP: lag 1 (4), lag 2 (8), lag 9 (52).

### Part B: C = SF(route(P)); R117's X112 with the routed hypothesis (768 cells per route)
| Verdict | Routes |
|---|---|
| **EXCLUDED_EXACT** (0 OPEN) | **k25 first inverse** (8 and 8 known pairs, by pair alignment); **k49 first inverse** (10 and 10) |
| NO_POWER (fewer than 2 known pairs) | k4 first inverse, k4 last inverse, k14 first forward, k14 last forward, k25 first forward, k25 last forward, k28 first forward, k28 last forward, k46 first inverse, k46 last inverse, k92 first inverse |
| PARTIAL | the other 13 routes, with 220–712 OPEN |

- **Pooled:** 6,244 EXCL route-cells.
- **The two excluded routes are not unusual.** Some of their own shuffles also leave 0 open.

**The LEAD_B flag was vacuous, as registered** (disclosed).
- It compared each route with the maximum over all 260 route-shuffle pairs.
- The no-power routes leave all 768 cells open in every shuffle, so that maximum is 768, and no route could exceed
  it.
- **Descriptively, route by route,** only k92 first forward has more open cells for K4 than for any of its own 10
  shuffles: 648 against at most 540. Chance would produce about 1.4 such routes among the roughly 15 that have power.
- This is not a lead.

### Cross-check (post-freeze): 0 disagreements
- R109's DFS re-decided all 1,572 Part A INCONSISTENT cells, with 0 disagreements.
- R112's reference re-decided 50 random Part B cells, with 0 disagreements.

**Runs** (all COMPLETE, with zero retries):
- gate 18 s;
- target 654 s, within its 3,600 s budget;
- cross-check 118 s.

**Commits:**
- pre-registration 2be1c54;
- source f039eb2;
- gate 485cf88;
- K4 frozen b3342a4;
- evaluation and cross-check in this PR.

## What this means
**Ledger coverage.** For "documented K3-style route plus a free-alphabet two-alphabet stage", the corrected orders
are now checked:
- R119: Slidefair, then route;
- R128 Part B: route, then Slidefair;
- R128 Part A: autokey, then route.

**The exclusions are partial.** The only outright route exclusions are R119's 8 and R128's 2. Every other route
leaves cells open, and those cells are consistent with the published letters, not evidence.

**Part B has little power.** Rearranging before a digraph cipher scatters the 24 known letters, so most routes leave
few or no complete pairs. That limits what any crib-based check can say about this construction.
