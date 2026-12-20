# R137 (P35-exploratory, attempt 2) preregistration: O3 on K4 with the frozen P33 v2 solver

Registered 20 Dec 2026 by Claude (Opus 5.5, Claude Code session) for Tyler McGovern, under D-8.
No K4 computation has been done under this registration. It repeats r136, whose single solve stopped INCOMPLETE at its
CPU budget with no output (§0).
Affected ledger IDs: none until a result exists. Then one new row.
Validation: every P35 suite passes on `main` (`audit/p35/adoption_20261219/test_*.py`,
`audit/p35/adoption_package_draft_20261219/test_reader_kit.py`). The admission and plan checks run on the final package.
Independent review: REQUIRED (D-8 item 5). Claude built this package, so the reviewer is Tyler McGovern as a person.
He approves a plain-language summary bound to the exact readiness-core SHA-256.

This file is operative from its first commit. The QA manifest, gate docket, private storage arrangement, production
plan, source manifest, reader roster, review and `READINESS.json` follow in later commits, in that order.

## 0. Why a second attempt
r136 (`r136/RESULT.md`) passed admission, preparation, custody and preflight. Its sole solve (Actions run 50566202882)
was then killed by the registered aggregate CPU cap: 21,600 CPU-s at 5,556 s of 7,200 s wall. The solver had written no
features, answers or logs. No candidate, score, label, reader judgement, reveal or clue comparison exists, and the r136
placement stays unopened. The only fact carried over is cost.

r137 changes only what that cost requires:
- the solve budget (§6, amendment A7);
- fresh attempt-2 claim names;
- a fresh placement seed and a fresh custody file.

The search, inputs rule, primary, signal, readers, order and outcomes are those of r136, word for word.

## 1. Question and label
The search sees only K4's 97 ciphertext letters and 200 shuffles of them. Does the unchanged P33 v2 search produce one
confident O3 reading of K4 that beats the shuffles, reads as English across every lag block, and then agrees with all
24 published letters?

**EXPLORATORY.** The family and its lags 24–33 entered the P33 menu partly because crib-assisted rows left them open
(P37). A positive result is a lead for independent re-derivation, not crib-independent method selection
(`r53/BLIND_RULES.md` item 5). Candidate generation is ciphertext-only.

## 2. Scientific contract
This is unchanged from `audit/p35/DRAFT_PREREGISTRATION_20261219.md` §§1–9, with the amendments in §4.
- **Search:** `audit/p33/solver/run_frozen.py`, exactly as frozen (`PROTOCOL.sha256` `800da488…`, 22-path list
  `be2e9613…`). The full competing classifier is kept, with c\* = 0.50. Model `b1a2a3c7…`.
- **Inputs:** 201 inputs.
  - K4 itself: `r39/ic_gate/k4_ciphertext.txt` (file `2797de14…`, normalised `eea81357…`).
  - 200 Fisher–Yates shuffles from the public null seed `11031d06…9d59`.
  - The custodian places all 201 under opaque IDs from a fresh secret seed. Only the hash commitment is merged before
    the start.
- **Primary:** exactly one per input, the saved `features.jsonl` `cands.O3`. It is never re-ranked, repaired or
  substituted.
- **Blind signal:** both of these must hold.
  - The classifier names O3 with confidence ≥ 0.50.
  - `p_score = (1 + #nulls with saved lm6 ≥ target) / 201 ≤ 0.01`. Ties count against the target, and all 200 nulls
    are used.

  Saved scores are authoritative. The float32-exact recount (`score_recount_20261219`) checks integrity only.
- **Readers:** two fixed readers, each in a fresh claude.ai incognito chat with no project, history, memory or tools.
  Tyler pastes each packet and returns each reply verbatim (`reader_kit.py`).
  - Pass 1: they judge all 201 raw primaries under opaque IDs, as whole text.
  - Pass 2: they judge each lag block of the same frozen reading.
  - PASS needs every one of the 97 letters explained, with no letter changed. Respelled English is allowed and listed
    word by word. Disagreement or ambiguity is not a PASS.
  - Both readers must uphold PASS.
  - A reader saying they recognise a published text is recorded and never invalidates the run. Any access breach does
    invalidate it.
- **W diagnostic:** frozen with the outputs. It never appears in reader packets and decides nothing. A reader PASS with
  a W FAIL is reported to Tyler.
- **Order:** output freeze → whole-text reviews → lag-block reviews → custody reveal → blind evaluation → the single
  published-letter comparison (`r42/sealed/reveal.py` `CLUES`, 0-based). Each step is merged before the next.

## 3. Outcomes (fixed now)

| Result | Label | Action |
|---|---|---|
| Any integrity, isolation, budget or chronology failure | INCOMPLETE / INVALID | Preserve everything; no inference |
| Blind signal or both-reader PASS missing | NO_SIGNAL_WITH_THIS_SEARCH | Ledger row; O3 is not excluded |
| Eligible, all 97 witness positions, 24/24 | CANDIDATE_FOR_INDEPENDENT_VERIFICATION | Stop. Tyler is told first. A different model or person re-derives the reading from method and key. No external submission without Tyler (D-4) |
| Eligible, under 24/24 | REJECTED_CONFIGURATION | At 20–23/24 Tyler is told under D-3; no claim |

