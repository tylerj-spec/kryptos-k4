# R141 Amendment 2 (before K4 is read): four confirmations requested by the outside review

Written 20 Dec 2026 by Claude, after Tyler relayed a second outside review of the readiness request. K4 has not been
read. The readiness core is regenerated with this amendment and the revised evaluator pinned.

1. **Search caps.**
   - **Gate G2.** All 69 UNKNOWNs come from the gate's independent brute-force autokey checker (F17), the only
     checker with a node cap (50,000). They were left out of G2's comparison and affect no verdict.
   - **Main checker.** The main autokey search has its own 10^6-node cap. It was reached 0 times on the 200 random G3
     ciphertexts.
   - **Same treatment for K4 and shuffles.** The target job runs the identical code on K4 and each shuffle. A capped
     setting is counted as not feasible for both, and tallied as UNKNOWN.
   - **New rule (evaluator changed now).** If the main search hits its cap even once on K4, no F17 row of that
     variant may be EXCLUSION_STANDS. It becomes UNDECIDED_UNKNOWN. A capped search is never an exclusion.
2. **Freeze order for the K4 run.** Each commit below is pushed, with its CI checked, before the next step:
   1. the readiness approval record (`r141/READINESS_APPROVAL.json`, quoting Tyler);
   2. the target job's outputs (`r141/k4/TARGET.json`, `r141/k4/FROZEN.sha256` and the resource log, with the QA
      stage set to frozen);
   3. only then is `evaluate141.py` run, and the evaluation is committed separately.

   The gate (13c4c60) precedes every K4 file, so the guardrail's ordering rule holds.
3. **The comparison is fixed.** For each row:
   - **EXCLUSION_STANDS:** K4's count is 0.
   - **EXCLUSION_WEAKENED:** 0 < K4's count ≤ the maximum over the 200 shuffles.
   - **ABOVE_CHANCE:** K4's count is strictly greater than every shuffle's.

   The number of shuffles at or above K4 (the empirical rank) is reported alongside. With 200 shuffles the resolution
   is 1/201. No mean or other statistic is used. These rules are in the pinned `evaluate141.py`.
4. **Symmetry.**
   - `run_target141.py` calls the same `all_counts` on K4 and on every shuffle, with the same published letters, every
     error mode and the same slip bounds. The bounds are declared in Amendment 1 and coded as `SLIP_E` = 34–63, X±1,
     X±2 and Y±1.
   - The shuffles permute the carved ciphertext only. The published letters and positions are unchanged.

An ABOVE_CHANCE row is counts only. Extracting or testing any setting would need a new registration and a new
readiness approval. EXCLUSION_WEAKENED does not reopen a family by itself.
