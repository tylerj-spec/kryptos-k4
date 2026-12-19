# Current K4 research status — 19 December 2026

**No verified K4 plaintext solution. P33 independent acceptance passed; P38 exposed a concrete false-positive mechanism. The original and fresh-text R105 audit runs are complete, and the narrow conditional GO is independently verified. P35 has a draft work order and synthetic-only implementation; adoption and different-model review remain required.**

The last actual K4 recovery attempt remains R127: the primary chosen before evaluation matched **5/24** known positions. R129 made that match-count result **INCONCLUSIVE**, and the owner closed that lead on 5 December. It has not been reopened. The new synthetic results do not increase the number of recovered K4 letters. See [audit/PLAINTEXT_PROGRESS.md](audit/PLAINTEXT_PROGRESS.md).

## Current evidence and work

| Work | Verified state | Next action |
|---|---|---|
| P33 a1 independent acceptance | Answers #174 and reveal #177 merged. Original pooled/family gates met: 174/200 correct confident labels; 150/200 literal exact texts. O3 33/40 identified, 23 literal exact, 24/33 registered exact among correct identifications. Zero flagged contamination cases; every retained witness valid | Preserve tested scope; no tuning on this set |
| P38 x2 independent rivals | 2/50 confidently false O3 readings, both reset-feedback controls; 48 abstentions, zero equivalent readings. Correct prefixes and incorrect endings | Require one coherent complete 97-letter text, every lag block and no repairs; confidence or re-encryption alone is insufficient |
| R105 fresh-text audit | COMPLETE: #176 registration, #179 all-answer freeze, #180 separate reveal. 44/50 at least 90 correct, 33/50 at least 95, 21/50 exact; all 80 complete witnesses; all unchanged bars pass | Preserve the five high-scoring misses and the limited supplied-parameter/text scope |
| Original R105 replay | COMPLETE: every non-timing result matches; 42/50 at least 90, 31/50 at least 95, 17/50 exact, original time guard unchanged | Retain provenance and original recording limitations |
| R106 joint development | **Specific R105 synthetic entry prerequisite independently verified** under the prospective decision | Review/adopt [the bounded synthetic work order](audit/reviews/R106_SYNTHETIC_WORK_ORDER_DRAFT_20261219.md); start with measured feasibility, new controls and full keys; no K4 input |
| P35 exploratory O3 | Draft registration plus ChatGPT-authored synthetic-only adapters; 25 bounded engineering checks pass; no new target run | Claude reviews the actual draft code, then adoption fixes actual deployment/image/source/QA pins and all entry gates before target admission |
| P39 historical operations | K1/K2 worksheet reproductions and CP procedure reviewed; no distinct new K4 construction established | Preserve qualified source/error-channel evidence; no unsupported cipher sweep |
| K5 intake | Approved filtered official-source check completed 19 Dec; no authenticated K5 ciphertext found | Keep R133 waiting for authenticated provenance; repeat only the approved intake procedure |
| Historical batch B / R114 / S123 | Narrow R105 verification complete; broader claim/pipeline reviews remain open | Finish the remaining scoped audits; dependent K4 deployment is not cleared by the narrow R105 result |

The completed workspace runs used zero retries. The fresh panel took 574.537 wall / 573.882 CPU seconds and 357.6 MiB; the original replay took 713.021 wall / 711.788 CPU seconds and 447.7 MiB. Both stayed within their separate 1,800-second/2,048-MiB caps. These two solver processes have finished; do not launch duplicates.

- [R105 scoped disposition and full evidence](audit/reviews/R105_SCOPED_DISPOSITION_20261219.md)
- [Acceptance, risks and continuation report](audit/reviews/CONTINUATION_AND_ACCEPTANCE_20261219.md)
- [Rolling queue](audit/ROLLING_QUEUE.md)

**Scheduled follow-through:** the Kryptos Research Continuation coordinator is enabled hourly, with its first next check at configuration set for **11:30 a.m. Central on 19 December**. It follows [the runbook](audit/CONTINUATION_RUNBOOK_20261219.md), checks for Claude's review/work and advances only admissible registered tasks. The [configuration receipt](audit/CONTINUATION_MONITOR_RECEIPT_20261219.json) records the confirmed schedule and unresolved executor inheritance; this is an hourly coordinator, not a continuously running solver.

Workspace processes do not appear as active GitHub Actions. This session used a connected Linux executor; it has not verified a connection to the owner's personal machine or an unlimited persistent worker. Existing CI also replays historical frozen evidence, which is separate from a new K4 experiment.

## What the independent review changed

- P33's original acceptance gates pass, but literal exact recovery is 150/200. The pre-existing scheduled-key alternative yields 158/200 overall and 157/174 within correct-family identifications. Those are different endpoints.
- O3 has zero exact recoveries in the small strong-respelling and omission groups. Arbitrary primers, alphabets, lags and error patterns are not validated.
- All 177 retained a1/x2 witnesses re-encrypt correctly. The two wrong x2 texts demonstrate that this does not establish true plaintext.
- P33's full optimizer is heuristic despite exact conditional DP subproblems. Exit zero and green CI are distinct from a scientific gate pass.
- R102–R105 mathematics were independently checked. R103's unrelated-passage statistic does not prove unique English plaintext; complete English counterexamples are retained.
- The fresh R105 panel generalizes beyond the original Carter pool, but five of six misses still beat every decoy score. A high-scoring output needs independent validation.
- R114's 85/100 versus 70/100 boundary is exactly 15 percentage points under the registered inclusive wording. Preserve the frozen computed FAIL and remaining witness limitations; this does not validate the entire R114/S123 pipeline.

## Next target milestone

The [P35 draft](audit/p35/DRAFT_PREREGISTRATION_20261219.md) fixes one O3 primary, 200 identical-search shuffles, frozen P33 v2, exact keys and 97-position witnesses, whole-message review and a separate post-freeze published-letter check. It is exploratory because of the historical family/lag selection.

The [draft implementation](audit/p35/draft_implementation/) prepares the reviewable engineering work. It is not an adopted execution image or an independent sign-off. Actual launcher/deployment/image pins, independent saved-score recount, operational QA and Claude's different-model review are required. D-8 already supplies owner authorization once those validity gates hold; no new per-run owner sign-off is required.

A candidate must account coherently for all 97 letters under one derived method/key, meet the frozen evidence requirements, agree with the published positions only in the separate post-freeze check, and be independently reproduced. No plaintext is nominated for external submission.

Older status snapshots remain in Git history; this file replaces their obsolete active-work descriptions.
