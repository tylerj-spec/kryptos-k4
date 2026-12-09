# P37: O3 selection provenance and a clue-free scope (Claude Code, 9 Dec 2026)

**Status: step 1 registered (§4) before any step-1 measurement.** Steps 2–4 are a proposal that needs Tyler's
decision (§6). Synthetic only. No K4 data, published letters or positions are read or used by anything here.

Affected ledger IDs: none (no K4 input; the ledger rows named in §2 are cited for provenance, not used)
Validation: `lagscope.py` dry-run under a separate seed name (`P37_DEV_SEED_LAGSCOPE_DRY`, one case each at lags
2, 5, 20, 40, 47) to check that it runs; the registered seed was not used before this commit.
Independent review: pending

## 1. Why
The ChatGPT pre-acceptance review (`audit/reviews/P33_P34_CHATGPT_PREACCEPTANCE_REVIEW_20261207.md`) blocks P35 on two
grounds. One is blind selection: O3's lag range came partly from crib-assisted ledger results, and
`r53/BLIND_RULES.md` forbids a blind K4 generator from inheriting crib-derived narrowing. This document traces each
element of O3 to its source (§2), says what can and cannot be repaired (§3), and registers the first clue-free
measurement (§4).

## 2. Provenance of each element of O3

| Element | Where it came from | Clue status |
|---|---|---|
| Family: plaintext autokey on a tableau | P32 grammar tags it `RIVAL`. P33 DESIGN §2 admits it "at lags the ledger leaves OPEN or FEAS": it entered the menu because crib-assisted tests had not excluded it | **Compromised**: the family's inclusion was conditioned on crib-assisted survival |
| Lags 24–33 | L188 (R99, crib-assisted chain test) excluded 1–23 and 34–47 for one tier alphabet; L157 (R68) left weak survivors. Menu 1 took 24–33 and 48–72 from those rows | **Crib-derived** narrowing |
| Lags 48–72 dropped (menu 2) | Synthetic identifiability only (PILOT.md §2: 3/56 exact with the true settings given) | Clean |
| Alphabets AZ and KRYPTOS | KRYPTOS is the sculpture's own tableau, used by K1 and K2; AZ is the standard tableau | Clean (historical, not from K4 letters) |
| Modes VIG, VARB, BEAU | The three standard tableau rules | Clean (generic) |
| Primer of L dictionary-word letters | Generic modelling choice | Clean |
| Lag-to-length guard (33/97) | Added after K1 was confidently named O3 (DESIGN §9.7) | Not K4-derived; K1 is no longer an untouched anchor (review R1) |

## 3. What can be repaired, and what cannot
- **The lag narrowing can be repaired.** Replace "lags the ledger leaves open" with a scope fixed by a clue-free rule:
  every lag at which plaintext autokey is recoverable at 97 letters on synthetic text (§4). The ledger is not read to
  set it. The scope will then include lags that crib tests excluded. That is intended: a blind search must not
  inherit crib narrowing, and a candidate at such a lag would simply fail the single post-freeze 24-letter
  comparison.
- **The family selection cannot be repaired retroactively.** Plaintext autokey was put in the menu after years of
  crib-assisted work. `r53/BLIND_RULES.md` §5: disclosure does not restore independence. Two honest options:
  1. a historical source that ties autokey to K4 (P31 found none);
  2. disclose the compromise and label any K4 attempt **exploratory**, as the review allows.
- **What the compromise does and does not affect.** Family selection that went through crib tests weakens any
  *statistical* claim, such as a lag anomaly or a partial crib match, because the hypothesis space was chosen with the
  data in view. It has almost no effect on a **complete** result. If a frozen search outputs all 97 letters as
  readable English with a complete key and primer, the chance that a wrong key does that, and also matches the 24
  published letters in one post-freeze comparison, is negligible however the family was chosen. So the compromise
  sets the *label* (exploratory, not clean blind confirmation). It does not stop a complete decrypt from being
  decisive. This is analysis for Tyler's decision, not a change to R53.

## 4. Step 1 (registered now): clue-free lag scope at 97 letters
- **Script:** `audit/p37/lagscope.py`. It imports the frozen P33 v2 O3 search read-only and generalises
  `o3_lagtable.py` to any lag. Lags 1–5 use the order-6 beam and polish alone, because the frozen chain DP needs at
  least six classes. The beam is exhaustive for lags 1–3.
- **Data:** public seed `P37_DEV_SEED_LAGSCOPE`; P33 development pool (6 books, PILOT.md §10), the pool the pilot's
  lag table used. Lags 1–48, 16 windows per lag (768 cases). Primer, alphabet (AZ/KA) and mode drawn as in O3. The true
  alphabet and mode are given, so the table measures recoverability, not configuration search.
- **Command:** `OMP_NUM_THREADS=1 python3 -I audit/p37/lagscope.py <devpool> <lm6.bin> OUT.json --lags 1-48 --reps 16 --procs 4`
- **Rule (fixed now):** lag L is **in the clue-free scope** if and only if at least **12 of 16** windows are exact
  (97/97) **and** at most **2 of 16** are "above" (a wrong text scoring at least as high as the truth). The scope is
  the set of lags meeting the rule, whatever its shape. No other input decides it.
- **Use:** the scope is a property of the cipher and the language model at 97 letters, not of K4. It is the only lag
  range a future autokey line may search. Steps 2–4 need Tyler's decision (§6).

## 5. Proposed steps 2–4 (not started)
2. **Solver v3** covering the step-1 scope (AZ/KA, three modes). New calibration on development data only. Measure
   its false-O3 cost on P34-B-style negatives and the P36 rivals, since more lags mean more chances to fit noise.
3. **New freeze and sealed acceptance set `a2`.** Tyler builds it on a computer Claude Code cannot access. P33's
   standards apply, plus the P36-ext near-rival set.
4. **P35-exploratory**, only with Tyler's authorisation: one blind run of the frozen v3 on K4 ciphertext. Evidence
   standard fixed in advance:
   - a complete 97-letter key witness and readable English;
   - one post-freeze comparison with the 24 published letters, with its chance-match probability computed;
   - the result labelled exploratory unless a historical source appears.

## 6. Decision for Tyler
Open the clue-free autokey line (steps 2–4)? It costs a new solver version, about a day of compute and a second
sealed build by Tyler. Step 1 is cheap and runs either way. The frozen v2 and the `a1` benchmark are untouched.
