# R132: L220, in-place running key from 666 pinned documents under 24 tableau conventions: EXCLUDED for K4

Affected ledger IDs: L220 (added)

Validation:
- **Order of commits:** each was pushed before the next.
  - Pre-registration: 71fe85d, pushed alone (corpus manifest pinned).
  - Source: 90bea16. CI workflow: 00cdcd4.
  - Gate GO, frozen: 5919547.
  - K4 target, frozen: 8659973. It started at 5919547.
  - Evaluation: in this commit.
- **Resources.** Every job was COMPLETE under `audit/run_bounded_agg.py`:
  - gate: 666 s, against 1,800 s (peak 606 MB, limit 2,048 MB);
  - target: 440 s, against 1,800 s (peak 653 MB);
  - evaluation: 0.25 s.
- **Gate GO:**
  - G0: the corpus manifest is reproduced from the raw files (666 documents, 24,853,117 letters);
  - G1: 24 conventions × 676 pairs agree; K1 is reproduced by VIG_KRY_KRY_KRY alone in both implementations;
  - G2: 300/300 plants (100 EXACT, 100 DROP, 100 SHIFT);
  - G3: 6/6 end-to-end plants;
  - G4: 0 disagreements on 13 inputs (26,000 sampled window counts; edge and straddle plants included).
- **K4:** 0 EXACT, 0 DROP, 0 RUN1 and 0 RUN2 hits. The reference re-check agrees (identical lists, 2,000 sampled
  window counts, 0 disagreements). The best window supplies 10/24; the 20 shuffles reach 10–11.
- **CI.** `r132-running-key.yml`:
  - checks every manifest and freeze;
  - re-downloads the corpus from its pinned sources and reproduces the manifest byte for byte;
  - checks the gate record and the consistency of the K4 output;
  - recomputes the evaluation byte for byte from the frozen K4 output.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C7.

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24, inconclusive, no verified plaintext.
2. **Capability:** not a solver round.
3. **Coverage:** every in-place running key from the 666 pinned documents, forward or backward, under 24 tableau
   conventions, with one wrong letter or an edition shift between the runs allowed. The scope is in
   `r132/RESULT.md`.

## Points for the reviewer
1. **One corpus loader.** Both implementations read the documents through `r132/corpus132.py`. The loader is checked
   against pinned source hashes on every run, against the registered manifest in G0 and the target, and in CI from a
   fresh download, but it is not independently implemented. A normalisation slip would affect both implementations
   equally.
2. **The run arms are the robustness claim.** An edition differing from the pinned one in more than one letter
   inside a run would be missed. Texts that the corpus holds in one edition only (for example the KJV as
   distributed by NLTK) are excluded only in that edition.
3. **The chance figures are averages over uniform ciphertext.** For K4's fixed patterns the real false-hit rate
   depends on the patterns; the 20 shuffles (no hit, maxima 10–11) and the random gate inputs (maxima 10–12) agree
   with the registered expectation.
4. **R70 (L159)** is the related earlier exact check of five named texts. It was not cited in the registration; the
   result file adds it. It does not change any statement in the registration.
