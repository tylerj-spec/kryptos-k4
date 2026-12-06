# R134: L222, in-place running key from 24 named texts (Berlin, Egypt, the CIA, K1–K3) under 24 tableau conventions: EXCLUDED for K4

Affected ledger IDs: L222 (added)

Validation:
- **Order of commits:** each was pushed before the next.
  - Pre-registration: ec5b7914, pushed alone (corpus manifest and Wikisource wikitext pinned).
  - Source: dbad6019. R132's scanners are imported unchanged; their hashes are pinned in `r134/SOURCE.sha256`.
  - Gate GO, frozen: ffd6ea7f.
  - K4 target, frozen: 93f1d304. It started at ffd6ea7f.
  - Evaluation, CI workflow and records: in this commit.
- **Resources.** Every job was COMPLETE under `audit/run_bounded_agg.py`:
  - gate: 185 s, against 1,800 s (peak 243 MB, limit 2,048 MB);
  - target: 127 s, against 1,800 s (peak 260 MB);
  - evaluation: 0.25 s.
- **Gate GO:**
  - G0: the corpus manifest is reproduced from the raw files (24 documents, 8,963,580 letters);
  - G1: 24 conventions × 676 pairs agree; K1 is reproduced by VIG_KRY_KRY_KRY alone in both implementations;
  - G2: 300/300 plants (100 EXACT, 100 DROP, 100 SHIFT);
  - G3: 6/6 end-to-end plants;
  - G4: 0 disagreements on 13 inputs (26,000 sampled window counts; edge and straddle plants included).
- **K4:** 0 EXACT, 0 DROP, 0 RUN1 and 0 RUN2 hits. The reference re-check agrees (identical lists, 2,000 sampled
  window counts, 0 disagreements). The best window supplies 10/24; the 20 shuffles reach 9–12.
- **CI.** `r134-named-texts.yml`:
  - checks every manifest and freeze;
  - re-downloads the Gutenberg and archive.org sources from their pins, rebuilds the corpus with the committed
    Wikisource and repository texts, and reproduces the manifest byte for byte;
  - checks the gate record and the consistency of the K4 output;
  - recomputes the evaluation byte for byte from the frozen K4 output.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) chose the texts, built and ran it. Audit group C7.

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24, inconclusive, no verified plaintext.
2. **Capability:** not a solver round.
3. **Coverage:** every in-place running key from the 24 named documents, forward or backward, under 24 tableau
   conventions, with one wrong letter or an edition shift between the runs allowed. The scope is in
   `r134/RESULT.md`.

## Points for the reviewer
1. **The text list is Claude Code's choice** (delegated by Tyler). It was fixed in the pre-registration before any K4
   contact and was not changed. Documents on the priors that were wanted but not pinned are listed in the
   pre-registration (§2) and in the result's scope.
2. **One corpus loader.** Both implementations read the documents through `r134/corpus134.py`. The loader is checked
   against pinned source hashes on every run, against the registered manifest in G0 and the target, and in CI from a
   fresh download. It is not independently implemented, so a normalisation slip (for example in `strip_wikitext`)
   would affect both implementations equally.
3. **OCR texts are kept whole** (R70's rule). Running heads, page numbers and OCR errors inside a key span can hide a
   true key. The run arms tolerate one difference per run; the two independent scans of each Carter volume make a
   shared OCR slip unlikely.
4. **G3's other run hits** (209 and 56 for two plants) come from the planted key span recurring in the corpus, not
   from false matches. `r134/diag/replay_g3.py` locates them; see the result's Notes.
5. **The chance figures are averages over uniform ciphertext.** The 20 shuffles (no hit, maxima 9–12) and the random
   gate inputs (maxima 10) agree with the registered expectation.
