# P33 pre-registration: acceptance run of the unknown-method laboratory (Claude Code, 7 Dec 2026)

**Status: FROZEN** at the commit that adds `audit/p33/PROTOCOL.sha256` (the freeze commit, F).
- No file listed in `PROTOCOL.sha256` changes after F. `reveal_check.py` refuses to score if one does.
- Corrections after F are additive: a new file, never an edit to a listed one.
- Design and history: `DESIGN.md` §§1–9.8. Development evidence for every frozen choice: `PILOT.md`.

**Scope:** synthetic only. No K4 ciphertext, published letter or position is read by the builder, the solver or the
evaluator. A K4 run (P35) is not authorised by this document; §2 says what a result would license.
**Affected ledger IDs:** none.
**Independent review: NONE yet** (one model). ChatGPT's adversarial review (DESIGN §9.6) is still open; it can
add an erratum or a new freeze before the acceptance build, never after it.

## 1. Question
Shown only 97-letter ciphertexts made from fresh English by a seed it never sees, can the frozen solver:
1. name the construction family among D1, D2, D3, D4 and O3, with confidence, or abstain;
2. recover the full plaintext;
3. refuse ciphertexts that are none of them (N1, N2, N3, O1, O2),

at the standards Tyler set on 6 Dec (§6)?

## 2. What a result licenses (DESIGN §6, unchanged)
- **PASS (O3 certified):** a P35 pre-registration for O3 alone on K4 may be drafted. It still needs the audit
  sign-off in the strategy review, and Tyler authorises any K4 run.
- **PASS on D families only:** capability shown on documented constructions. No K4 run, because those families are
  already decided on K4.
- **FAIL:** SOLVER_NO_POWER or NOT_IDENTIFIABLE per family. No inference about K4. The same acceptance set is never
  re-run after a solver change; a new solver version needs a new freeze and a new sealed seed.

## 3. Frozen menu and counts
- **Menu:** `p33-dev-menu-2` in `builder.py` (`MENUS`). The `dev` in the id is historical; the menu is fixed by the
  file hash, not by its name. DESIGN §9.7 lists what changed from menu 1 and why.
- **Recoverable stratum:** D1, D2, D3, D4, O3. **Negative stratum:** N1, N2, N3, O1, O2 (the right answer is
  ABSTAIN or OTHER; any in-menu family at confidence ≥ c* is confidently false).
- **Counts** (`FROZEN.json`; `reveal_check.py` refuses a build with any other counts):

| D1 | D2 | D3 | D4 | O3 | N1 | N2 | N3 | O1 | O2 | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| 40 | 40 | 40 | 40 | 40 | 50 | 50 | 50 | 50 | 50 | 450 |

- **Text pool:** 40 fresh English books drawn by the seed (`fetch_pool.py`, DESIGN §9.5). Text and error conditions
  are drawn at the menu's registered rates.

## 4. Frozen solver `p33-solver-v2`
- **Entry point:** `solver/run_frozen.py`. It refuses to run unless every file in `PROTOCOL.sha256` matches and
  R59's order-6 model matches `r59/blind/LM_SHA256`. It reads `challenges.json` only and writes `answers.json`
  (carrying the protocol hash and the sha256 of the challenges it read) and `solver_log.txt`.
- **Feature solvers** (`solver/pilot33.py`, `solver/solve33.py`): D1, D1W (word-keyed alphabet), D1O (one omission),
  D2, D3, D4, D4O and O3 (exact chain DP, then the order-6 beam and polish; DESIGN §9.7).
- **Classifier:** `solver/classify33.py` with the frozen calibration `solver/CAL.json` (§5).
- **Language data:** `k4kit/data/quad_log10.f32`, `k4kit/data/word_model_orth.tsv` and R59's order-6 model
  (training text from `r59/corpus/build_corpus.py`). No document-search component: a window cannot be looked up.
- **CPU budget:** 300 CPU-s per challenge, all solvers together (development set 3: median 67, maximum 76). A run
  whose largest per-challenge time exceeds the budget is reported as over budget; its answers stand.

## 5. Calibration and c* (development data only)
- `solver/CAL.json` = `classify33.py calibrate` on development set 3 (`P33_DEV_SEED_3`, 230 challenges) with the
  80 shuffled-English windows of `make_shuffled.py` (`P33_DEV_SEED_SHUF`) as the second null. It reproduces byte for
  byte from the committed features (`pilot/dev3/features.jsonl`, `pilot/shuffled_features.jsonl`).
- Rules in the classifier (DESIGN §9.8): a family must beat both nulls by z ≥ 4; D1/D4 and D2/D3 nesting; O3 read
  by its order-6 score; O3 considered only when its lag is at most 33/97 of the text.
- **c\* = 0.50.** Rule, fixed before any development-set-3 answer existed: the smallest value on a 0.05 grid that is
  above every in-menu confidence given to a development-set-3 negative, and at least 0.5. It was then checked once on
  development set 4 (`P33_DEV_SEED_4`), which played no part in calibration (PILOT.md §7). Set 4 results:
  - negatives: 0 of 110 confidently false;
  - pooled: confident top-1 104/120, exact within 97/104;
  - O3: 19/24 confident, one short of its family bar at that size; all 5 misses were carving omissions or
    Germanic respellings.

## 6. Metrics and standards (DESIGN §4 with §9.7's confident top-1; `FROZEN.json`)
A top-1 identification counts only when the named family is right **and** its confidence is at least c*.

| Measurement | Standard |
|---|---|
| Recoverable challenges | ≥ 200 |
| Pooled confident top-1 on recoverable challenges | ≥ 80% |
| Exact 97/97 within the confident correct identifications (pooled) | ≥ 50% |
| Negatives and confusers | ≥ 200 |
| Confidently false classifications among the negatives | ≤ 1 |

