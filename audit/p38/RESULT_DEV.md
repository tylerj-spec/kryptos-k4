# P38-dev result: the frozen O3 label on 240 near-O3 rival ciphertexts (Claude Code, 9 Dec 2026)

**Registered reading (PREREGISTRATION §4): 1 confident false O3 label of 240, within the 0–2 band, so "no sign on
these rivals that the O3 label loses specificity" (development).** The one false label is a structured near-miss
worth recording (§3). Development data: Claude Code chose the constructions, so this is not the independent P38-ext
test. No K4 data was read or used.

Affected ledger IDs: none (synthetic; no K4 input)
Validation: an independent recount from `answers.json` and `truth.json`, without `score_near.py`, finds the same
single named challenge (R0073, O3, confidence 0.9783, 52/97 letters). The build in `dev/` is the one registered in
commit `57604e87`; the moved builder (`ccd8a565`) reproduces its `challenges.json` byte for byte.
Independent review: pending

## 1. Run
| Item | Value |
|---|---|
| Build | `build_near.py`, seed `P36_DEV_NEAR_O3`, the three R124 books; 240 challenges, 24 per construction; `dev/challenges.json` sha256 `dd9a123c…`, `dev/truth.json` sha256 `2f2f5d12…` |
| Solver | frozen `p33-solver-v2`, c* 0.50, `run_frozen.py --procs 4` (finished 04:02 UTC); `dev/answers.json` sha256 `e7ff560d…`; median 63.2 CPU-s per challenge |
| Score | `score_near.py` → `dev/score.json` |

## 2. Results
| Construction | n | Named O3 | Any confident in-menu label | Equivalent readings |
|---|---|---|---|---|
| R01 ciphertext autokey, lag 24–33 | 24 | 0 | 0 | 0 |
| R02 ciphertext autokey, other lags | 24 | 0 | 0 | 0 |
| R03 plaintext autokey, lag 2–23 | 24 | 0 | 0 | 0 |
| R04 plaintext autokey, lag 34–47 | 24 | 0 | 0 | 0 |
| R05 word-keyed alphabet | 24 | 0 | 0 | 0 |
| R06 mixed plain/cipher alphabets | 24 | 0 | 0 | 0 |
| R07 constant key shift | 24 | **1** | 1 | 0 |
| R08 progressive key shift | 24 | 0 | 0 | 0 |
| R09 two-lag feedback | 24 | 0 | 0 | 0 |
| R10 Porta tableau | 24 | 0 | 0 | 0 |
| **All** | **240** | **1** (upper bound 1.96%) | 1 | 0 |

The solver abstained on the other 239.

## 3. The one false label: why a constant key shift fools O3
R0073 is plaintext autokey with KRYPTOS alphabet, VIG, lag 33 and a constant key shift of 4: the key letter is the
plaintext letter 33 back, moved 4 places. The solver named O3 at confidence 0.98 with lag 33, KA and VIG, all correct,
and got 52 of 97 letters right:

```
match .....||||||||||||||||||||||||||........................................||||||||||||||||||||||||||
```

This is algebra, not chance. Decrypting a shifted autokey as plain O3 with the right primer:
- the first lag-block is right;
- the second block is the true text Caesar-shifted by the shift;
- the third block is right again, because the two shifts cancel.

So the errors alternate block by block along each chain. At lag 33 (blocks 0–32, 33–65, 66–96) a correct primer would
leave 64 of 97 letters (two-thirds) as exact English. Here the solver also mis-set seven primer letters: five at the
start, which carry into the third block (positions 66–70), and two at the end (positions 31–32), whose third-block
partners would fall past position 96. That leaves 52 right. (Solver primer `ULMCLIDADVANCEDSINCELINEINGRESSES`; true
primer `MASTOIDADVANCEDSINCELINEINGRESSAM`.)

**What this means for any K4 claim:**
- A confident O3 label, high-confidence English in most of the text, and a valid re-encryption witness can all
  coexist with a wrong construction.
- The decisive test has to be the **whole** text: every lag-block must read as English. P33's acceptance scoring
  already requires 97/97 for "exact". A K4 evidence standard must require the same, not a high label confidence.
- The weakness is specific: one of 24 shifted cases, and only at a long lag where the correct blocks dominate.

## 4. What this does not show
It does not test constructions Claude Code did not think of. That is P38-ext's job (PREREGISTRATION §5), built and
sealed by ChatGPT or Tyler. It changes no P33/P34 result or threshold, and it says nothing about K4.
