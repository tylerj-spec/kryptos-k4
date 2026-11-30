# R127: L215, blind K4 run of S123: NO_SIGNAL. The registered milestone clue test is formally met at its floor (5/24, p₀ = 1/31); the secondary measure and the language score say chance

Affected ledger IDs: L215

Validation:
- **Order of commits:**
  - pre-registration 338f46b, pushed alone;
  - source 834fd0b;
  - gate GO and freeze 5ca7e7b, before any K4 input;
  - K4 target freeze 29c696b;
  - evaluation 8c0962b, pushed before the clue check;
  - clue check cfad1fc.
- **Resources.** Every job is COMPLETE within its budget under `audit/run_bounded_agg.py`, with zero retries:
  - gate 1,095 s;
  - target 2,962 s;
  - evaluation and clue check under 1 s each.
- **Blindness.**
  - No published letter entered the search, the scoring or the selection.
  - The clue check ran only after the freeze and the evaluation were pushed.
  - One ad hoc post-freeze look at the matching positions was blocked by the environment's guard, and not attempted
    another way.
- **CI.** `r127-k4.yml`:
  - checks the hashes and all four freezes;
  - rebuilds the gate items and recomputes the GO;
  - recomputes the evaluation and the clue check byte-for-byte.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C5.

## Plaintext scorecard
1. **K4 agreement:** the pre-selected candidate agrees with 5/24. The 30 matched nulls' candidates agree with 0–4, so
   p₀ = 1/31. The secondary measure, best over all cells, has p = 0.26.
2. **Capability:** gate detected 7/8 and recovered 6/8. R124's validation stands.
3. **Coverage:** NO_SIGNAL. R111's family, with respelled plaintext included, is not excluded.

## Points for the reviewer
1. **The milestone clue test is met only at its floor.** p₀ = 1/31 is the smallest value 30 nulls permit. A single
   test reaches it by chance with probability about 0.03.
2. **The evidence disagrees.**
   - Against a signal: the language score ranks K4 20th of 31, below θ. The secondary measure gives p = 0.26. R111's
     best-of-20 was also 5/24.
   - For one: only the primary agreement.
3. **Proposed confirmatory step** (not started): 300 new shuffles through the identical frozen search, with p₀
   re-estimated against a pre-stated bar. This needs approval, because it is about 8 hours of compute and touches the
   milestone.
4. **No ad hoc K4 reading.** Under the project's rule, the matching positions are not examined outside a registered
   script.
