# P35 dress rehearsal on development stand-ins (Claude, 19 Dec 2026)

Affected ledger IDs: none (development data only; no K4 ciphertext entered the solver).
Validation: `python3 -I audit/p35/claude_review_20261219/dress_rehearsal.py C0051 20 LM6.bin OUT` and the same for `C0014`; outputs in
`dress/pos/` and `dress/neg/`. The unchanged frozen solver ran with `audit/p33/PROTOCOL.sha256` verified and the
rebuilt order-6 model at the pinned digest.
Independent review: NONE.

The whole P35 pipeline ran twice with a revealed rehearsal-1 ciphertext standing in for K4: `make_inputs35.py` (hash
check pointed at the stand-in, 20 shuffles instead of 200 to save time), `run_frozen.py` unchanged, then
`evaluate35.py`. This checks the machinery. It is not a power estimate.

| Stand-in | What it is | Classifier on stand-in | O3 z (shuffles at or above) | W lowest block | Stage 1 | Witnesses |
|---|---|---|---|---|---|---|
| C0051 | O3, KRYPTOS alphabet, Vigenère, lag 24, plain English | O3, confidence 1.00 | 21.2 (0 of 20; highest shuffle 1.07) | −0.80 | SIGNAL_WHOLE_TEXT_PASS | 21/21 |
| C0014 | N3 progressive key (not O3), plain English | ABSTAIN | 0.10 (1 of 20) | −1.44 | NO_SIGNAL | 21/21 |

- **C0051:** the primary reading equals the revealed plaintext, 97/97, with the true lag, alphabet, mode and primer.
- **C0014:** the O3 reading's z is at noise level. One shuffle matches it, as expected when nothing is there.
- **CPU:** median 57–58 s per input, maximum 65 s, against the 300 s budget. At 200 shuffles the K4 run is about
  3.3 CPU-hours.
- **Stage 2 code path:** `postfreeze35.py` on the committed `dress/pos/` outputs ran and reported 2/24. That number
  compares a development plaintext with K4's published letters and means nothing. The script refused when
  `STAGE1.json` was modified and uncommitted, as designed.
