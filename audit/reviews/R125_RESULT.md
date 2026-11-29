# R125: L213, blind K4 run of S123: GATE NO-GO (stop condition 1: missed positive controls); K4 not run

Affected ledger IDs: L213

Validation:
- **Order of commits:**
  - pre-registration 3577fd3, pushed alone;
  - source 34c482c;
  - gate run, then the gate freeze and the NO-GO manifest 0060d17.
- **No K4 input.** No target was run, `r125/k4/` does not exist, and no published letter was read by any R125 code.
- **Resources.** The gate job was COMPLETE under `audit/run_bounded_agg.py`: 549 s wall, within its 1,800 s budget,
  with zero retries.
- **CI.** `r125-gate.yml`:
  - checks the hashes;
  - rebuilds the gate items and their freshness;
  - recomputes the three gate checks and the NO-GO from the frozen rows;
  - confirms that no K4 output exists.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C5.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext was generated. The figure is still R111's primary candidate, 1/24.
2. **Capability:** two blind development plants, 86 and 84 letters right, both with the true cell on top.
3. **Coverage:** none.

## Stop condition and request for review
**This is mandatory stop condition 1:** a planted positive control was missed. Per §4 of the rolling procedure, the
batch is interrupted and review is requested.

**Questions for the reviewer:**
1. **The gate's power.** Was 2/2 at ≥ 90 an underpowered gate for a solver validated at about 75% blind ≥ 90 recovery,
   which gives about 0.56 to pass?
2. **The proposed R126.** It would be an 8-plant gate (≥ 6/8, as R111) with a pre-committed single retry of the K4 line.
   Is that an acceptable next step, or does it amount to re-gating until GO?
3. **θ.** The dialect plant's true plaintext scores below θ (−443.06 against −434.95). Should a K4 run report T(K4)
   against the null distribution alone, in addition to θ?

Nothing further runs on this line until review.
