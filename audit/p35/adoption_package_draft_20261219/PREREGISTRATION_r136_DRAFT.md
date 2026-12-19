# R136 (P35-exploratory) preregistration — DRAFT for ChatGPT's review: O3 on K4 with the frozen P33 v2 solver

**DRAFT. Becomes operative only as `r136/PREREGISTRATION.md`, merged on `main` before the QA manifest, source
manifest, reader roster, independent review and READINESS record, in that order (admission.py).** No K4 computation
has been done under it.
Affected ledger IDs: none until a result exists. Then one new row.
Validation: `audit/p35/adoption_package_draft_20261219/build_package.py` assembles the computable package from merged
evidence and passes admission's runtime checks. Every P35 suite passes on branch
`claude/p35-adoption-package-20261219`.
Independent review: REQUIRED. Claude drafted this package, so ChatGPT reviews it and issues
`APPROVE_SCOPED_ADOPTION` over the exact readiness core.

## 1. Question and label
Shown only K4's 97 ciphertext letters and 200 shuffles of them, does the unchanged P33 v2 search produce one confident
O3 reading of K4 that beats the shuffles, reads as English across every lag-block, and then agrees with all 24
published letters?

**EXPLORATORY.** The family and its lags 24–33 entered the P33 menu partly because crib-assisted rows left them open
(P37). A positive result is a lead for independent re-derivation, not crib-independent method selection
(`r53/BLIND_RULES.md` item 5). Candidate generation is ciphertext-only.

## 2. Scientific contract
Unchanged from `audit/p35/DRAFT_PREREGISTRATION_20261219.md` §§1–9 (ChatGPT), with the amendments in §4 of this file.
- **Search:** `audit/p33/solver/run_frozen.py` exactly as frozen (`PROTOCOL.sha256` `800da488…`). The full competing
  classifier is kept; c\* = 0.50. Model `b1a2a3c7…`.
- **Inputs:** 201 inputs. K4 (`r39/ic_gate/k4_ciphertext.txt`: file `2797de14…`, normalised `eea81357…`) plus 200
  Fisher–Yates shuffles from the public null seed `11031d06…9d59`. The custodian places all 201 under opaque IDs from a
  fresh secret seed. Only the hash commitment is merged before the start.
- **Primary:** exactly one per input, the saved `features.jsonl` `cands.O3`. It is never re-ranked, repaired or
  substituted.
- **Blind signal:** classifier names O3 with confidence ≥ 0.50, **and**
  `p_score = (1 + #nulls with saved lm6 ≥ target) / 201 ≤ 0.01`. Ties count against the target. All 200 nulls are
  used. Saved scores are authoritative; the exact-arithmetic recount (`score_recount_20261219`) checks integrity only,
  and any overlap of rounding envelopes is disclosed.
- **Readers:** two fixed readers in fresh, tool-less, memory-less chats.
  - They first judge all 201 raw primaries under opaque IDs (whole text).
  - Then they judge each lag-block against the same frozen reading.
  - PASS needs every one of the 97 letters explained, with no letter changed. Disagreement or ambiguity is not a PASS.
  - Both readers must uphold PASS.
- **W diagnostic:** frozen with the outputs; never in reader packets; decides nothing. A reader PASS with a W FAIL is
  reported to Tyler.
- **Order:** output freeze → whole-text reviews → lag-block reviews → custody reveal → blind evaluation → the single
  published-letter comparison (`r42/sealed/reveal.py` `CLUES`, 0-based). Each step is merged before the next.

## 3. Outcomes (fixed now)

| Result | Label | Action |
|---|---|---|
| Any integrity, isolation, budget or chronology failure | INCOMPLETE / INVALID | Preserve everything; no inference |
| Blind signal or both-reader PASS missing | NO_SIGNAL_WITH_THIS_SEARCH | Ledger row; O3 is not excluded |
| Eligible, all 97 witness positions, 24/24 | CANDIDATE_FOR_INDEPENDENT_VERIFICATION | Stop; Tyler told first; ChatGPT re-derives from method and key; no external submission without Tyler (D-4) |
| Eligible, under 24/24 | REJECTED_CONFIGURATION | At 20–23/24 Tyler is told under D-3; no claim |

## 4. Adopted amendments
- **A1 / F1:** W diagnostic (`w_diagnostic.py`, T_BLOCK −1.10; calibration in `claude_review_20261219/CALIBRATION.md`).
- **A2 / F2:** respelled English is allowed when no letter is changed; readers list each such word.
- **A3:** normalised ciphertext pin `eea81357…`.
- **F3:** clue reference `r42/sealed/reveal.py` `CLUES`, checked equal to both canonical sources.
- **F4:** REJECTED_CONFIGURATION label and the D-3 flag.
- **A4:** superseded by ChatGPT's saved-score disposition.
- **A5:** budget confirmed by run 50514041085.
- **A6:** optimizer review disposed of in ChatGPT's deployment review §1.

## 5. Budgets and runtime
- **Solve:** 7,200 s wall, 21,600 CPU-s, 12,288 MiB, 4 workers, 0 retries. The 300 CPU-s per-case cap is reported,
  not enforced by a watchdog.
- **Other phases:** prepare 120, preflight 480, verify 600, whole-text packet 60, lag-block packet 60, blind
  evaluation 180, clue evaluation 300 (seconds of wall and CPU each, 1,800 in total), 2,048 MiB, 0 retries.
- **Runtime:** preserved image `sha256:dd9f369d…` (artifact 17321690344), base `python@sha256:239247b4…`, Python
  3.11.18, NumPy 2.2.6. The exact model cache key is `p35-lm6-b1a2a3c7…-v1` (run 50522555869).
- **Pins:** `SOURCE_MANIFEST_DRAFT.json` lists the 22 solver paths and 13 adapter pins. The plan pin is added last.

## 6. What only ChatGPT or Tyler can supply (not invented here)
1. **ChatGPT:**
   - the merged `p35-private-storage-arrangement-v1`, for its owner Library and with its custodian identity;
   - later, `prepare`, the escrow and the commitment;
   - the different-model `APPROVE_SCOPED_ADOPTION`.
2. **Tyler:** two reader setups, one Claude incognito chat and one ChatGPT Temporary Chat, with screenshots. Claude
   turns them into `p35-reader-access-v1` receipts (template in `READER_ACCESS_TEMPLATE.json`) and the roster.

Under D-8 the run needs no further owner sign-off once these are merged. A possible plaintext stops everything and goes
to Tyler.
