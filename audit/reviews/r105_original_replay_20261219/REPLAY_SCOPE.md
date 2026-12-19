# Original R105 execution replay — 19 December 2026

Affected ledger IDs: L194 (verification evidence only; no ledger promotion by this file).
Validation: all twelve entries in the original protocol, source and output manifests matched before execution; the unchanged original synthetic run is being repeated under its registered resource cap. The final result is recorded separately after completion.
Independent review: ChatGPT executing the fixed Claude-authored algorithm. This is an independent execution, not a separately implemented solver. It complements the mathematical and fresh-text work in `../batch_b_chatgpt_20261219/`.

## Exact scope

The minimal original-input runtime contains `run105.py`, `solve105.py`, `autokey100.py`, the quadgram model, Carter OCR data, QA resource manifest and aggregate resource wrapper. None of the frozen source files is edited. Output paths point to this new audit directory; the original `r105/run_v1/` outputs remain untouched.

The original script builds and scores its synthetic cases in one process. Its solver receives the original post-selection diagnostic trace parameter; source review places that use after candidate selection. This replay preserves that arrangement and is not represented as a new sealed black-box test. The fresh eighty-case audit panel separately isolates solver inputs and its held-back truth.

The original plant and solver seeds, all pruning/search settings, the fifty M1 examples, thirty M2 decoys and ten two-cell E1 examples remain fixed. The original synthetic sampler's published-word exclusion is retained solely because this is an exact replay. It is not a new K4 generator or candidate search. No K4 ciphertext and no private truth from the separate fresh eighty-case panel enters the runtime.

The process has one invocation, no retries, a 1,800-second wall cap, a 1,800-second aggregate CPU cap and a 2,048-MiB memory cap. The original 1,300-CPU-second guard that can truncate E1 is unchanged. This differs from the historical CI wrapper, which disables that guard to compare all original E1 rows; it does not change any primary computation.

Execution uses the currently installed Python 3.12.16 and NumPy 2.3.5. The original CI specifies Python 3.11 and a broad NumPy range `>=1.26,<3`; the historical result file does not record a precise NumPy version. Environment versions are recorded, and any non-reproduction will be reported without automatic environment changes or another solver invocation.

## Comparison rule

`compare_replay.py` compares every value in the original and reproduced result objects, exempting only the explicitly named timing fields `wall_s`, `cpu_s` and `cpu_after_s`. It records every non-timing difference, independently recounts the exact/95/90/80 endpoints from the rows, and confirms runtime source/data digests after execution.

`MATCH_EXCEPT_CLOCK_FIELDS` means the fixed original computation reproduced. It does not claim byte-identical files, an independent solver implementation, new text generalisation or K4 recovery. `NONREPRODUCTION` reports exact differing fields. A resource failure or nonzero execution is `INCOMPLETE` and supplies no valid scientific result.

The original G3 checks only positions from the lag onward; its model permits an algebraically completed free additive primer. This replay preserves that historical check, including its witness-retention limitations. The separate fresh panel retains explicit full ninety-seven-position witnesses under its own registration.

## What this can resolve

A successful exact replay verifies that the original reported conditional GO is computationally reproducible in the recorded environment. Combined with independent equations and a fresh-text panel, it contributes to the scoped R105 prerequisite review. It does not automatically close every R102–R105 claim, adjudicate the separate R114 float-boundary issue, verify S123, authorize a target search, or supply a K4 plaintext.
