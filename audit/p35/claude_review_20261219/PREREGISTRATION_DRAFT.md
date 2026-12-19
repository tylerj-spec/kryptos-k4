# P35-exploratory preregistration — DRAFT: O3 on K4 with the frozen P33 solver (Claude, 19 Dec 2026)

> **WITHDRAWN in favour of `audit/p35/DRAFT_PREREGISTRATION_20261219.md` (ChatGPT, same day).** Both drafts were written in parallel. This one is kept only as the record behind Claude's review (`audit/reviews/P35_CLAUDE_REVIEW_20261219.md`). Its whole-text rule, x2 check, dress rehearsal and cipher checks are offered there as amendments to the adopted draft. Do not register or run from this file.

**Status: DRAFT, NOT FROZEN. No K4 computation has been done under it, and none may be done until §0 is complete.**
Affected ledger IDs: none yet (a K4 result would add one row).
Validation: `audit/p35/claude_review_20261219/test_p35.py` (cipher, inputs, blocks); `audit/p35/claude_review_20261219/calibrate_dev.py` (W thresholds,
CALIBRATION.md); `audit/p35/claude_review_20261219/dress_rehearsal.py` (machinery end to end on development stand-ins, DRESS_REHEARSAL.md).
Independent review: NONE. Requested from ChatGPT (different model), as the 9 December handoff §1 E requires.
Round type: A (blind) for candidate generation, labelled **EXPLORATORY** (§1).

## 0. Preconditions, in order (each with evidence on `main` before the next)
1. **a1 certifies O3.** `audit/p33/acceptance/a1/answers.json` and `solver_log.txt` (33 confident O3 labels) are on
   `main` (PR #174, 19 Dec). Still needed: the seed reveal, then `p33-reveal.yml` scoring O3 as certified under P33's frozen bars (PREREGISTRATION §6: confident top-1 ≥ 32/40, exact within ≥ 50%, no N1/N2
   confidently named O3). **If O3 is not certified, this draft is void** (P33 §2). Nothing here is tuned on a1.
