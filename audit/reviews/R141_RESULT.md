# R141 result note: early exclusions re-derived with carving-slip tolerance (type B)

Affected ledger IDs: L230 (new). L13, L14 and L17 are cited and not edited.
Validation:
- **Gate GO.** G1 300/300 per family in every error mode. G2 found 0 disagreements with an independent brute-force
  checker over 17,931 items.
- **Target run.** COMPLETE in 248 s, frozen (02b0e60) before evaluation.
- **Evaluation.** Done by the pinned `evaluate141.py` under Amendments 1–3, with 0 search-cap hits on K4 and on every
  shuffle.
- **Disclosed deviation.** The gate freeze file was committed with the gate (Deviation 1, CI failure on 13c4c60).
- **Approval.** Tyler approved readiness core b09743d3 with conditions, implemented in Amendment 3 before K4 was read.

Independent review: NONE. Same model throughout. An outside review relayed by Tyler shaped Amendments 1–3, but it
did not re-run the check.

Result: no row is ABOVE_CHANCE.
- **L13 (progressive key) and L14 (any decimal stream, incl. Gromark):** stay excluded with one wrong published letter
  and with one or two dropped or extra ciphertext letters between the published runs. L13 also stays excluded with a
  key-stream slip.
- **L17 (ciphertext autokey):** stays excluded at short and middle lags in every mode, wider with a plain-alphabet key
  rank than with a free cipher-alphabet rank.
- **The old row overclaims.** L17's "EXCL lags 1–67" holds only for the plain-alphabet rank, and even then not at lag
  66.
