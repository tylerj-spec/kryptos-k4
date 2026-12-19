# Plaintext progress — 19 December 2026

This is the live, plain-language scorecard requested by Tyler: how much actual K4 plaintext recovery has been
demonstrated, alongside the tests that make a recovery claim credible.

**Evaluation material only.** This file contains post-freeze information. Do not mount it into a blind generator
or use its counts, candidate comparisons or exclusions to tune a future search. The binding rules remain
`r53/BLIND_RULES.md`, `audit/FUTURE_TEST_GUARDRAILS.md` and `audit/RESEARCH_CHARTER.md`.

## Current result

**Current confirmed position (5 Dec 2026):** 5/24 known-letter agreement, of inconclusive significance, and no verified K4
plaintext. The R127–R129 plaintext lead is closed (Tyler, after the ChatGPT scoped audit of R120–R129, which reproduced
the saved counts; `audit/reviews/R120_R129_CHATGPT_SCOPED_AUDIT_20261202.md`).

| Question | Current answer | Evidence |
|---|---|---|
| Latest blind attempt on K4 | **R127** (30 Nov 2026): R111's 20 settings, with the validated solver S123, which covers respelled English too | `r127/PREREGISTRATION.md` |
| Known letters in the correct positions for the candidate chosen before checking them | **5/24** | `r127/k4/CLUE_CHECK.json`, `primary.a0` |
| Is that above a matched chance baseline? | **Inconclusive (R129).** The identical search ran on 300 new K4 shuffles. 5 of their top candidates agree with at least 5 letters, and one with 6 (mean 1.63). The chance rate is estimated at 5/300 ≈ 1.7% (95% interval 0.5–3.8%). The registered add-one p₀ = 6/301 ≈ 0.020 lies between the bars (≤ 0.01 above chance; ≥ 0.05 chance). It is not corrected for the project's many K4 tests, so it is not strong evidence. It supersedes R127's p₀ = 1/31, the floor of a 30-shuffle test | `r129/eval/EVALUATION.json`, `primary`; `r129/audit/ERRATUM_1.md` |
| Highest agreement over all 20 frozen K4 outputs, against the same for each null | **5/24; 79 of 300 new nulls reach at least 5** (p = 0.27; R127: 7 of 30). Not unusual | `r129/eval/EVALUATION.json`, `secondary` |
| Was the candidate's language score unusual against the identical search on shuffles? | **No.** 241 of 330 shuffles (R127 and R129) scored at least as highly (rank 242/331), and K4 is below the acceptance threshold | `r127/k4/EVALUATION.json`, `r129/eval/EVALUATION.json` |
| Registered outcome | **NO_SIGNAL** (R127), with the broader solver/pipeline audit still open; the clue agreement's confirmatory test is **INCONCLUSIVE** (R129) | `r127/RESULT.md`, `r129/RESULT.md` |
| Earlier blind attempt | R111 (S105): candidate chosen before checking 1/24; best of its 20 outputs 5/24; no matched baseline | `r111/k4/CLUE_CHECK.json` |
| Did R112–R126 recover new K4 plaintext? | **No.** They are synthetic studies, exact exclusions, or K4 runs stopped at their gates (R125, R126) | Their registrations and results |
| Independently verified K4 solution | **None** | Research charter answer criteria; current audit status |

This is the latest-attempt scorecard, not a claim about the largest historical match from every past search. It
does not establish a rising trend.
- R111's 1/24 and R127's 5/24 come from different solvers and the same family.
- R127's 5/24 cleared its registered chance bar only at the bar's floor. R129's confirmatory extension, 300 more
  shuffles through the identical frozen search, puts its chance rate at about 1 in 60 (p₀ ≈ 0.020): INCONCLUSIVE as
  registered, while the language score and the secondary measure say chance. The line is closed (5 Dec 2026). It is a
  statistically interesting coincidence, not plaintext recovery.

## Capability on practice messages

These figures describe synthetic ciphertexts with known test truth. They are not K4 letter counts.

### 19 December independent acceptance

P33 a1 passed its original frozen acceptance gates after the answers were merged before the seed reveal. Across 200 recoverable cases, the independent recount finds 174 correct confident family labels and 150 literal exact plaintexts. The registered scheduled-key alternative raises overall exact readings to 158; within correct-family identifications it is 157/174, not 158/174. All 250 negatives abstain. The original overlap check flags zero cases and independent scalar equations reproduce every retained witness.

For the O3 autokey family, 33/40 are correctly identified, 23/40 recover the literal plaintext exactly, and one additional scheduled-key reading gives 24/33 registered exact within correct identifications. Exact recovery is 0/5 under the stronger Germanic mask and 0/4 under omissions. These small groups expose limitations, not exclusion of masked/error-bearing K4.

