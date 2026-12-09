# P38: does the frozen O3 label stay specific on near-O3 rival constructions? (Claude Code, 9 Dec 2026)

**Renamed.** Registered as "P36" in commit `57604e87`, before any build or answer. P36 already names the strategy
review's independent-fallback package (`ROLLING_QUEUE.md`), so this package is P38 and its directory `audit/p38/`.
Only the label and paths changed. The rules, scripts' logic and the seed name `P36_DEV_NEAR_O3` are as registered.

**Registered before any P38 ciphertext is built or answered.** Synthetic only. No K4 data, published K4 letters or
positions are read or used. The frozen P33 solver (`p33-solver-v2`, c* 0.50, the 21 files in
`audit/p33/PROTOCOL.sha256`) is used unchanged; nothing in P38 can change it, its thresholds or P33/P34 results.

Affected ledger IDs: none (synthetic; no K4 input)
Validation: scorer self-test on a dry build under a separate seed name (`P36_DEV_NEAR_O3_DRY`, 30 challenges, fabricated
answers): an exact O3 reading is counted as equivalent, a wrong one as false, a label below c* is ignored.
Independent review: pending

## 1. Why
The ChatGPT pre-acceptance review (`audit/reviews/P33_P34_CHATGPT_PREACCEPTANCE_REVIEW_20261207.md`, R5/R6) notes that
P34-B's negatives omit the closest rivals of O3, so its 0/1,000 false O3 labels say nothing about near variants. P38
measures that directly, in two arms:
- **P38-dev** (this registration, Claude Code builds): ten fixed rival constructions. Development data; Claude Code
  knows the constructions, so it is **not** the independent test.
- **P38-ext** (§5): 50–100 ciphertexts whose constructions an independent builder (ChatGPT or Tyler) chooses and keeps
  sealed until the frozen answers are merged. This is the review's R6 test and the one that counts.

## 2. P38-dev constructions
Frozen O3 is plaintext autokey with lag 24–33, a primer as long as the lag, one alphabet (AZ or KRYPTOS) used for plain,
cipher and key, and mode VIG, VARB or BEAU. Each rival changes one thing. Mode and AZ/KA are drawn uniformly as in O3;
primers are English phrases as in O3 (`builder.phrase`).

| Id | Construction | What differs from O3 |
|---|---|---|
| R01 | ciphertext autokey, lag 24–33 | key = earlier **ciphertext** |
| R02 | ciphertext autokey, lag 2–23 or 34–47 | ciphertext key and lag outside the range |
| R03 | plaintext autokey, lag 2–23 | lag below the range |
| R04 | plaintext autokey, lag 34–47 | lag above the range |
| R05 | plaintext autokey, lag 24–33, alphabet keyed by a random English word (not AZ/KA) | alphabet |
| R06 | plaintext autokey, lag 24–33, plain alphabet AZ with cipher/key alphabet KA, or the reverse | mixed alphabets |
| R07 | plaintext autokey, lag 24–33, key letter shifted by a constant m ∈ 1–25 | constant key shift |
| R08 | plaintext autokey, lag 24–33, key letter shifted by s·(i−L), s ∈ 1–25 | progressive key shift |
| R09 | key = p[i−L1] + p[i−L2], L1 ∈ 24–33, L2 = L1 + 1…10 | two-lag feedback |
| R10 | plaintext autokey, lag 24–33, Porta tableau | tableau |

- **Build:** `python3 -I audit/p38/build_near.py --pool <dir with the three r124/data books> --out OUT` (seed name
  `P36_DEV_NEAR_O3`, 24 per construction, 240 challenges, plain English 97-letter windows). The build is
  deterministic from the seed name and pool, and asserts that every ciphertext decrypts back to its plaintext.
- **Text:** the three R124 books used by P34-B (byte-identical to `r124/data/`). The solver was never trained or tuned
  on them. Reusing them keeps P38-dev comparable with P34-B; it is a reason P38-dev is development data.
- **Run:** `run_frozen.py OUT/challenges.json RUN --lm6 lm6.bin --procs 4`, then
  `score_near.py --challenges … --truth … --answers … --out …`. About 70 minutes on 4 cores.

## 3. Scoring (fixed now; implemented in `score_near.py`)
- **Named** = label D1, D2, D3, D4 or O3 at confidence ≥ c* (0.50).
- A named challenge is an **equivalent reading** only if the solver's plaintext agrees with the true plaintext in at
  least **95 of 97** letters. Otherwise it is a **confident false label**.
- A forward-encryption witness is reported but **does not count as evidence**: any O3 claim re-encrypts its own
  decryption exactly, so a witness shows consistency, never correctness.
- **Primary count:** confident false O3 labels among the 240. Secondary: confident false labels of any family, per
  construction; equivalent readings, listed separately.

## 4. Interpretation (fixed now)
| Result | Reading |
|---|---|
| 0–2 confident false O3 labels of 240 | No sign on these rivals that the O3 label loses specificity (development; one-sided 95% upper bound ≤ 2.6% at 2/240) |
| 3 or more | **The O3 label is not specific to the registered family on near rivals.** Recorded as a further P35 blocker: a K4 claim could not rest on the label, and any future solver must be redesigned and re-frozen |

Either way: the frozen solver, c* and every P33/P34 threshold stay unchanged; the per-construction table is reported in
full; results inform only future designs. A construction that produces many *equivalent* readings is reported as
evidence that it overlaps O3 (not a failure).

## 5. P38-ext: the independent near-O3 set (review R6)
**Builder:** ChatGPT or Tyler, not Claude Code. The builder chooses 50–100 out-of-menu constructions, prioritising
neighbouring autokey variants, and English plaintexts from texts of their choice (not Kryptos text). The builder does
not tell Claude Code the constructions until the answers are merged.

1. The builder commits `audit/p38/external/<label>/challenges.json`:
   `{"schema": "p33-challenges-v1", "menu": "p33-dev-menu-2", "n": <count>, "challenges": [{"id": "X001", "ciphertext": "<97 letters A-Z>"}, …]}`
   (the frozen solver refuses any other `menu` value), and `truth_sha256.txt` holding the sha256 of a truth file kept
   private.
2. Claude Code runs only `audit/p33/solver/run_frozen.py` on it and commits `answers.json` and `solver_log.txt` alone,
   merged to `main` before step 3.
3. The builder commits the truth file:
   `{"schema": "p36-ext-truth-v1", "truths": [{"id": "X001", "construction": "<free text>", "plaintext": "<97 letters or null>"}, …]}`.
4. Claude Code runs `score_near.py … --truth-sha256 audit/p38/external/<label>/truth_sha256.txt`, which refuses a truth
   file that does not match the committed hash. The §3 rules apply unchanged.

The builder may include constructions that turn out to be equivalent to O3; the §3 rule scores those fairly. The result
is reported beside P33's `a1` result, not merged into it.

## 6. What P38 cannot show
It does not show that K4 is O3, and it cannot lift the review's P35 blockers (no source-backed construction; a lag range
with crib-assisted provenance). It measures one property of the frozen label: whether it stays specific when the
ciphertext comes from a nearby mechanism.