**Family certification** (the only route to §2's PASS for a family), in that family's own stratum: n ≥ 25, confident
top-1 ≥ 80% (32/40), exact within the confident correct identifications ≥ 50%, and no N1/N2 challenge confidently
named as that family. Pooled success never certifies a family that fails its own stratum.

Reported with every result: per family, per text condition and pooled, with Wilson 95% intervals; top-1 ignoring
confidence (`top1_any`); top-3; letters ≥ 90, ≥ 95 and exact; abstention; witnesses recomputed by the evaluator; the
one-sided 95% upper bound on the confident-false rate (about 1.9% at 1/250).

Scoring rules for key slips (the scheduled-key reading) and the O1/O2 pair rule are as in DESIGN §9.7 and
`evaluate.py`.

## 7. Procedure (Option L, DESIGN §9.4)
Each step is its own commit on `main`; `reveal_check.py` verifies the order from git history.

| Step | Who | What |
|---|---|---|
| F | Claude Code | Freeze: this file, `FROZEN.json`, `solver/CAL.json`, `PROTOCOL.sha256` (PR, CI, merge). |
| R | Claude Code | Rehearsal (§8): a throwaway seed through the whole flow, revealed at once. |
| A | Tyler | On a computer this session cannot reach: make a 256-bit seed, run `fetch_pool.py` and `builder.py` with the frozen counts, commit `challenges.json` and `truth.sealed` in **one** commit to `audit/p33/acceptance/a1/`. |
| B | Claude Code | `run_frozen.py` on `challenges.json` only; commit `answers.json` and `solver_log.txt` in one commit (PR, CI, merge). |
| C | Tyler | Commit `SEED_REVEAL.txt` (the 64-hex seed) in one commit, after B is on `main`. |
| D | CI | `p33-reveal.yml` runs `reveal_check.py`: order, freeze, protocol hash, counts, seed commitment; only then opens the truth and scores with the frozen c* and standards. Anyone can repeat it from the revealed seed. |
| E | Claude Code | Contamination check (`overlap_check.py`, DESIGN §9.7) against R59's training letters and the development pool; the anchors (§9); the report. Headline metrics are given with and without flagged challenges. |

**Claude Code's commitments while the seed is unrevealed** (DESIGN §9.4): never request attachment of Tyler's
computer; never call any deployment-approval endpoint; never change a build file or the reveal checker after the build
is committed; never feed the acceptance ciphertexts to anything but the frozen solver.

## 8. Rehearsal (positive control of the machinery; does not count)
- Claude Code makes a throwaway 256-bit seed and builds 450 challenges with the frozen counts from the development pool
  (Project Gutenberg is refused by this session's network, so `fetch_pool.py` itself is exercised only on Tyler's
  computer).
- Label `audit/p33/acceptance/rehearsal-1/`; build, answers and reveal commits in that order; `reveal_check.py` must
  pass in CI and score it.
- The rehearsal is **not blind**: Claude Code holds its seed. `run_frozen.py` still reads only the ciphertexts.
- It is development data. If it shows the frozen solver failing the standards, Claude Code tells Tyler before any
  acceptance build. A new solver version would then need a new freeze; no sealed set has been spent.

## 9. Anchors (public; reported separately; not blind)
Sanborn's K1, 97-letter windows of carved K2 and of K3 (`solver/anchors33.py`), answered by the frozen classifier
(PILOT.md §8): K1 D1, 63/63 letters; all 9 K2 windows D1 with every letter recovered (up to the carving omission in
the window that crosses it); all 6 K3 windows ABSTAIN. These were seen before the freeze and shaped two rules (the
shuffled-English null and the O3 length guard), so they are reported as recognition checks, not as evidence. A
solver that mislabels Sanborn's own K2 windows does not proceed to P35, whatever its synthetic score.

## 10. Stop conditions
- `reveal_check.py` fails: nothing is scored; the failure is reported as it stands.
- The rehearsal fails its checks: no acceptance build until the cause is found and, if a listed file must change, a
  new freeze is made.
- A listed file differs from `PROTOCOL.sha256` when `run_frozen.py` starts: it refuses; nothing is run.
- Any sign that the seed, the truth or the acceptance pool reached this session before C: the set is void and
  reported as such.

## 11. Files frozen by `PROTOCOL.sha256`
This file; `FROZEN.json`; `BUILDER_STEPS.md`; `sealing.py`, `builder.py`, `fetch_pool.py`, `evaluate.py`,
`reveal_check.py`, `overlap_check.py`; `solver/lm33.py`, `solver/solve33.py`, `solver/pilot33.py`,
`solver/classify33.py`, `solver/run_frozen.py`, `solver/CAL.json`; and the files they read: `audit/p32/grammar.py`,
`r118/masks118.py`, `k4kit/data/word_model_orth.tsv`, `k4kit/data/quad_log10.f32`, `r59/blind/LM_SHA256` (which pins
R59's order-6 model); and `.github/workflows/p33-reveal.yml`. Check: `sha256sum -c audit/p33/PROTOCOL.sha256`.

## 12. Prediction, recorded before any acceptance challenge exists
From both development sets (PILOT.md §7):
- the pooled standards will be met, and confidently false negatives will be 0 or 1 of 250;
- O3's certification is **uncertain**. Development O3 confident top-1 is 42/48 (Wilson 0.75–0.94). The chance of at
  least 32/40 is about 0.94 at the point estimate and 0.59 at 0.80.
- D3 and D4 may miss their family bars. That licenses or blocks nothing (DESIGN §6).

If O3 is not certified, the result is SOLVER_NO_POWER for O3 under this menu. No K4 run follows from it.