P38 x2's 50 independent near-family cases produced two confidently wrong O3 readings. They match 65/97 and 68/97 synthetic letters, with convincing first 64/66-letter prefixes and broken endings. Both still re-encrypt exactly under their claimed method. This is direct evidence that a growing match count or plausible prefix is insufficient without one coherent complete text and the correct mechanism.

See [the complete independent acceptance and risk review](reviews/CONTINUATION_AND_ACCEPTANCE_20261219.md). No new K4 candidate was generated; the latest actual target result and closed R127–R129 status above are unchanged. P35 has a prospective draft and synthetic-only draft implementation; independent adoption/deployment review is still required.

### 19 December independent S105 validation

| Test | At least 90/97 correct | At least 95/97 correct | Exactly 97/97 correct |
|---|---:|---:|---:|
| Unchanged original R105 replay | 42/50 | 31/50 | **17/50** |
| Fresh reviewer-authored panel, frozen answers before reveal | 44/50 | 33/50 | **21/50** |

Every non-timing original result reproduced. The new panel met all unchanged recovery/separation bars and retained valid full keys and witnesses for all 80 positive/decoy outputs. All 70 planted originals and all result rows were independently checked. Five of six fresh-panel misses nevertheless scored above every decoy, including one with only 6/97 correct letters; score alone is not a certificate.

The [scoped R105 disposition](reviews/R105_SCOPED_DISPOSITION_20261219.md) independently verifies the narrow conditional GO, with B, lag and signs supplied and F = A. It clears only the specific prerequisite for separately registered synthetic R106 development. It does not close broader batch B/R114/S123 review, promote dependent K4 results, or recover a new K4 letter.

### 19 December R106 V1 result and next registered development version (18:14 UTC)