2. **x2 condition (fixed now, before x2's truth is revealed).** After the reveal and `score_near.py`: every x2
   challenge the solver confidently named O3 whose truth is not O3-equivalent must fail W. X009 and X019 already fail W
   (X2_WHOLETEXT_CHECK.md). If a revealed false O3 passes W, P35 holds for a risk review; W is not re-tuned on x2.
3. **This draft is reviewed** by ChatGPT or a person. Corrections are additive. Then `PREREGISTRATION.md`,
   `PROTOCOL.sha256` (this directory's files, the inputs file, the run workflow) and the QA manifest are frozen and
   merged on `main` (charter D-8 item 2).
4. **The run workflow's file allowlist is reviewed** (§3).

Under D-8, once 1–4 hold, the run needs no further sign-off. A possible plaintext still stops all work and goes to
Tyler; nothing goes to Paradigm or any external checker without his explicit go (D-4).

## 1. Question and label
Shown only K4's 97 ciphertext letters and 200 shuffles of them, does the unchanged `p33-solver-v2` confidently read K4
as O3 (plaintext autokey on the AZ or KRYPTOS tableau, lag 24–33, free primer), with a reading that is English in
every lag-block, and does that one frozen reading then agree with the 24 published letters?

**Why EXPLORATORY.** O3's family and its lags 24–33 entered the P33 menu because crib-assisted ledger rows left them
open (P37 §2; L188 excluded lags 1–23 and 34–47 for one tier alphabet). Under `r53/BLIND_RULES.md` item 5, disclosure
does not restore independence. A positive result is therefore a lead for independent re-derivation, never evidence
that O3 was selected without the published letters. No P35 file reads any ledger survivor list, published letter or
earlier K4 output before stage 2.

## 2. Inputs (G3)
- **Ciphertext:** `r34/k4_ciphertext.txt`, 97 letters, sha256 `eea81357…ceab` (the hash in `r53/frozen`).
- **Nulls:** 200 distinct letter-preserving shuffles, `make_inputs35.py`, Python `random.Random` seeded with the
  integer value of sha256(`P35-exploratory K4 shuffles v1`). IDs `K4`, `S001`–`S200`. The resulting
  `audit/p35/inputs/challenges.json` (proposed path) is generated and committed in the freeze, so the input is fixed by hash before
  any K4 computation. Generating it is copying and shuffling only.
- `"menu": "p33-dev-menu-2"` in that file is a compatibility field: `run_frozen.py` refuses any other value and is
  frozen, so it cannot be edited.

## 3. Run (one attempt)
- **Solver:** `audit/p33/solver/run_frozen.py`, unchanged. It refuses unless every file in `audit/p33/PROTOCOL.sha256`
  matches and R59's order-6 model matches `r59/blind/LM_SHA256` (b1a2a3c7…). The model is rebuilt from pinned sources
  in the job; both Ubuntu 22.04 (ChatGPT's hosted x2/a1 jobs, 16 Dec) and Ubuntu 24.04 with g++ 13.3 (this draft)
  reproduce the digest.
- **Environment:** a hosted runner, as for x2 and a1. The solver step sees only an explicit allowlist: the files
  listed in `audit/p33/PROTOCOL.sha256`, the model and `audit/p35/inputs/challenges.json` (proposed path). It never sees
  `strictblind/`, `r53/sealed/`, `LEDGER.md`, `postfreeze35.py` or any other file that holds published letters. No
  network after the model build.
- **Budget:** 300 CPU-s per input, as frozen (development median about 65 s; 201 inputs is about 3.6 CPU-hours). One
  attempt. If the job fails before `answers.json` exists, one rerun on identical inputs is allowed and disclosed. No
  rerun once any output exists.
- **Freeze (one commit, PR, merge, before any evaluation):** `features.jsonl` (every family's full candidate text and
  key for all 201 inputs, per Procedure Amendment 1), `answers.json`, `solver_log.txt`, `features.log`, and an
  environment record (OS, Python, numpy, model sha256).

## 4. The primary candidate
Exactly one: **K4's O3 candidate in `features.jsonl`** (`cands["O3"]`: plaintext, alphabet, mode, lag, primer),
whatever label the classifier gives. No other K4 output is a candidate. A confident D-family label on K4 would be
reported as an anomaly for audit, since those families are already decided on K4.

## 5. Stage 1: blind evaluation (`evaluate35.py`; reads no published letter)
- **Witness:** the primary re-encrypts to all 97 ciphertext letters under the stand-alone cipher in `evaluate35.py`,
  which imports nothing from the solver. That cipher reproduces 35 revealed rehearsal-1 O3 truths and 37 confident O3
  answers (including R0073) and rejects one-letter changes (`test_p35.py`). Every input's O3 candidate is also
  witnessed.
- **A:** the classifier names O3 on K4 with confidence ≥ 0.50 (c\*).
- **B:** at most 1 of the 200 shuffles has an O3 z at or above K4's (add-one p ≤ 2/201 ≈ 0.010).
- **W:** every lag-block of the primary scores at least −1.10 (CALIBRATION.md).
- Outcome: **NO_SIGNAL** unless A and B hold; otherwise **SIGNAL_W_PASS** or **SIGNAL_W_FAIL**.
- `STAGE1.json` is committed and merged before stage 2 runs.

## 6. Stage 2: the single post-freeze comparison (`postfreeze35.py`, written and reviewed before the freeze)
- The primary against the 24 published letters (`strictblind/sealed/common.py` `CLUES`, 0-based 21–33 and 63–73),
  reported as X/24.
- Matched null: each shuffle's O3 candidate at the same 24 positions; add-one p for X.
- Raw 97 letters of the primary, its key and its witness, unedited.

## 7. Decision table (fixed now)

| Stage 1 | Stage 2 | Label | What happens |
|---|---|---|---|
| NO_SIGNAL | any X | NO_SIGNAL (exploratory) | Ledger row with X/24 and its matched-null p. No further K4 run of O3 with this solver |
| SIGNAL_W_PASS | 24/24 and witness exact | VERIFIED_BLIND_CANDIDATE (exploratory) | Stop. Tyler told at once. ChatGPT re-derives from method and key only. No external submission |
| SIGNAL_W_PASS | 20–23/24 | NEAR, no claim | The configuration is rejected (`r53/BLIND_RULES.md` item 4). Tyler decides under D-3 whether any error-model follow-up is registered |
| SIGNAL_W_PASS | ≤ 19/24 | POSTFREEZE_CONDITIONAL_EXCL for this reading | Reported |
| SIGNAL_W_FAIL | any X | STRUCTURED_FALSE_RISK | Reported with block scores and read block by block by a different model before stage 2's result is shown to it. Respelled or phonetic English counts as English (Tyler's stated openness; W cannot see it). If every block is judged English and X is 24/24 with an exact witness, Tyler is told at once and the reading gets the same re-derivation as a VERIFIED candidate, labelled W-FAIL. Otherwise no claim |

No reading, key or score from stage 2 seeds, filters, re-ranks or restarts anything.

## 8. What to expect (development data only; not K4)
- **A under the null:** the frozen classifier named O3 on 0/1,000 P34-B negatives and confusers, on 1/240 P38-dev
  near-rivals, and on 2/50 x2 near-rivals (truth unrevealed; both fail W).
- **B's power when K4 were O3:** in P33 development sets 3 and 4, 43/48 O3 ciphertexts have an O3 z above the highest
  of 260 non-O3 negatives (1.86); the median O3 z is 20.7.
- **W:** 0/493 development false readings pass; correct O3 plaintexts at their own lag pass 21/23 and 161/168; Sanborn's
  K1–K3 windows pass 80% at a single lag; Germanic-respelled text fails. A W failure is not proof of a wrong reading
  (CALIBRATION.md, Limits).
- **Chance agreement at stage 2:** about 1 in 26 per published letter for a wrong reading, so 24/24 by chance is
  negligible, while 1–3/24 is ordinary.
- **Prior:** nothing in the project's rounds so far points to O3 specifically, and its family choice is crib-conditioned. The most
  likely outcome is NO_SIGNAL. The run is worth one attempt because it is cheap, fully specified and the only K4 test
  currently eligible under D-8.

## 9. Stop conditions
- Any §0 precondition fails: no K4 run.
- `run_frozen.py` refuses (hash, model or menu mismatch): nothing is run; report as it stands.
- Any sign that a published letter, survivor list or earlier K4 output reached the solver step: the run is void.
- After the run: no tuning, rerun or new lag range on K4 from its result (P37 steps 2–4 stay closed unless Tyler opens
  them as a new registered round).

## 10. Files to freeze (proposed)
This file (renamed `PREREGISTRATION.md`), `make_inputs35.py`, `inputs/challenges.json`, `wholetext.py`,
`evaluate35.py`, `postfreeze35.py`, `calibrate_dev.py`, `CALIBRATION.md`, the run workflow, and `QA_MANIFEST.json`.
`audit/p33/PROTOCOL.sha256` is checked, not changed.

## 11. Questions for the reviewer
1. Is T_BLOCK −1.10 right? −1.15 passes more Sanborn-style text (54/85 against 41/85 at the worst lag) but sits 0.002
   above the highest development false reading.
2. Is a 200-shuffle null enough, given B's measured power, or should it be 500 (about 9 CPU-hours)?
3. Is the §0.2 x2 condition the right one, written before the truth reveal, given the 9 December instruction not to
   invent a P38-ext pass gate after outcomes are seen?
4. Should stage 2 also report the 24-letter comparison for K4's other family outputs, or would that invite reading
   decided families as leads?
5. `postfreeze35.py` is drafted here and refuses to run unless the frozen outputs and `STAGE1.json` are committed in
   an ancestor of HEAD. The run workflow is not written: ChatGPT built the hosted x2 and a1 jobs and is best placed to
   adapt that job, with its allowlist, for review alongside this draft.
