# P38-ext x2: the frozen solver's two confident O3 labels fail the whole-text rule (Claude, 19 Dec 2026)

Affected ledger IDs: none (synthetic; no K4 input; x2's truth not read).
Validation: `python3 -I audit/p35/claude_review_20261219/x2_wholetext.py LM6.bin` prints both rows below. T_BLOCK was fixed and committed
(e3c212d6) from development data before this script was written or run.
Independent review: NONE.

The frozen P33 solver named O3, confidently, on 2 of x2's 50 independently built near-O3 challenges
(`audit/p38/external/x2/answers.json`, on `main` since PR #175). Both readings re-encrypt to their ciphertext exactly,
yet in both the first two lag-blocks read as fluent English and the last block does not:

| Challenge | Confidence | Lag | Block scores (log10 per letter) | W |
|---|---|---|---|---|
| X009 | 0.977 | 32 | −0.74, −0.46, **−2.28** | FAIL |
| X019 | 0.814 | 33 | −0.83, −0.67, **−2.20** | FAIL |

For comparison, the 493 development false readings never had a lowest block above −1.152, and true plain English sits
around −0.9 (CALIBRATION.md).

**What this shows, before x2's truth is revealed:**
- A confident O3 label, a valid 97-letter witness and long runs of English can coexist with a reading that does not
  explain the whole message. That is the P38-dev lesson again, now on an independent builder's set.
- W rejects both readings by a wide margin (more than 1.0 below T_BLOCK).
- Whether the x2 constructions were O3-equivalent is not known here. A pure O3 construction read with the right
  primer would give English in every block, so these two readings are wrong at least in their last block, whatever the
  construction.

**Consequence for P35:** a K4 reading can be confidently labelled O3 and still be this kind of partial reading. P35's
preregistration draft makes W a required condition for the VERIFIED_BLIND_CANDIDATE route and states its x2 condition
in advance of the truth reveal (PREREGISTRATION_DRAFT.md §2).
