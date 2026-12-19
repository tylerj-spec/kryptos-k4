# P35 whole-text rule W: development calibration (Claude, 19 Dec 2026)

Affected ledger IDs: none (development data only; no K4 input).
Validation: `python3 -I audit/p35/claude_review_20261219/calibrate_dev.py LM6.bin OUT.json` reproduces every number below;
`python3 -I audit/p35/claude_review_20261219/test_p35.py` passes. The order-6 model was rebuilt from the pinned sources here
(Ubuntu 24.04, g++ 13.3) and matches `r59/blind/LM_SHA256` exactly (b1a2a3c7…).
Independent review: NONE (draft for ChatGPT).

## Why a rule is needed
P38-dev found one confident false O3 whose reading was right in alternating lag-blocks (R0073, 52/97 letters). The
9 December handoff therefore requires a whole-text check covering every autokey lag-block before any K4 reading can
count. This note turns that requirement into a number fixed before any K4 contact.

## The rule (`wholetext.py`)
- Cut the 97-letter decode into blocks at multiples of its lag L. A final block shorter than 12 letters joins the
  block before it.
- Score each letter in context under R59's pinned order-6 model (log10 P of the letter given up to five letters
  before it). A block's score is its mean.
- **W passes when the lowest block score is at least T_BLOCK = −1.10.** The whole-text mean is reported only; it
  cannot fall below the lowest block.

## Data (no K4, no a1, no x2 truth)
- **True English, which should pass:** rehearsal-1's revealed truths that have a 97-letter plaintext (400 of 450),
  P38-dev's 240 truths and Sanborn's K1–K3 plaintext in 97-letter windows at step 8 (85 windows; the file's
  duplicate copy of K3 removed). Each text is scored at every lag 24–33 and its worst lag is kept (conservative).
- **False readings, which should fail:** the frozen solver's O3 decode of every non-O3 challenge in P33 development sets
  3 and 4 (412), of the 80 shuffled-English windows, and P38-dev's confident false O3 R0073 (1). Total 493.

## Results at the worst lag

| T_BLOCK | False readings passing | Plain English | K1–K3 windows | Misspelled | Omission | Key slip | Telegram mask (T) | Germanic mask (G) |
|---|---|---|---|---|---|---|---|---|
| −1.05 | 0/493 | 413/499 | 39/85 | 14/41 | 12/27 | 10/10 | 25/31 | 0/32 |
| **−1.10** | **0/493** | **444/499** | **41/85** | **19/41** | **15/27** | **10/10** | **29/31** | **0/32** |
| −1.15 | 0/493 | 463/499 | 54/85 | 26/41 | 20/27 | 10/10 | 30/31 | 0/32 |
| −1.20 | 3/493 | 476/499 | 65/85 | 31/41 | 23/27 | 10/10 | 31/31 | 1/32 |

- The highest-scoring false reading has a lowest block of −1.152. −1.15 would leave a margin of 0.002, so −1.10 is
  chosen: it keeps a 0.05 margin and still passes 89% of plain English at its worst lag.
- R0073's blocks score −0.83, **−1.86**, −0.78: W rejects it, as intended.
- **Scored at the decode's own lag** (the case that matters for one K4 decode): true O3 plaintexts pass 21/23
  (rehearsal-1, plain) and 161/168 (P38-dev truths at lags 24–33). K1–K3 windows pass 682/850 window-lag pairs (80%).
  Germanic-masked O3 plaintexts pass 0/7.

## Limits, stated before any K4 contact
- **Sanborn-style text fails about one time in five, and Germanic respelling always fails.** W is a guard against a
  structured false reading. It is not a test that a correct but unusual K4 plaintext would pass. The preregistration
  therefore never treats a W failure as proof that a reading is wrong. A W failure only removes the automatic route
  to VERIFIED_BLIND_CANDIDATE.
- A word-coverage score was tried as a second feature and separated worse: false readings reach 73% coverage of
  3+-letter words, while the lowest 5% of plain English windows sit at or below 54%. It is not used.
- Every threshold here comes from development data scored by the same pinned model the K4 run would use.
