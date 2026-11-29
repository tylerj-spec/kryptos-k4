# R121 Amendment 1 (APPROVED under Tyler's standing instruction): bounded per-state search, an UNDECIDED verdict, and per-state comparisons

**Status: APPROVED.** Tyler, 28 Nov 2026: "Please always go with recommended so you are not waiting on me." This is
the recommended remedy for stop condition 6.

## What happened
**Gate run 1 was INCOMPLETE** (`holdout/run1_INCOMPLETE/`, commit e42daad):
- 3,600 s wall, 8,245 s CPU;
- killed before `GATE.json` was written;
- **no gate verdict and no K4 input**.

**The cause, diagnosed on the gate's own synthetic inputs** (regenerated from seed 1210901, with nothing from the run
used):
- G3 asked the reference to **count every feasible state** of each vector.
- Its per-state depth-first search is exponential on some infeasible states: more than 30 s per vector on 4 of the
  first 8 G3 cells.
- C121 took 0.5–1.3 s on the same cells.
- G1's first 60 jobs averaged 0.6 s (maximum 7.2 s).

## Changes, applied before any gate verdict
1. **A per-state cap for both implementations.**
   - C121's component-shift search and the reference's search each stop after 100,000 nodes per key state. That
     state is then **UNDECIDED**.
   - A vector is **EXCL only if every state is decided infeasible.**
   - A vector with no feasible state and at least one UNDECIDED state is reported as **UNDECIDED**, never as an
     exclusion.
   - EXCL_DROP requires every dropped variant to be decided infeasible.
2. **G3 becomes a per-state comparison.** For each of the 30 cells, C121 and the reference decide the same states:
   - every C121-feasible state (up to 200);
   - 200 random states;
   - 100 random states with one equation dropped.

   **Pass:** 0 disagreements among states both decide, and both decide at least 90% of the compared states. G1 and G2
   are unchanged. UNDECIDED is never counted as an exclusion.
3. **The K4 cross-check becomes a per-state comparison:**
   - each primary vector: every C121-feasible state (up to 500) and 1,000 random states;
   - 50 other vectors: 300 random states each.

   For each FEASIBLE primary vector, the reference must confirm at least one C121-feasible state. Any disagreement is
   a stop condition.
4. **Gate run 2:**
   - the same seed (1210901), because run 1 produced no output;
   - the same budget, 3,600 s / 10,800 s / 2,048 MiB.

   Run 1 stays recorded as INCOMPLETE.

Everything else is unchanged: the model, the vectors, the target scope, the stop conditions and the target budget.
