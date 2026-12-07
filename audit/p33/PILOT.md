# P33 pilot: development evidence for the freeze (Claude Code, 7 Dec 2026)

**Development data only** (DESIGN §7). Every challenge here was built with a public development seed from the six
development-pool books (R59 non-training texts; sha256 in §10). Nothing here counts toward acceptance, and no K4
file was read. The decisions this evidence supports are recorded in DESIGN §9.7 (Amendment 2) and frozen in
`PREREGISTRATION.md`.

## 1. Pilot v1 (menu 1, solver v1): what failed
Development set 1 (`P33_DEV_SEED_1`, menu `p33-dev-menu-1`, 230 challenges), each family scored with its own
solver (letters correct out of 97):

| Family | n | Exact | ≥ 95 | Median | Exact: error / masked / plain |
|---|---|---|---|---|---|
| D1 | 20 | 13 | 13 | 97 | 5/10, 1/2, 7/8 |
| D2 | 20 | 19 | 19 | 97 | 5/5, 2/3, 12/12 |
| D3 | 20 | 12 | 12 | 97 | 2/5, 3/6, 7/9 |
| D4 | 20 | 17 | 17 | 97 | 1/2, 2/4, 14/14 |
| O3 | 20 | **1** | 1 | **11** | 0/5, 0/5, 1/10 |

O3 (plaintext autokey with a keyword primer) was the only decision-stratum family with a solver, and v1 could not
solve it. O1 (running key) gave 66/97 on the one case tried with R59's running-key solver, at a cost too high for the
budget.

## 2. O3: is it identifiable at 97 letters, and at which lags?
**v1 study** (`solver/o3_identifiability.py`, output `pilot/o3_identifiability_v1.json`; seed `P33_DEV_SEED_O3ID`,
8 windows per lag). Started from the truth, the v1 quadgram objective kept it at lags 24–33, but at lags 48–72 it
preferred a wrong text to the truth in every case. Blind, the v1 hill-climb was exact in 5 of 80 cases at lags 24–33
and 0 of 56 at 48–72.

**v2 lag table** (`solver/o3_lagtable.py`, output `pilot/o3_lagtable_v2.json`; same windows; the true alphabet and
mode given, so the table isolates search and objective):

| Lag | v1 blind exact | v2 stage 1 (exact DP) exact | DP wrong but ≥ truth | v2 exact | v2 wrong but ≥ truth (order 6) | v2 median letters |
|---|---|---|---|---|---|---|
| 24 | 2/8 | 8/8 | 0 | 8/8 | 0 | 97 |
| 25 | 2/8 | 6/8 | 2 | 7/8 | 0 | 97 |
| 26 | 0/8 | 6/8 | 2 | 7/8 | 1 | 97 |
| 27 | 1/8 | 5/8 | 3 | 7/8 | 0 | 97 |
| 28 | 0/8 | 5/8 | 3 | 8/8 | 0 | 97 |
| 29 | 0/8 | 5/8 | 3 | 8/8 | 0 | 97 |
| 30 | 0/8 | 6/8 | 2 | 8/8 | 0 | 97 |
| 31 | 0/8 | 2/8 | 6 | 6/8 | 1 | 97 |
| 32 | 0/8 | 5/8 | 3 | 8/8 | 0 | 97 |
| 33 | 0/8 | 2/8 | 4 | 7/8 | 0 | 97 |
| 36 | 0/8 | 1/8 | 7 | 7/8 | 0 | 97 |
| 40 | 0/8 | 0/8 | 8 | 4/8 | 2 | 97 |
| 44 | 0/8 | 0/8 | 8 | 2/8 | 3 | 95 |
| 48 | 0/8 | 0/8 | 8 | 3/8 | 3 | 91 |
| 52 | 0/8 | 0/8 | 8 | 0/8 | 6 | 91 |
| 56 | 0/8 | 0/8 | 8 | 0/8 | 7 | 82 |
| 60 | 0/8 | 0/8 | 8 | 0/8 | 8 | 74 |
| 64 | 0/8 | 0/8 | 8 | 0/8 | 8 | 66 |
| 68 | 0/8 | 0/8 | 8 | 0/8 | 8 | 55 |
| 72 | 0/8 | 0/8 | 8 | 0/8 | 8 | 56 |

- The exact chain DP maximises the quadgram objective, so its misses ("DP wrong but ≥ truth") are failures of the
  quadgram model, not of the search. The order-6 model fixes most of them up to lag 36.
- Lags 24–33: **74/80 exact**. Lags 48–72: **3/56**. From lag 52 the order-6 model itself scores a wrong text at or
  above the truth in most cases: at 97 letters a primer of 52 or more free letters leaves too little ciphertext to
  pin it down.
- **Decision (DESIGN §9.7):** menu 2 keeps O3 at lags 24–33 and drops 48–72 as NOT IDENTIFIABLE with letter
  statistics at 97 letters. This decides nothing about those lags on K4; it means P35 could not test them.

## 3. O1 and O2 become confusers
- O1 (running key from unseen English): R59's frozen running-key solver had 0/20 exact plaintexts on its holdout
  (median 72 pairs correct), so O1 cannot meet the 50% exact standard. O2 has no solver.
- Both stay in the build as **confusers**: the right answer on them is ABSTAIN or OTHER, and an O3 (or any in-menu)
  label at confidence ≥ c* counts as confidently false. That is the test that matters for P35: O3 must not be claimed
  for ciphertexts whose key is other English.
- O1 on K4 was already run blind in R59 (NO SIGNAL), and O2 on named corpora in R135.

## 4. N3: progressive step 13
With step 13 the progressive key repeats every 2m letters, so the "out-of-menu" cipher is a periodic Vigenère (D1)
with a non-word key, and a correct D1 answer would have been scored as confidently false. Menu 2 redraws that one
value; development sets 3 and 4 contained no step 13 and rebuild byte for byte.

## 5. Solver v2 and the classifier (development set 3, `P33_DEV_SEED_3`, menu 2)
TBD_DEV3

## 6. Calibration and c*
TBD_CAL

## 7. Validation (development set 4, `P33_DEV_SEED_4`; not used for any choice)
TBD_DEV4

## 8. Anchors (Sanborn's K1–K3; public, not blind)
TBD_ANCHORS

## 9. CPU
Development set 3, 230 challenges, 4 processes on 4 cores (seconds per challenge, all solvers together): median 67.2,
maximum 76.0, against the budget of 300. O3 is most of it (median 46.8); then D1W 9.8, D1O 8.0, D3 0.8, D4 0.9,
D4O 0.7, D1 0.4, D2 < 0.1.

## 10. Development pool and contamination check
TBD_POOL
