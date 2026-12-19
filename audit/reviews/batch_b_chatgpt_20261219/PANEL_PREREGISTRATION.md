# Supplemental independent S105 validation, 19 December 2026

Affected ledger IDs: none (independent synthetic audit evidence; no ledger promotion).
Validation: source inspection and mathematical re-derivation; no panel solver outcomes exist at registration.
Independent review: ChatGPT reviewing Claude's frozen S105. ChatGPT agents count as one reviewer, not several.

## Purpose and scope

Measure the unchanged R105 conditional solver on fresh English that its author did not select or use in development.
This directly addresses the independent-text replay requested by `AUDIT_BUNDLES_20261211.md`, bundle 1.
No K4 ciphertext, published plaintext or crib positions enter any computation. This is not a new K4 attempt.
Its success does not by itself close R102-R105 or authorise R106. Original frozen files and results remain unchanged.

## Fixed panel and solver

- Seventy English paragraphs were written by the ChatGPT reviewer before any solver execution. The first 97 A-Z
  letters of each paragraph are used; no text is revised or replaced after seeing solver output.
- This eliminates reuse of Carter development windows. It does not establish population accuracy: one model authored
  relatively ordinary modern prose, and the inherited quadgram training corpus remains undocumented.
- The first fifty paragraphs supply M1, ten at each lag 1-5. Five cases per lag have sigma +1 and five sigma -1;
  the sign pair is random within sigma. A and B are independent uniformly random permutations; the constant and
  additive primer ranks are uniform. B, lag and signs are supplied to S105, as in R105.
- Thirty decoys use the original three kinds, ten each: uniform random ciphertext; a separately planted message with
  an independently drawn incorrect B; a separately planted message with an incorrect lag from 1-5. The latter twenty
  use paragraphs 51-70, each once. All ciphertexts have length 97.
- Plant seed is 202612190105. Each solver seed is the first eight SHA256 bytes of
  `R105-AUDIT-20261219-SOLVER-Qnnn`, interpreted big-endian. The exact builder and public inputs are frozen before solve.
- S105 source SHA256: `ba31ac473b072280c198b326690fb242591aed25681a673f676dad77a13368c0`.
- Inherited quadgram bytes SHA256: `d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43`.
- The solver's grid, pruning, annealing, scorer, random generator and all thresholds are unchanged. The caller passes
  only ciphertext, supplied B/lag/signs and its fixed random stream. It never passes trace truth, plaintext or keys.

## Custody and sequence

1. Freeze this note, builder, input-only runner, evaluator, public inputs, resource manifest and their digests in Git.
   Commit only hashes of the separate reviewer text and truth until solver answers are frozen.
2. Prepare a separate runtime containing the exact S105 source and quadgram model, the runner and public inputs only.
   This is procedural input isolation, not a claim of an adversarial operating-system sandbox.
3. Run once under `audit/run_bounded_agg.py`, maximum 1800 wall seconds, 1800 aggregate CPU seconds and 2048 MiB;
   zero retries, no resume and no tuning. The eighty sequential calls emit complete answers and progress records.
4. Freeze `answers.json`, execution metadata and the resource record in a later Git commit. Retain every answer,
   including failures and decoys. The runner does not read the truth or report accuracy.
5. Reveal the precommitted truth and reviewer paragraphs in a separate later commit, then run the frozen evaluator
   against the frozen answer hash. Require exact input/truth commitments and matching IDs before scoring.

## Gates and reporting

The original recovery and separation bars are retained without relaxing them:

1. Every one of the 80 answers must carry a full alphabet, constant, offsets, derived additive primer and plaintext,
   and reproduce every one of the 97 ciphertext positions. The evaluator independently checks forward encryption
   and recursive decryption. Any witness failure is GATE_FAILED.
2. At least 35/50 M1 messages must have at least 90/97 letters correct, with at least 5/10 at each lag.
3. At least 90% of those recoveries must score strictly above the maximum of all 30 decoys.

Report exact 97/97, at least 95, at least 90 and at least 80 counts; all letters-right values; per-lag and per-sigma
counts; every decoy score; and the number of unrecovered messages above the decoy maximum. High score is never a
certificate of correctness. G1/G2 mathematical audit checks are reported separately; this panel does not replace them.
No post-run mechanism selection, text replacement, extra solver restart, threshold change or selective omission is
permitted. An incomplete or failed execution yields INCOMPLETE, never GO or a cipher exclusion.

## Meaning for next work

A pass is additional evidence for this conditional solver on this particular fresh panel. A failure identifies a
generalisation or implementation limitation and keeps broader use blocked. The entire batch-B audit still requires
the equation/CRT review, R103 claim-scope correction, R104 reduction review, original source/provenance checks and
documented disposition of the known R114 issues. This experiment does not produce a candidate K4 plaintext.
