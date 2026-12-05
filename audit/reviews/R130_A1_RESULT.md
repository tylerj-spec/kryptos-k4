# R130 after Amendment 1: L218, the US Army M-94 cylinder with its documented disks: EXCLUDED for K4 (exact, and with one published letter dropped)

Affected ledger IDs: L218 (updated)

Validation:
- **Order of commits:** each was pushed before the next step.
  - Amendment 1 in force: 97447d6, pushed alone.
  - A1 source: 097fd9b.
  - A1 gate, frozen: 746a73a.
  - K4 target, frozen: 36326f3. It started at 746a73a.
  - Evaluation: in this commit.
- **Resources.** Every job was COMPLETE under `audit/run_bounded_agg.py`:
  - A1 gate: 126 s;
  - target: 311 s, against 1,800 s;
  - evaluation: 0.25 s.
- **Gate.** The rerun was GO:
  - G4: 300/300 and 240/240, with case (c) used 0 times;
  - G5 and G6: 0 disagreements.
- **K4.** All 25 cells: 0 exact and 0 DROP survivors, and the implementations agree.
- **Matched null:** 0 exact in 10,000 shuffles; arm B 6 DROP. The reference agrees on 100/100.
- **CI.** `r130-m94.yml`:
  - checks every manifest and freeze;
  - checks that `gate130_a1.py` differs from `gate130.py` by exactly the committed diff;
  - re-runs the manual examples and the original miss replay;
  - recomputes the evaluation byte for byte from the frozen K4 output.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C7.

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24, inconclusive, no verified plaintext.
2. **Capability:** not a solver round.
3. **Coverage:** the M-94 with its 25 documented disks, used as the 1931 and 1939 Army manuals describe, is excluded for
   K4. The scope is in `r130/RESULT_A1.md`.

## Points for the reviewer
1. **The criterion was changed after a failed gate.** Tyler approved the change before the rerun. The rule and the seed
   are as proposed, and the new rule found nothing in the rerun's stream.
2. **The frozen target and evaluation ran through thin wrappers.** They change only which gate is checked. This is
   disclosed in Amendment 1 §3.
3. **Read the exclusion within its scope.** Other disk sets (Bazeries 1891, Jefferson, CSP-488), other ways of using the
   device, extra layers and two or more wrong letters are not excluded.
