# R129: L217, confirmatory null extension for R127's 5/24 clue agreement: INCONCLUSIVE (p₀ = 6/301 ≈ 0.020, between the registered bars of 0.01 and 0.05)

Affected ledger IDs: L217 (re-estimates L215's chance baseline)

Validation:
- **Order of commits:**
  - pre-registration 090d879, pushed alone;
  - source c2df774;
  - gate GO and freeze 7ab7927, before any null run;
  - six null chunks, each committed when it completed (3ff02e9, 665f7cf, b32322e, aec66c6, 27075ca, 25bd051);
  - null freeze ace2125, pushed before any published letter was read;
  - evaluation 539444b.
- **Resources.** Every job is COMPLETE within its budget under `audit/run_bounded_agg.py`, with zero retries:
  - gate 397 s;
  - chunks 4,016–4,284 s wall and 15,293–16,224 s CPU each, against 6,600 s and 26,000 s;
  - evaluation 0.25 s.
- **Blindness.**
  - The null searches saw only shuffles of the K4 ciphertext.
  - The published letters were read once, by `evaluate129.py`, after the freeze was pushed.
  - K4's candidate and its a₀ = 5 come from R127's frozen files and were not re-derived.
- **CI.** `r129-nulls.yml`:
  - checks the protocol, source, gate and null hashes;
  - rebuilds the 300 shuffles and matches every chunk's inputs, seeds and COMPLETE logs;
  - re-solves null k = 1 and requires its record to be identical;
  - recomputes the evaluation byte-for-byte.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C6.

## Plaintext scorecard
1. **K4 agreement:** 5/24, unchanged. Against 300 new matched nulls, 5 reach ≥ 5 (one reaches 6), so p₀ = 6/301 ≈
   0.020. The registered reading is INCONCLUSIVE.
2. **Capability:** not re-measured. The gate reproduced an R127 null exactly.
3. **Coverage:** none.

## Points for the reviewer
1. **INCONCLUSIVE, as registered.** The chance rate is 1.7%, with an exact 95% interval of 0.5–3.8%. It falls between
   the 0.01 and 0.05 bars.
2. **The other measures say chance.**
   - Best over 20 cells: p = 0.27.
   - Language statistic: rank 242/331.
3. **Recommendation: close this line.** More nulls would most likely land between the bars again. Even ABOVE_CHANCE was
   pre-declared not to be a solution.
4. **Multiplicity is not corrected.** It was not registered. Across the project's many K4 tests, p ≈ 0.02 on one
   measure is unremarkable.
