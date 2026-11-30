# R128 pre-registration (Claude Code, 30 Nov 2026): F2 ranks 2–3 on L161's 26 routes, in the corrected encryption order. Two-free-alphabet autokey then route, and route then free-alphabet Slidefair (P12)

**Mode: CRIB_ASSISTED / AGGREGATE_ONLY / EXCLUSION_ONLY, EXPLORATORY** (an R73-class round, per L161). It decodes
nothing. Its outputs are verdicts and counts. Nothing here feeds a blind search.

**Approval.**
- Tyler, 30 Nov 2026, "Do all of them". This answered R126's options, and option 3 was "spend the effort elsewhere, for
  example … a different cipher family".
- P12 was the queued item for that (`audit/ROLLING_QUEUE.md`).
- The gate is the pilot that L161 requires.

**Independent review: NONE** (one model). Audit group C5.

## Plaintext scorecard
1. **K4 agreement:** no plaintext is generated. The current figure is still R111's 1/24.
2. **Capability:** not a solver round.
3. **Coverage:** this round's purpose (§4).

## 1. The two constructions (encryption order as corrected in the 28 Nov review)
**The routes:** L161's 26 undocumented directed K3-style routes, rebuilt and hash-matched by `r119/routes119.py`
(unchanged). The convention is route(X)[j] = X[perm[j]].

**Part A: two-free-alphabet plaintext autokey, then a route:**

    C = route(S3b(P))

- S3b is R102's family: B⁻¹(X_i) = s1·A⁻¹(P_i) + s2·φ_F(P_{i−L}) + c, with free A and B, F ∈ {A, B, AZ}, lags 1–96,
  four sign pairs, and a primer.
- **Check:** X = unroute(C) restores the autokey ciphertext in plaintext order. R109's exact per-cell check
  (`r109/check109.py`, unchanged) then runs on X, with the published letters at their own positions.
- R109's 1,152 cells per route are checked. As in place, only cells where two published letters are L apart have
  equations.

**Part B: a route, then free-alphabet Slidefair:**

    C = SF(route(P))

- The plaintext is rearranged first. Slidefair (R98's 16 conventions, with free alphabets) then enciphers the
  rearranged text Y in place, so Y[j] = P[perm[j]].
- **Check:** R117's X112 scan (`r117/run_target117.py` `scan_input`, unchanged: 16 conventions × periods 1–47 and any
  key = 768 cells) runs on C itself. The hypothesis is **routed**: hyp_Y[j] = published letter at perm[j].
- Only Slidefair pairs whose two letters are both published constrain anything. **The number of such pairs is reported
  for each route.**

**R119 is different.** It tested C = route(SF(P)), Slidefair then route, under the old reversed label. It is not
repeated here.

## 2. Sealed gate, the pilot (`r128/gate128.py`; synthetic only, reads no K4 file and no published letter)
Seed 1280901.

| Check | What | Pass |
|---|---|---|
| G1 routes | All 26 routes rebuilt and matched; route and unroute round-trip on 100 random strings | 0 failures |
| G2a autokey soundness | Per route, 4 plants through C = route(S3b(P)) on Carter windows with R109's random masks. The true cell is never INCONSISTENT. With one hypothesis letter wrong, it is never excluded at DROP | 0 failures |
| G2b Slidefair soundness | Per route, 4 plants through C = SF(route(P)) with R117's plant generator, masks routed. The true cell is never EXCL. With one letter wrong, it is never EXCL_DROP | 0 failures |
| G3 two implementations | 52 random cells (2 per route): R109's primary against its DFS (Part A), and X112 against R112's reference (Part B), on the composed pipelines | 0 disagreements where both decide |

**GO** if G1–G3 all pass. Otherwise **NO-GO**.

**Budget:** 1,800 s wall / 5,400 s CPU / 2,048 MiB.

## 3. Target (`r128/run_target128.py`; only after the gate's GO and its freeze are pushed)
**Input:** K4 (sha256 2797de14…). **Published letters:** the `CLUES` literal (sha256 63121cea…).

**Part A**, per route:
- the exact verdict of all 1,152 cells;
- the DFS cross-check and the DROP verdict for each INCONSISTENT cell;
- the primary-only verdict counts.

**Null for Part A:** R109's frozen 20-shuffle primary-only counts (`r109/k4/VERDICTS.json`). Un-routing a uniform
shuffle of K4's letters gives another uniform shuffle, so the in-place null applies to every route.
- **LEAD_A:** a route's primary-only INCONSISTENT count is below every shuffle's (R109's definition).

**Part B**, per route:
- the 768 cell verdicts on K4, with the routed hypothesis;
- the number of published pairs;
- **10 route-matched shuffles** of K4 (seed 1280400, the same 10 for every route), with OPEN counts only.

**LEAD_B:** a route's K4 OPEN count exceeds the maximum OPEN count over **all 260** route-shuffle pairs.
- The family-wise false-flag rate is about 26/286 ≈ 9%.
- It is a flag for review, not a claim.

**Either LEAD flag is a stop condition.**

**Budget:** 3,600 s wall / 10,800 s CPU (3 workers) / 2,048 MiB, zero retries.

## 4. Decision (`r128/evaluate128.py`)
**Part A, per route:**
- **EXCLUDED_EXACT** if every cell with equations is INCONSISTENT;
- otherwise **PARTIAL**, listing the excluded (L, signs, F) cells at the exact and the DROP level;
- with the pooled counts.

**Part B, per route:**
- **EXCLUDED_EXACT** if all 768 cells are EXCL;
- otherwise **PARTIAL**, giving the counts by period;
- **NO_POWER** where the route leaves fewer than 2 published pairs.

**Cross-check** (post-freeze):
- R109's DFS re-decides every Part A exclusion;
- R112's reference re-decides 50 random Part B cells.

Any disagreement is a stop condition.

## 5. What this cannot exclude
- Routes outside L161's 26.
- Other autokey forms: ciphertext autokey, or multiple lags.
- Slidefair with structured keys, beyond X112's scope.
- Two or more wrong letters.
- Masks that merge crib letters.
- Any further layer.

A PARTIAL or OPEN cell is consistent with the published letters. **It is not evidence.**

## 6. Order
1. This file and the manifests, pushed alone.
2. Source.
3. The gate, its freeze and GO.
4. The target and its freeze.
5. The evaluation, the cross-check and the result.
