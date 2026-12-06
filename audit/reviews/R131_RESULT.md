# R131: L219, AMSCO transposition with a periodic substitution in fixed alphabets: EXCLUDED for K4 in all 41 decided cells

Affected ledger IDs: L219 (added)

Validation:
- **Order of commits:** each was pushed before the next step.
  - Pre-registration: c4c74ac, pushed alone.
  - Source: f368aea.
  - Gate GO, frozen: 99e5b31.
  - K4 target, frozen: 295d047. It started at 99e5b31.
  - Evaluation: in this commit.
- **Resources.** Every job was COMPLETE under `audit/run_bounded_agg.py`:
  - gate: 345 s, against 1,800 s (peak 1,569 MB, limit 2,048 MB);
  - target: 987 s, against 3,600 s;
  - evaluation: 0.25 s.
- **Gate GO:**
  - G0: placements hash and reference placements agree;
  - G1: 400/400 plants found;
  - G2: 0 disagreements in 249,290 setting-inputs;
  - G3: power table reproduced.
- **K4:** 0 passing settings in all 41 decided cells (TS 1–18, ST 1–23). The reference re-check found 0
  disagreements on 8,976 settings.
- **Undecided cells:** K4 counts sit inside the 20-shuffle null range everywhere. This is descriptive only.
- **CI.** `r131-amsco.yml`:
  - checks every manifest and freeze;
  - recomputes the power table from protocol constants and compares it byte for byte;
  - checks the gate record and the consistency of the K4 output;
  - recomputes the evaluation byte for byte from the frozen K4 output.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C7.

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24, inconclusive, no verified plaintext.
2. **Capability:** not a solver round.
3. **Coverage:** AMSCO with widths 2–9, both first-cell sizes, both row-start rules and both directions, with Vigenère
   or Beaufort in AZ or KRYPTOS-keyed alphabets, is excluded for K4 at TS periods 1–18 and ST periods 1–23. The scope
   is in `r131/RESULT.md`.

## Points for the reviewer
1. **AMSCO conventions.** No primary AMSCO source was reachable on the allowed hosts. The pre-registration covers the
   convention choices as variants instead: first cell 1 or 2 letters, rows starting alternately or the same, forward or
   inverse reading. A convention outside these, such as a different cell pattern or a ragged last row read
   differently, is not covered.
2. **The power table is chance-based.** It assumes independent, uniform ciphertext letters. A decided cell's 0 is an
   exact statement about K4. Its "decided" label says only that a chance pass would have been unlikely.
3. **No DROP arm.** A single wrong published letter would hide a true setting. This is disclosed in pre-registration §2.
