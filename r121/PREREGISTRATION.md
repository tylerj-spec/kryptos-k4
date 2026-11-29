# R121 pre-registration (Claude Code, 29 Nov 2026): a complete exact decision of the order ≤ 2 linear-recurrence keys with two free alphabets on K4 (P10)

**Mode: CRIB_ASSISTED / AGGREGATE_ONLY / EXCLUSION_ONLY.** It decodes nothing. Its outputs are verdicts and counts
of feasible key states.

**Approval:** Tyler, 29 Nov 2026, "Yes, start", answering "Should I start P10, or hold until the batch-B audit is
done?"

**Dependency:**
- R116 (L204) left 8 order-2 coefficient vectors OPEN.
- R121 decides them **completely**, not with a necessary-condition screen.
- Its own gate re-verifies the checker.
- R116's frozen evaluation is used only to list the 8 vectors.

**Independent review: NONE** (one model). R121 joins audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no plaintext is generated. The current figure is still R111's 1/24.
2. **Capability:** not a solver round.
3. **Coverage:** that is this round's purpose (§4).

## 1. Model
The model is R116's:
- y(c_n) = x(p_n) + k_n (mod 26);
- x and y are free bijections (Vigenère, Beaufort and Variant collapse into this form);
- k_n = a_1 k_{n−1} + a_2 k_{n−2} + d (mod 26) from the first crib position t0 onward, with the state (k_t0, k_t0+1)
  free;
- order 1 is the case a_2 = 0.

**Plaintext:** the 24 published letters, in place, from the `CLUES` literal of `r73/sealed/reveal_k4.py` (sha256
63121cea…).

**Masking scope:** reading A, and reading B for masks that keep the crib letters' equality pattern (F1 §2).

## 2. The complete check C121 (`r121/complete121.py`)
**Per state.** For every key state (k_t0, k_t0+1, d), 26³ = 17,576 of them:
1. The key value at each crib position follows from the state.
2. Each crib equation y(c_n) − x(p_n) = k_n links two letters.
3. A union-find with offsets checks consistency.
4. Then a backtracking search over component shifts checks that x is injective on the crib plaintext letters and y on
   the crib ciphertext letters. One component's shift is fixed, by the global shift symmetry.

A state is **feasible** if the search succeeds.

**Why this is complete.** The letters off the crib can always be completed, so a feasible state is an exact witness
of consistency with the published letters.

**Verdicts per vector:**
- **FEASIBLE:** some state is feasible.
- **EXCL:** no state is feasible.
- **EXCL_DROP:** no state is feasible with any single crib equation set aside, checked in turn for each.

**Reference** (`r121/ref121.py`). Per state, a depth-first search over plaintext-letter values, with propagation
through the equations. It does not use union-find. It shares only the key-state enumeration.

## 3. Sealed synthetic gate (`r121/gate121.py`; reads no K4 file and no published letter or position)
**Seed:** 1210901.

**Masks:** random 13 + 11 windows. The plants use R116's gate encryptor.

| Check | What | Pass |
|---|---|---|
| G1 soundness | 200 masked Carter plants: 150 at order 2 with random vectors (25 structured), 50 at order 1. The true vector is never EXCL. With one crib letter replaced by a wrong letter, never EXCL_DROP | 0 failures |
| G2 implication | 20 random messages × 30 random order-2 vectors: whenever X115 says EXCL, C121 must say EXCL | 0 violations; the count of X115-OPEN vectors that C121 excludes is reported |
| G3 two implementations | 30 cells, X115-OPEN where possible. C121 against the reference on the verdict, **the number of feasible states**, and one random drop per cell | 0 disagreements |

**GO** if G1–G3 all pass. Otherwise **NO-GO**.

**Gate budget:** 3,600 s wall / 10,800 s CPU / 2,048 MiB.

## 4. Target (`r121/run_target121.py`; only after the gate's GO and its freeze are pushed)
**Input:** K4 (sha256 2797de14…) only.

**Primary: R116's 8 OPEN vectors** (`r116/k4/EVALUATION.json`). For each:
- the C121 verdict;
- the **number of feasible states** (an aggregate count only; no state is written);
- the DROP verdict.

**Secondary: all 702 order ≤ 2 vectors.**
- The exact C121 verdict for every vector.
- The DROP verdict for every vector that X115 had **not** already excluded at DROP: the 198 exact-only vectors and the
  8 OPEN ones.
- For the 470 vectors X115 excluded at DROP, C121's DROP exclusion follows from X115's soundness, which G2 confirms.
  They are reported as implied, not recomputed.
- **Any vector X115 excluded but C121 finds FEASIBLE is a stop condition.**

**No shuffles.** This is a complete decision, not a detection statistic. There is no LEAD flag.

**Budget:** 3,600 s wall / 10,800 s CPU (3 workers) / 2,048 MiB, zero retries.

**Decision** (`r121/evaluate121.py`):
- the order-1 and order-2 family verdicts (EXCLUDED_DROP, EXCLUDED_EXACT, or PARTIAL with the FEASIBLE vectors
  listed);
- the gain over R116 at the exact and the DROP level.

**Cross-check** (`r121/crosscheck121.py`, post-freeze). The reference recomputes:
- the 8 primary vectors: verdict, feasible-state count, and the DROP verdict;
- 50 randomly drawn other vectors (seed 1210902): the exact verdict.

Any disagreement is a stop condition. The cross-check budget is the target budget.

## 5. What this cannot exclude
- Orders 3 and above.
- Recurrences mod 10 (chain addition).
- Nonlinear or restarted keys.
- Two or more wrong letters.
- Transposition layers.
- Masks that merge two crib letters.

A FEASIBLE vector is consistent with the published letters. It is **not** evidence: R115 shows that most random
messages leave order-2 vectors feasible.

## 6. Order
1. This file and the manifests, pushed alone.
2. Source.
3. The gate, its freeze and GO.
4. The target and its freeze.
5. The evaluation, the cross-check and the result.
