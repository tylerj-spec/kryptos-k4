# R121: L209, a complete exact decision of the order ≤ 2 linear-recurrence keys with two free alphabets on K4 (P10)

Affected ledger IDs: L209

Validation:
- **Order of commits:**
  - pre-registration 6f72770, pushed alone;
  - source 6d2f3db;
  - gate run 1 INCOMPLETE e42daad, with no verdict and no K4 input;
  - Amendment 1 3f5032e;
  - gate run 2 GO, frozen in 33bfdfa;
  - K4 target frozen in abadcf7;
  - then evaluation, cross-check and the result note.
- **Resources.** Every completed job is COMPLETE under `audit/run_bounded_agg.py`, with zero retries:
  - gate run 2: 197 s;
  - target: 319 s;
  - cross-check: 9 s.
- **CI.** `r121-linrec-complete.yml` checks the manifests, recounts all 702 K4 vectors from the frozen inputs, and
  repeats the evaluation and the cross-check.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. It joins audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no plaintext was generated. The figure is still R111's 1/24.
2. **Capability:** not a solver round.
3. **Coverage.** The order ≤ 2 family is completely decided:
   - order 1 is excluded at DROP;
   - order 2 has 668 of 676 excluded;
   - R116's 8 open vectors are consistent, with 1–4 key-state classes each.

## Points for the auditor
1. **Completeness claim.** A feasible state is a full witness: the off-crib letters can always be completed. An
   infeasible verdict requires every state to be decided infeasible. The cap produced 0 UNDECIDED states on K4.
2. **The counts.** They are exact multiples of 312: the 12 unit multipliers times the 26 shifts of y, with d
   adjusted. That is consistent with the cipher's symmetry, and it is a useful sanity check of both implementations.
3. **The reference is independent.** It shares only the key-state enumeration with C121. It uses propagation search,
   not union-find. Agreement is per state, on 26,248 K4 states.
4. **Gate run 1.** It overran on the reference's exponential full counts. The amendment changed only the comparison
   design and added caps. Seed and budget were unchanged.