A negative excludes nothing: not O3, not its keys, lags, alphabets, feedback laws or error-bearing variants. The search
is heuristic and the family choice is crib-conditioned.

## 4. Adopted amendments
- **A1 / F1:** W diagnostic (`w_diagnostic.py`, T_BLOCK −1.10). Calibration is in
  `claude_review_20261219/CALIBRATION.md`.
- **A2 / F2:** respelled English is allowed when no letter is changed. Readers list each such word.
- **A3:** normalised ciphertext pin `eea81357…`.
- **F3:** clue reference `r42/sealed/reveal.py` `CLUES`, checked equal to both canonical sources
  (`F3_CLUE_SOURCE_CHECK.json`).
- **F4:** REJECTED_CONFIGURATION label and the D-3 flag.
- **F5:** recognising a published text is recorded and does not invalidate the run. An access breach does.
- **A4:** superseded by ChatGPT's saved-score disposition.
- **A5:** budget confirmed by run 50514041085.
- **A6:** optimiser review disposed of in ChatGPT's deployment review §1.
- **A7 (new, attempt 2):** solve budget raised to 16,200 s wall and 64,800 aggregate CPU-s (4 workers × wall). The
  frozen P33 per-case cap of 300 CPU-s bounds any interpretable run at 201 × 300 = 60,300 CPU-s, so this cap cannot
  stop a run that would otherwise count. The production job ceiling becomes 330 minutes, still under GitHub's
  6-hour limit. Claim names change to `…-attempt-2`. The publication-pinned `p35_pipeline.py` is unchanged:
  `admission.py` binds its resource check to the amended budget at runtime. A5's reliance on the 17,177 CPU-s rehearsal
  is withdrawn.

## 5. Roles (Tyler, 19 Dec 2026, replacing ChatGPT's remaining roles)
- **Builder, custodian workspace and operator:** Claude (Opus 5.5), in this session's private cloud workspace.
- **Private custody storage:** the folder `Documents/Kryptos P35 custody` on Tyler's computer, provider
  `owner_device_folder`. It is reached only through the Claude desktop-app link.
  - The private custody file (`P35_r137_PRIVATE_CUSTODY.json`, beside r136's unopened file) is copied byte for byte
    without being opened or shown, then read back. The readback
    SHA-256 must equal the prepared SHA-256.
  - The public escrow receipt carries hashes only.
  - Nobody opens the placement before the reveal phase.
- **Readers:** two different Claude models (Opus 5.5 and Sonnet 5.5), set up by Tyler and recorded with screenshots.
  r137 reuses r136's committed reader roster and captures (`r136/readers/`); those chats are still unused.
  - The Opus reader is the same model as the builder, in a separate chat with no shared context.
  - The Sonnet reader supplies the different-model reading that admission requires.
- **Independent adoption review:** Tyler McGovern, as a person.
- **Earlier history, disclosed:** ChatGPT engineered the production pipeline and reviewed the P35 design. Claude
  reviewed ChatGPT's work twice and wrote fixes F1–F5. No ChatGPT role remains in this round.

## 6. Budgets and runtime
- **Solve (A7):** 16,200 s wall, 64,800 aggregate CPU-s, 12,288 MiB, 4 workers, 0 retries. The 300 CPU-s per-case cap is
  reported, not enforced by a watchdog. A case over it makes the run INCOMPLETE at verification.
- **Other phases** (seconds of wall and CPU each, 1,800 s in total; 2,048 MiB each; 0 retries):

  | Phase | Seconds |
  |---|---|
  | prepare | 120 |
  | preflight | 480 |
  | verify | 600 |
  | whole-text packet | 60 |
  | lag-block packet | 60 |
  | blind evaluation | 180 |
  | clue evaluation | 300 |
- **Runtime:**
  - preserved image `sha256:dd9f369d…` (artifact 17321690344);
  - base `python@sha256:239247b4…`;
  - Python 3.11.18, NumPy 2.2.6;
  - exact model cache key `p35-lm6-b1a2a3c7…-v1`.

## 7. QA allowlist disclosure
The blind QA `solver_inputs` list only repository files that pass the guardrail's clue-word and path checks: the
ciphertext file and 15 of the 22 frozen solver files. The source manifest still pins all 22. The seven left out were
checked by hand.
- **Five files match a clue word only by accident:**
  - `grammar.py`, `builder.py`, `evaluate.py` and `solve33.py` contain only the identifier `clockwise`, the direction of
    a route.
  - `word_model_orth.tsv` is a general 29k-word English list that includes BERLIN, CLOCK, CLOCKS, NORTHEAST and OBERLIN.
- **Two are P33 reveal tooling, named "reveal":** `p33-reveal.yml` and `reveal_check.py`. They are staged with the
  frozen bundle but are not used by the search.

None places a K4 letter or position.

A possible plaintext stops everything and goes to Tyler first.
