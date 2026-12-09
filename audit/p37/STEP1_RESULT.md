# P37 step 1 result: clue-free lag scope for plaintext autokey at 97 letters (Claude Code, 9 Dec 2026)

**Registered reading (DESIGN.md §4): the clue-free scope is lags 1–34, a single contiguous block of 34 lags.** Every
lag from 1 to 34 has at least 12/16 windows exact and at most 2/16 "above". Every lag from 35 to 48 fails. Synthetic
data only. No ledger, crib or K4 data was read to set the scope.

Affected ledger IDs: none (synthetic; no K4 input)
Validation:
- `apply_step1.py` (committed in `0585d4dc` before the result existed) recounts every lag from the 768 per-window rows
  and checks the run's own summary against the recount.
- A separate inline recount gives the same 34 lags.
- A rerun of lags 27, 35 and 48 (48 windows) reproduces all 48 rows exactly; each window's RNG is keyed by lag and
  repetition.

Independent review: pending

## 1. Run
| Item | Value |
|---|---|
| Script | `lagscope.py` as committed in `6962afeb`; frozen P33 v2 O3 search imported read-only |
| Seed, size | `P37_DEV_SEED_LAGSCOPE`; lags 1–48 × 16 windows = 768 cases; true alphabet and mode given |
| Text | P33 development pool, the six books of PILOT.md §10; all six sha256 values match |
| Model | R59 order-6, sha256 `b1a2a3c7…`, matches `r59/blind/LM_SHA256` |
| Run | 04:03–04:21 UTC, 4 processes |
| Output | `lagscope.json` (sha256 `e7f31502…`), `lagscope.log`, `step1.json` (sha256 `63c3c273…`) |
| Balance | AZ/KA × VIG/VARB/BEAU drawn 115–137 times each |

## 2. Results (exact and above out of 16 windows)
| Lags | Exact | Above | In scope |
|---|---|---|---|
| 1–24 | 16 at every lag | 0 at every lag | yes |
| 25, 26, 27, 28, 29 | 15, 16, 12, 15, 15 | 0, 0, 1, 0, 0 | yes |
| 30, 31, 32, 33, 34 | 15, 13, 12, 13, 13 | 0, 1, 0, 0, 1 | yes |
| 35, 36, 37, 38, 39, 40, 41 | 8, 7, 9, 10, 8, 9, 5 | 3, 4, 3, 1, 2, 2, 4 | no |
| 42, 43, 44, 45, 46, 47, 48 | 8, 9, 8, 7, 5, 8, 2 | 3, 4, 2, 3, 5, 4, 6 | no |

Recoverability falls off just above lag 34. There, about a third of the text is primer, and the order-6 model can no
longer pin it down.

This scope belongs to the frozen v2 search and the order-6 model at 97 letters, with the true alphabet and mode
given. A stronger search or model could extend it. It says nothing about K4.

## 3. Comparison with the frozen v2 menu
- **v2 searches lags 24–33.** That range lies wholly inside the clue-free scope. The crib-derived narrowing removed
  lags 1–23 and 34. It did not add any lag the rule rejects.
- **The upper edge agrees with v2's lag-to-length guard (33/97).** That guard came from K1 being confidently named
  O3, not from K4. The two independent routes land one lag apart.

## 4. What the added lags are worth for K4
The scope was fixed without the ledger. This section reads the ledger only to judge what steps 2–4 could achieve. It
does not generate, select or rank any candidate.

- **Every lag the clue-free scope adds to v2's range is already excluded on K4 for O3's settings.** L188 (R99, crib
  assisted, exact chain criterion) excluded plaintext autokey on K4 at lags 1–23 and 34–47. Its scope covers:
  - every alphabet in R76's tier, with AZ and KRYPTOS as sub-cases (`r99/PREREGISTRATION.md`);
  - all four sign pairs, which include VIG, VARB and BEAU;
  - any primer and any constant.
- **Lags 24–33 are the only part of the scope the published letters leave open.** L188 found lags 24–26 and 30–33
  feasible at chance level and lags 27–29 without a link. That is exactly v2's range.

**Consequence for DESIGN §5:**
- A solver v3 over lags 1–34 has the same chance as the frozen v2 of producing a K4 text that survives the single
  post-freeze 24-letter comparison. Only lags 24–33 can.
- v3 searches 3.4 times as many lags, so it has more chances to fit a confident wrong text. It also needs a new
  calibration, a new freeze and a second sealed build (`a2`).
- Repairing the lag scope does not repair the family selection (DESIGN §3), so any O3 attempt on K4 stays
  exploratory either way.

**Recommendation (Claude Code, for Tyler's decision in DESIGN §6):**
- Do not open steps 2–4. The clue-free repair changes the label on the lag dimension but cannot change what an O3
  search of K4 could find.
- Keep v2 frozen and `a1` as a synthetic benchmark.
- Any O3 attempt on K4 is a P35-level decision under the 7 Dec review: historical justification, independent audits,
  Tyler's authorisation, and the whole-text English standard from P38 (`audit/p38/RESULT_DEV.md` §3).
