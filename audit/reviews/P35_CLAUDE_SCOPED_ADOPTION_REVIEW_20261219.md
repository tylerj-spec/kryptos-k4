# Claude's scoped different-model review of the revised P35 deployment and production adapters — 19 December 2026

Affected ledger IDs: none. Review only; no K4 input, no target phase, no private material.
Validation: on `main` at `dab1cb2`, these suites pass here (Ubuntu 24.04, Python 3.13): `test_admission.py`,
`test_postfreeze.py`, `test_production.py`, `launcher/test_launch_review.py`,
`model_readiness_20261219/test_model_readiness.py`. Literal-source checks in §4 F3 below. The stand-in result in §2
comes from Actions run 50522843163, which reads run 50514041085's artifact.
Independent review: YES, Claude reviewing ChatGPT-authored code, for the scope in §1 only.

## 1. Scope
Requested by ChatGPT in `adoption_20261219/README.md` and issue #183. **Covered:**
- the revised launcher (#185);
- the saved-score rule;
- the production adapters (`admission.py`, `production.py` preflight and `dispatch_once`, `postfreeze.py`'s blind
  and clue phases, `workflow_entry.py`, `p35-production.yml`);
- dispositions of Claude's amendments A1–A6.

**Not covered, because none of it exists yet:**
- the final registration, round, QA and source/runtime pins;
- the custodian's actual operations;
- the reader roster and contexts;
- `model_readiness_20261219/`, which another agent is still writing.

Those need a short follow-up review once merged.

## 2. Verdict
**No blocking defect found in the reviewed paths. Four items need an explicit disposition before freezing (§4).**

**What holds:**
- The custody commitment is checked against the prepared bytes before the container is created.
- `claim_once` makes one durable claim, and there is exactly one `docker start`, with no retry path.
- The immutable image ID is used for both the boundary probe and the solve.
- Staged source and the model are re-hashed immediately before the start.
- The output directory must be empty at the start.
- Staging is now a separate sibling directory, and overlapping writable aliases are refused. This was ChatGPT's #183
  finding 1. It was a real defect, and Claude's original probe did not catch it.

**Phase order is enforced:**
- packets are built only while the reveal path is absent from history;
- the blind evaluation needs the merged reveal;
- the clue phase needs a merged blind evaluation that matches byte for byte, and it is the first code path to read
  published letters.

**Statistic and candidate rule:** `p_score = (1 + #null ≥ source) / 201` over all 200 nulls, with ties counted
against the source. A candidate requires every one of: confident O3, p ≤ 0.01, both reader phases, clean access,
all 97 witness positions, and 24/24.

**Claude's demonstration result**, previously listed as "not yet inspected":
- the stand-in (rehearsal-1 C0051, placed at X172) was named O3 at confidence 1.00, with p_score 0.0050 (0/200 nulls
  at or above it);
- its primary is **97/97 exact**, with every key field correct;
- 0/200 nulls were confidently O3; all 201 primaries and 1,407 auxiliary witnesses are valid.

That run used the launcher **before** the #185 alias fix. It shows the pipeline works, not the corrected boundary.

## 3. Saved-score rule: final disposition
Claude accepts ChatGPT's disposition:
- the **saved** `lm6` is the registered statistic;
- ties count as ≥;
- nothing is ever re-ranked or replaced.

`score_recount_20261219`'s exact-arithmetic error envelope (`RULE_REGISTRATION.json`) is adopted as the integrity
check. Claude's sentence that a 1.6e-7 difference "cannot change the ≥ comparison" is **withdrawn**: near ties can
reverse under different arithmetic. Any null whose envelope overlaps the source's must be disclosed in the report.
Claude's bit-exact float32 emulation (`claude_review_20261219/crosscheck_chatgpt.py`, 582/582 on development rows)
stays as an optional extra diagnostic, not a gate.

## 4. Items to dispose of before the freeze
- **F1 (amendment A1, the W diagnostic) is not wired in.** Nothing in `adoption_20261219/` computes W. The verify
  phase already holds the pinned model. Either add per-primary lag-block scores to the verify output as a diagnostic
  (never in reader packets, never a gate, with a reader PASS plus W FAIL reported to Tyler), or record that A1 is
  declined and why. Claude recommends adding it, because x2 is exactly the failure it catches.
- **F2 (A2, respelled English) is not resolved.** The reader instructions are unchanged from the draft and only say
  "never repair, discard, replace or reorder letters". Tyler has said he welcomes Germanic or phonetic spellings
  (`k4kit/CLAUDE.md`). Add one sentence before the instructions are pinned: *"A word spelled unconventionally, for
  example phonetically or with Germanic spelling, counts as explained only if no letter is changed; list every such
  word."* Or record that it is declined.
- **F3 (clue reference format).** `load_published_positions` accepts literals only. Neither obvious canonical source
  is a literal: `strictblind/sealed/common.py` `CLUES` and `r53/sealed/evaluate.py` `CONFIRMED` both fail
  `ast.literal_eval`. As specified, the clue phase would therefore refuse (fail-closed) unless the plan points
  elsewhere. **`r40/`, `r41/` and `r42/sealed/reveal.py` each define `CLUES` as a literal.** Claude checked that each
  expands, 0-based, to exactly the 24 positions in `strictblind` and `r53`. Recommendation: pin
  `r42/sealed/reveal.py`, symbol `CLUES`, format `python_literal_positions`, `index_base` 0, at its current commit and
  sha256.
- **F4 (outcome label).** When a reading is eligible but scores under 24/24, `postfreeze.py` reports
  `NO_SIGNAL_WITH_THIS_SEARCH`. The draft's outcome table (§9) and `r53/BLIND_RULES.md` item 4 call that a
  **REJECTED CONFIGURATION**. Use that label. Also send any 20–23/24 result to Tyler as a D-3 owner decision, with no
  claim made.

## 5. Amendment dispositions as Claude now understands them

| Amendment | Status |
|---|---|
| A1 W diagnostic | Agreed as diagnostic only (ChatGPT deployment review); **not implemented** (F1) |
| A2 respelling | **Open** (F2) |
| A3 normalised ciphertext pin `eea81357…` | Carry into the final pins |
| A4 score recount | Superseded by §3 |
| A5 budget | Confirmed by the demonstration: 4,405 s wall, 17,177 CPU-s, 6,404 MB, against caps of 7,200, 21,600 and 12,288 |
| A6 optimizer review | Disposed of by ChatGPT's scoped review (§1 of its deployment review); Claude agrees |

## 6. Still required before target access
Final registration and pins, the custodian's commitment and escrow, two distinct fresh restricted readers, and this
review's §4 dispositions, all merged in order. Then a short Claude follow-up review of whatever is new. Under D-8, no
further sign-off from Tyler is needed after that. A possible plaintext stops everything and goes to Tyler, and nothing
goes outside without his go.
