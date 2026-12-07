# P33 pilot: development evidence for the freeze (Claude Code, 7 Dec 2026)

**Development data only** (DESIGN §7). Every challenge here was built with a public development seed from the six
development-pool books (R59 non-training texts; sha256 in §10). Nothing here counts toward acceptance, and no K4
file was read. The decisions this evidence supports are recorded in DESIGN §§9.7–9.8 (Amendments 2 and 3) and frozen in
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
Development set 3: 230 challenges, 24 per recoverable family (D1–D4, O3), 20 each of N1, N2, O1 and O2, 30 of N3.
Built with `builder.py --dev-seed P33_DEV_SEED_3 --menu p33-dev-menu-2` from the development pool. Features:
`pilot/dev3/features.jsonl` (solver v2, R59's order-6 model).

**Each family's own solver** (letters correct out of 97; slip rule as in the evaluator):

| Family | n | Exact | ≥ 95 | Median | Exact: error / masked / plain |
|---|---|---|---|---|---|
| D1 | 24 | 17 | 20 | 97 | 4/7, 4/6, 9/11 |
| D2 | 24 | 23 | 23 | 97 | 7/7, 5/5, 11/12 |
| D3 | 24 | 20 | 20 | 97 | 5/5, 5/8, 10/11 |
| D4 | 24 | 16 | 18 | 97 | 3/9, 5/7, 8/8 |
| O3 | 24 | **17** | 19 | 97 | 1/5, 1/3, **15/16** |

(D1 and D4 here are the plain solvers. The classifier takes the best of D1, D1W and D1O, and of D4 and D4O, so the
evaluator's exact counts in §6 are higher.)

O3 went from 1/20 exact (v1, §1) to 17/24, and 15/16 on plain English. Its misses are the error and masked
conditions: one omission (65/97), one Germanic respelling (49/97, then abstained), one misspelling (93/97).

**Classifier choices made on development set 3** (each recorded in `solver/classify33.py`; set 4 was not looked at):
1. *Two nulls.* Calibrated on random letters only (N1/N2), the classifier gave in-menu labels to 7 of 110 negatives
   and to every K3 window: out-of-menu transpositions and Bifid were called D2 (confidence up to 0.97), two Hill
   ciphers and one O2 were called D1 by the word-keyed alphabet search at periods 9–12 (0.57–0.72), and K3 windows
   were called D2 (up to 0.97). Random letters lack English letter frequencies, so a transposition beats them easily.
   With the shuffled-English windows as a second null (a family must beat both), none of the 110 negatives and none
   of the K3 windows receives an in-menu label, and no recoverable member loses one.
2. *D2/D3 nesting.* D3 (turns plus a periodic key) reproduces every D2 member exactly with the key AAAA: D3 − D2 is
   0.000 on 24/24 D2 members and at least 1.73 on true D3. Without nesting all 24 D2 members were labelled D3. With
   it, 24/24 are D2.
3. *O3 read by its order-6 score.* The O3 search maximises quadgrams, so its quadgram score is high on nonsense
   (null −5.525 ± 0.197). Its order-6 score separates cleanly: exact members ≥ −0.87 per letter, random letters
   −1.264 ± 0.016, the highest non-O3 challenge −1.203.
4. *O3 lag-to-length guard* (lag ≤ 33/97 of the text; §8): set 3's answers are byte-identical with and without it.

**Families the solver misses** (not tuned further; recorded for the acceptance reading): word-keyed D1 alphabets the
word search does not reach; D4 with an omission or Germanic respelling; one true D4 solved exactly but outscored on z
by D1's omission variant (the two nulls have different spreads). D4's own stratum is 19/24 confident (79%), just under
the 80% family bar. D4 licenses no K4 run in any case (DESIGN §6).

## 6. Calibration and c*
`solver/CAL.json` = `classify33.py calibrate pilot/dev3/features.jsonl <set 3 truth> CAL.json
pilot/shuffled_features.jsonl` (reproduces byte for byte). Shuffled windows: `solver/make_shuffled.py`, seed
`P33_DEV_SEED_SHUF`, 80 development-pool windows with their letters shuffled, a quarter of them masked.

| Family | Feature | Random letters (N1/N2, n=40): mean ± sd, max | Shuffled English (n=80): mean ± sd, max |
|---|---|---|---|
| D1 | quadgram per quadgram | −5.423 ± 0.054, −5.308 | −5.181 ± 0.081, −4.880 |
| D2 | quadgram per quadgram | −7.758 ± 0.280, −7.183 | −5.702 ± 0.158, −5.386 |
| D3 | quadgram per quadgram | −5.518 ± 0.073, −5.402 | −5.254 ± 0.090, −5.018 |
| D4 | quadgram per quadgram | −5.485 ± 0.070, −5.253 | −5.276 ± 0.083, −5.060 |
| O3 | order-6 per letter | −1.264 ± 0.016, −1.223 | −1.240 ± 0.019, −1.195 |

z_min 4, margin 2, nesting tolerance 0.05, omission penalties (95th percentile of the omission variant's gain on
challenges without an omission): D1 0.159, D4 0.072.

**c\* rule.** It was fixed in the working plan before any development-set-3 answer existed, and is first committed
here. The rule: the smallest value on a 0.05 grid above every in-menu
confidence given to a set-3 negative, and at least 0.5. No set-3 negative received an in-menu label, so
**c\* = 0.50**. Set 4 then tested it once (§7).

At c* = 0.50, development set 3 (`pilot/dev3/evaluation.json`; Wilson 95% intervals):

| Family | n | Confident top-1 | top-1 ignoring confidence | Exact 97/97 | Exact within confident top-1 | Witness valid |
|---|---|---|---|---|---|---|
| D1 | 24 | 21/24 [0.69, 0.96] | 21/24 [0.69, 0.96] | 20/24 [0.64, 0.93] | 20/21 [0.77, 0.99] | 21/24 [0.69, 0.96] |
| D2 | 24 | 24/24 [0.86, 1.00] | 24/24 [0.86, 1.00] | 23/24 [0.80, 0.99] | 23/24 [0.80, 0.99] | 24/24 [0.86, 1.00] |
| D3 | 24 | 21/24 [0.69, 0.96] | 21/24 [0.69, 0.96] | 20/24 [0.64, 0.93] | 20/21 [0.77, 0.99] | 21/24 [0.69, 0.96] |
| D4 | 24 | 19/24 [0.60, 0.91] | 19/24 [0.60, 0.91] | 17/24 [0.51, 0.85] | 17/19 [0.69, 0.97] | 19/24 [0.60, 0.91] |
| N1 | 20 | 0/20 [0.00, 0.16] | 0/20 [0.00, 0.16] | - | - | 0/20 [0.00, 0.16] |
| N2 | 20 | 0/20 [0.00, 0.16] | 0/20 [0.00, 0.16] | - | - | 0/20 [0.00, 0.16] |
| N3 | 30 | 0/30 [0.00, 0.11] | 0/30 [0.00, 0.11] | - | - | 0/30 [0.00, 0.11] |
| O1 | 20 | 0/20 [0.00, 0.16] | 0/20 [0.00, 0.16] | - | - | 0/20 [0.00, 0.16] |
| O2 | 20 | 0/20 [0.00, 0.16] | 0/20 [0.00, 0.16] | - | - | 0/20 [0.00, 0.16] |
| O3 | 24 | 23/24 [0.80, 0.99] | 23/24 [0.80, 0.99] | 17/24 [0.51, 0.85] | 17/23 [0.54, 0.87] | 23/24 [0.80, 0.99] |
| pooled recoverable | 120 | 108/120 [0.83, 0.94] | 108/120 [0.83, 0.94] | 97/120 [0.73, 0.87] | 97/108 [0.83, 0.94] | 108/120 [0.83, 0.94] |

| Condition | n | Confident top-1 | Exact within confident top-1 |
|---|---|---|---|
| error:misspell | 17 | 17/17 [0.82, 1.00] | 15/17 [0.66, 0.97] |
| error:omit | 8 | 5/8 [0.31, 0.86] | 2/5 [0.12, 0.77] |
| error:slip | 8 | 8/8 [0.68, 1.00] | 6/8 [0.41, 0.93] |
| masked:G | 13 | 8/13 [0.36, 0.82] | 7/8 [0.53, 0.98] |
| masked:T | 16 | 14/16 [0.64, 0.97] | 13/14 [0.69, 0.99] |
| plain | 58 | 56/58 [0.88, 0.99] | 54/56 [0.88, 0.99] |

Negatives: 0 of 110 confidently false (one-sided 95% upper bound 2.7%). Family certification on set 3: D1, D2, D3
and O3 meet their own stratum's standard; D4 does not (19/24). Pooled standards: all met (these are development
numbers; they certify nothing).

## 7. Validation (development set 4, `P33_DEV_SEED_4`; not used for any choice)
Development set 4: built like set 3 with its own public seed, 230 challenges, same counts. Its features were computed
while set 3 was being calibrated and were first scored after `solver/CAL.json` and c* were committed (commit
fb2cbe65 and the FROZEN.json draft), once, with `classify33.py answer` and `evaluate.py --c-star 0.5`
(`pilot/dev4/`). Nothing was changed after it.

| Family | n | Confident top-1 | top-1 ignoring confidence | Exact 97/97 | Exact within confident top-1 | Witness valid |
|---|---|---|---|---|---|---|
| D1 | 24 | 21/24 [0.69, 0.96] | 21/24 [0.69, 0.96] | 20/24 [0.64, 0.93] | 20/21 [0.77, 0.99] | 21/24 [0.69, 0.96] |
| D2 | 24 | 23/24 [0.80, 0.99] | 23/24 [0.80, 0.99] | 21/24 [0.69, 0.96] | 21/23 [0.73, 0.98] | 23/24 [0.80, 0.99] |
| D3 | 24 | 19/24 [0.60, 0.91] | 19/24 [0.60, 0.91] | 19/24 [0.60, 0.91] | 19/19 [0.83, 1.00] | 19/24 [0.60, 0.91] |
| D4 | 24 | 22/24 [0.74, 0.98] | 22/24 [0.74, 0.98] | 21/24 [0.69, 0.96] | 21/22 [0.78, 0.99] | 22/24 [0.74, 0.98] |
| N1 | 20 | 0/20 [0.00, 0.16] | 0/20 [0.00, 0.16] | - | - | 0/20 [0.00, 0.16] |
| N2 | 20 | 0/20 [0.00, 0.16] | 0/20 [0.00, 0.16] | - | - | 0/20 [0.00, 0.16] |
| N3 | 30 | 0/30 [0.00, 0.11] | 0/30 [0.00, 0.11] | - | - | 0/30 [0.00, 0.11] |
| O1 | 20 | 0/20 [0.00, 0.16] | 0/20 [0.00, 0.16] | - | - | 0/20 [0.00, 0.16] |
| O2 | 20 | 0/20 [0.00, 0.16] | 0/20 [0.00, 0.16] | - | - | 0/20 [0.00, 0.16] |
| O3 | 24 | 19/24 [0.60, 0.91] | 19/24 [0.60, 0.91] | 16/24 [0.47, 0.82] | 16/19 [0.62, 0.94] | 19/24 [0.60, 0.91] |
| pooled recoverable | 120 | 104/120 [0.79, 0.92] | 104/120 [0.79, 0.92] | 97/120 [0.73, 0.87] | 97/104 [0.87, 0.97] | 104/120 [0.79, 0.92] |
| Condition | n | Confident top-1 | Exact within confident top-1 |
|---|---|---|---|
| error:misspell | 13 | 12/13 [0.67, 0.99] | 11/12 [0.65, 0.99] |
| error:omit | 8 | 3/8 [0.14, 0.69] | 1/3 [0.06, 0.79] |
| error:slip | 6 | 6/6 [0.61, 1.00] | 5/6 [0.44, 0.97] |
| masked:G | 12 | 3/12 [0.09, 0.53] | 3/3 [0.44, 1.00] |
| masked:T | 14 | 14/14 [0.78, 1.00] | 13/14 [0.69, 0.99] |
| plain | 67 | 66/67 [0.92, 1.00] | 64/66 [0.90, 0.99] |

**What set 4 shows**
- **Negatives:** 0 of 110 confidently false, and none received an in-menu label at all. The c* rule holds out of
  sample. Over both sets the count is 0 of 220 (one-sided 95% upper bound 1.4%).
- **Pooled standards:** met (104/120 confident top-1, 87%; exact within 97/104, 93%).
- **O3's own stratum: 19/24 confident (79%), one short of the 80% bar at this size**, with 16/19 exact. All 5 misses
  are hard conditions, and on every other condition O3 is 19/19:
  - two carving omissions: a missing ciphertext letter splits one autokey chain and adds a free letter, which the
    chain DP does not model; the solver chose the wrong lag and abstained;
  - three Germanic respellings: the order-6 model does not read respelled English as English; recovered 46, 59 and
    83 letters, all abstained.
- **D3 19/24** (abstentions under masking and omission) and **D2 23/24**; D1 and D4 meet their bars. D families
  license no K4 run.

**Both development sets together, O3:** confident top-1 42/48 (87.5%; Wilson 95% interval 0.75–0.94), exact within
33/42. At 40 acceptance challenges O3 needs 32. The chance of reaching that is about 0.94 if the true rate is 0.875,
0.86 at 0.85, and 0.59 at 0.80. So the acceptance run can fail O3 on sampling alone. That would be reported as
SOLVER_NO_POWER for O3 under the frozen menu, not argued away.

**Not changed in response to set 4.** Handling an omission inside the O3 chain (about 97 times the present O3 cost,
beyond the 300 CPU-s budget) and a Germanic-aware model are possible v3 work. Doing either now would use set 4 to tune
the solver and leave no clean validation. The rehearsal (PREREGISTRATION §8: 450 fresh challenges, 40 of them O3)
is the next independent look before any acceptance build.

## 8. Anchors (Sanborn's K1–K3; public, not blind)
`solver/anchors33.py` → `pilot/anchors/anchors.json` (K1 63 letters; K2 windows every 34 letters, scored up to the
carving omission; K3 windows every 40 letters), answered with `solver/CAL.json` (`pilot/anchors/answers.json`):

| Anchor | Expected | Answer | Letters |
|---|---|---|---|
| K1 | D1 | D1, confidence 0.997 | 63/63 |
| K2, 9 windows | D1 | D1 in all 9, confidence 0.984–1.000 | 97/97 in 8; 89/89 (all letters before the omission) in the window that crosses it |
| K3, 6 windows | ABSTAIN or OTHER | ABSTAIN in all 6 | — |

Two earlier versions of the classifier failed here, and both failures are why the current rules exist:
- with the random-letter null alone, K3 windows were called D2 (up to 0.97): fixed by the shuffled-English null;
- with both nulls but no length guard, **K1 was confidently named O3** (0.79; 8/63 letters). At 63 letters, an O3
  primer of 24–33 free letters is up to half the text, and its order-6 score is not comparable with the 97-letter
  nulls. The guard (O3 only when lag ≤ 33/97 of the length) is taken from the lag table's identifiable region, not
  from K1. It changes no 97-letter answer: development sets, acceptance challenges and K4 are all 97 letters.

## 9. CPU
Development set 3, 230 challenges, 4 processes on 4 cores (seconds per challenge, all solvers together): median 67.2,
maximum 76.0, against the budget of 300. O3 is most of it (median 46.8); then D1W 9.8, D1O 8.0, D3 0.8, D4 0.9,
D4O 0.7, D1 0.4, D2 < 0.1. Development set 4 (3 processes): median 67.3, maximum 72.0.

## 10. Development pool and contamination check
Development pool: the six R59 development and holdout books, pinned in `r59/corpus/build_corpus.py`:

| Book | sha256 |
|---|---|
| Heart-of-Darkness_219 | `b5aad152564fa9bdd92d71434134a26fbc3146afdeabd6cc7a09e723dfb0a414` |
| The-Adventures-of-Tom-Sawyer_74 | `b1cd5782db259c00bc1a8fbb58238f285e40828cc858c1343f74a0a75157cc91` |
| The-Picture-of-Dorian-Gray_174 | `0c9a2cbf188ca6534c60381b764ac37bf4594b16971aea5cc8263e83b9ce9a05` |
| The-Time-Machine_35 | `0eb70818a4c7e2e04f91be807bad37ca5c1475cd51cec2a7b620c4db2b595ce4` |
| The-War-of-the-Worlds_36 | `0c9bea907452abd6e9a31d9152188ef5007f0e2d3e4a52d7a6a627a37616249f` |
| Treasure-Island_120 | `0fee2fef1b2ffde22e2c962bd8bc2b75ea1ae9b02b3fe85ef08d44f4cc1bb2de` |

None is in R59's training text, so the order-6 model has not seen them. The development sets, truths and shuffled
windows rebuild from these files and the public seeds.

Contamination check (`overlap_check.py`, DESIGN §9.7): development set 3 against R59's training letters shares a
20-letter string in 25 of 230 challenges, the longest run 29 (none flagged; the flag is a run of 40). Against its own
pool, the positive control flags 194 of 230.