R106 V1 is complete and merged (#189, L225): **0/10 synthetic positives at >=90/97, 0/10 exact**, with no nominations after 2.5 million proposals. A separate implementation verified all 5,565 saved state witnesses, streams/counters and evaluation; it did not replay every transient proposal. The result is **DEV_NO_POWER_V1** and excludes no cipher family. See `r106/phase2/PHASE2_V1_REPORT.md`.

V2 is prospectively registered (#192) and under implementation/source review. It tests fixed conditional repair after B swaps against an equal-work joint walk on the same exposed development set, with 21,620,000 total proposals and unchanged hard resource caps. No actual V2 case or concealed panel has run. No K4 plaintext was generated by either development source work or P35 integration (#190, #191, #193). P35 still needs exact-model transfer proof and actual independent adoption/readers before target access.

### Earlier 19 December R106 engineering and P35 runtime completion snapshot

R106 phase 1 is complete and separately recounted (PR #186, L224). Its 10,000 proposed scores/decisions and 740 retained/final state witnesses agree, and all ten fixed cost projections pass. This is correctness and cost evidence on exposed data, **not a plaintext-recovery percentage**. Phase 2 V1 is separately registered in #187 to measure whether random starts can recover messages when both alphabets are hidden; it has not yet run at this update.

P35's corrected full-model public replay and preserved-image replay both reproduced the old C0051 answer, all eight complete witnesses and the independent score rule. Core work is merged in #185. These are spent-fixture packaging checks, not additional independent acceptance cases and not target results. Final production integration, scoped different-model adoption and actual restricted readers remain required.

The latest actual K4 recovery attempt and its closed status remain unchanged. No K4 plaintext was obtained in these engineering jobs.

### Earlier conditional solver evidence

| R114 task | At least 90/97 correct | At least 95/97 correct | Exactly 97/97 correct |
|---|---:|---:|---:|
| Carter panel, true setting supplied | 167/200 | 133/200 | **90/200 (45%)** |
| K1–K3 panel, true setting supplied | 33/40 | 19/40 | **12/40 (30%)** |
| Full search across 20 settings | 12/12 | 10/12 | **6/12 (50%)** |

These are useful measured capabilities, with source/freshness, sample-size, witness and model-provenance
qualifications in the [28 November review](reviews/R115_R119_CHATGPT_REVIEW_20261128.md).
R114 alone did not independently verify R105's original GO. The separate 19 December audit above now verifies the narrow conditional GO; R114's remaining scope and witness limitations are preserved.

R118 found that one strong respelling substantially hurts both tested solvers. For S105, >=90 recovery changes
from 33/40 to 4/40 and exact recovery from 16/40 to 0/40. One registered telegram-style transformation showed
little observed loss. Both arms supplied the true setting/convention; this is conditional robustness evidence,
not proof that K4 is masked or a full blind masked-search qualification.

**R120–R124 (29 Nov 2026), solver work on respelled text, synthetic.** The portfolio S123 (S105 plus a search under a spelling-aware table, picked by a fixed judge) was developed on development text (R122, R123) and VALIDATED on three books never used in the project (R124, L212). With the true setting supplied, it recovers >= 90/97 for 57/60 unmasked plants (S105: 56), 36/60 under R118's respelling (S105: 9), 32/60 under a new combination of the training operations (S105: 12) and 29/60 under an out-of-library respelling (S105: 9). In a blind 20-cell search it put the true setting on top for 12/12 plants and accepted no null at a threshold fixed beforehand on development data. These are practice-message capabilities, not K4 letter counts. The blind K4 run of S123 (R125) stopped at its gate: both positive controls missed the 90-letter bar (86 and 84/97, true settings found), so K4 was not run. Its re-registration (R126, 8-plant gate) also stopped at the gate (5/8 fully recovered, 6 needed; true setting on top 8/8), so K4 was again not run and the S123 line on K4 is closed pending review. Across all its blind test sets, S123 put the true setting on top 34/34 times and fully recovered (>= 90/97) 24/34. **R127 then passed a gate redesigned after those two failures** (7/8 detected, 6/8 fully recovered; the change was disclosed and approved). So S123's record is not one uninterrupted validation: it includes two failed K4 gates. Its saved outputs keep plaintexts and scores but not keys (`r129/audit/ERRATUM_1.md`). Its full recovery pipeline, and R105 beneath it, await independent review. Until then, no K4 search may depend on it.

## Reporting convention for future work

Every result should open with these three separate answers:

1. **Actual K4 agreement:** on the complete candidate selected by the rule fixed before reveal, how many of
   the 24 known positions agree? If no plaintext was generated, say so.
2. **Demonstrated solver capability:** what fraction of fresh hidden synthetic messages are recovered exactly,
   at >=95/97 and at >=90/97, with valid full witnesses? State which settings, keys or family were supplied.
3. **Coverage gained:** which precise construction and error model were excluded, or remain OPEN? State the
   substantive audit status.

For a registered blind attempt, the complete report additionally records:

| Field | Reporting rule |
|---|---|
| Candidate choice | Freeze the scoring rule and tie-breaking before execution; choose the primary without known-letter information |
| Exact-position agreement | Evaluate after the complete outputs and method/key are frozen and pushed |
| Retrospective maximum | Label separately; report how many outputs were checked; never silently substitute it for the primary |
| Null comparison | Compare the same statistic after the same full search, settings, restarts and budget on registered controls; say "not calibrated" when the required outputs were not retained |
| Full witness | Independently reproduce all 97 ciphertext positions, including primer and state; invalid witnesses cannot enter ranking or calibration |
| Attempt history | Record all versions, candidate counts and budgets; a growing best-ever maximum alone does not demonstrate improvement |
| Whole-text quality | Preserve and assess the raw 97 letters using independently chosen criteria; do not edit text to match clues |
| Review | Distinguish builder replay, partial independent review and substantive different-model/person verification |

Future registrations must specify how null outputs or isolated evaluator results support any proposed
known-position statistic. This convention does not authorize retrospective generation of missing null plaintexts
for R111 or a new target run. Position maps, if reported, stay in the evaluator's records and outside generator
inputs. Published clue information must not become a feedback signal through successive agent prompts.
The same 24 published positions are not a fresh holdout on each round. Matched per-run null calibration does
not by itself correct the project's repeated or adaptive testing history; keep that history and limitation visible.

## What a higher count would mean

A high count on one independently generated, fully specified candidate is worth investigating under the
registered validation procedure. It is not a fraction of the solution completed. A wrong candidate can match
letters accidentally; more attempts can raise the best match; a wrong key in a feedback cipher can spoil many
positions at once. A genuine recovery need not improve one letter at a time.

Do not add matched positions across incompatible candidates. A single method and key must explain them together.
Under the current owner rule, a mismatch rejects that exact key/configuration. Partial matches remain diagnostics.

**All 24 agreeing is a major checkpoint.** Acceptance still requires coherent, independently recovered raw text
at the other 73 positions, a genuinely derived key, exact independent forward encryption and a substantive
different-model/person rederivation. A flexible key fitted to a desired message can reproduce ciphertext without
establishing the intended solution.

Develop improvements using complete synthetic truth; validate them on fresh concealed controls; then evaluate
an independently justified K4 run only after its freeze. This lets the project pursue better recovery while
preserving the quality of the experiment.
