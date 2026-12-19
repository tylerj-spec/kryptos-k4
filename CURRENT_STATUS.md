# Current K4 research status — 19 December 2026

**No verified K4 plaintext solution. R106 phase 2 V1 finished with DEV_NO_POWER_V1 and an independent code-path recount; the second and final development version is registered and being implemented. P35 cross-host runtime proof, production adapters and guarded workflow are merged. Exact-model transfer proof, scoped different-model adoption and actual restricted readers remain required before target access.**

The last actual K4 recovery attempt remains R127: the primary chosen before evaluation matched **5/24** known positions. R129 made that match-count result **INCONCLUSIVE**, and the owner closed that lead on 5 December. It has not been reopened. The new synthetic results do not increase the number of recovered K4 letters. See [audit/PLAINTEXT_PROGRESS.md](audit/PLAINTEXT_PROGRESS.md).

## Current evidence and work

| Work | Verified state | Next action |
|---|---|---|
| P33 a1 independent acceptance | Answers #174 and reveal #177 merged. Original pooled/family gates met: 174/200 correct confident labels; 150/200 literal exact texts. O3 33/40 identified, 23 literal exact, 24/33 registered exact among correct identifications. Zero flagged contamination cases; every retained witness valid | Preserve tested scope; no tuning on this set |
| P38 x2 independent rivals | 2/50 confidently false O3 readings, both reset-feedback controls; 48 abstentions, zero equivalent readings. Correct prefixes and incorrect endings | Require one coherent complete 97-letter text, every lag block and no repairs; confidence or re-encryption alone is insufficient |
| R105 fresh-text audit | COMPLETE: #176 registration, #179 all-answer freeze, #180 separate reveal. 44/50 at least 90 correct, 33/50 at least 95, 21/50 exact; all 80 complete witnesses; all unchanged bars pass | Preserve the five high-scoring misses and the limited supplied-parameter/text scope |
| Original R105 replay | COMPLETE: every non-timing result matches; 42/50 at least 90, 31/50 at least 95, 17/50 exact, original time guard unchanged | Retain provenance and original recording limitations |
| R106 phase 1 | **FEASIBLE_FOR_DEVELOPMENT, merged #186 / L224.** All 10,000 proposed scores, stream/decision histories, 740 retained/final witnesses and 30 oracle records agree in the separate recount. Max projected 100,000-move case: 4.526 s versus the fixed 45 s bar | Preserve the complete result; this establishes correctness/cost, not unknown-alphabet recovery power |
| R106 phase 2 V1 | **DEV_NO_POWER_V1, merged #189 / L225.** 2.5 million proposals; 0/10 positives at 90/97 or exact. All 5,565 retained witnesses and evaluation agree in the independent code-path recount | Preserve the verified negative; no method exclusion, concealed-panel consumption or K4 input |
| R106 phase 2 V2 | Prospective registration #192 merged before implementation. Fixed conditional repair after each B swap versus an equal-work joint-walk diagnostic; 21,620,000 proposals total, unchanged 60 s/case and 1,800 s overall caps | Current author/recount agents own source work; review and remotely freeze before the one actual job. No third development version |
| P35 exploratory O3 | Core #185, exact cross-host materialization #190, admission/custody/production/evaluation adapters #191 and guarded production workflow #193 merged. Actual target plan/readiness/execute files are absent | Finish one exact-model producer/fresh-host restore proof, final registration/pins, actual scoped different-model review and restricted readers before target access |
| P39 historical operations | K1/K2 worksheet reproductions and CP procedure reviewed; no distinct new K4 construction established | Preserve qualified source/error-channel evidence; no unsupported cipher sweep |
| K5 intake | Approved filtered official-source check completed 19 Dec; no authenticated K5 ciphertext found | Keep R133 waiting for authenticated provenance; repeat only the approved intake procedure |
| Historical batch B / R114 / S123 | Narrow R105 verification complete; broader claim/pipeline reviews remain open | Finish the remaining scoped audits; dependent K4 deployment is not cleared by the narrow R105 result |

## Live work and completed jobs (checked 19 December, 18:14 UTC / 12:14 p.m. Central)

- [Claude's original 201-input synthetic deployment](https://github.com/tylerj-spec/kryptos-k4/actions/runs/50514041085) completed successfully at 18:11 UTC. Its detailed artifact result has not yet been independently inspected at this update. It uses a public stand-in plus shuffles, not K4. Do not duplicate or reinterpret it as production-boundary evidence for the corrected launcher.
- [Corrected one-fixture replay](https://github.com/tylerj-spec/kryptos-k4/actions/runs/50516035706) and [preserved-runtime replay](https://github.com/tylerj-spec/kryptos-k4/actions/runs/50516852099) are COMPLETE. Every full eight-family witness and original per-case answer agreed; the scalar score bound passed. Do not rerun them.
- The preserved runtime is tied to artifact `17321690344`, exact outer/inner digests, Linux/amd64 image ID and its replay. Its GitHub retention ends 19 March 2027; absence/expiry cannot be replaced by rebuilding a different image. See `audit/p35/launcher/runtime_50516852099/STORAGE_RECEIPT.json`.
- R106 phase 1 and its recount are finished: 6.266 wall / 5.593 CPU seconds, 69.7 MiB; recount 2.257 wall / 2.122 CPU seconds, 61.1 MiB. Both are COMPLETE. Source/outputs and interpretation are in [r106/PHASE1_REPORT.md](r106/PHASE1_REPORT.md).
- R106 phase 2 V1 joint search, separate conditional baseline, evaluation and independent recount are COMPLETE, zero retries. Joint search: 45.154 wall / 41.545 CPU seconds, 79.0 MiB. The recount independently validates saved states and evaluation; it does not replay all 2.5 million transient proposals. See [r106/phase2/PHASE2_V1_REPORT.md](r106/phase2/PHASE2_V1_REPORT.md). Do not rerun.
- R106 V2 source is actively owned by the current session: `/root/r106_review` authors `r106/phase2_v2/`, and `/root/lm6_recount` independently authors its `recount/` subtree. Only artificial engineering tests have run. The registered 25-case V2 job and evaluation have not started. Do not duplicate implementation or launch from a partial local tree.
- P35 exact runtime cross-host materialization run 50519021398 completed with the required cleanup controls; the first failed attempt 50518462616 is retained. The current `/root/p35_review` agent owns `audit/p35/model_readiness_20261219/` and its new workflow. This source is still under review; no model producer/restorer pair or target phase has started.
- No K4 target process is running from this session. Future coordinators must inspect actual later commits/processes before acting.

The current workspace has a verified public GitHub API read and connected executor. The local Claude CLI and Claude connector are absent, and the connected-browser tool reports no originating browser context. No fresh different-model reader session is established here. The request for Claude's scoped delta review is recorded in #185; same-model reviews are labeled honestly. The private Library custody destination exists, but no target placement seed, identity map or target input bundle has been created.

The completed workspace runs used zero retries. The fresh panel took 574.537 wall / 573.882 CPU seconds and 357.6 MiB; the original replay took 713.021 wall / 711.788 CPU seconds and 447.7 MiB. Both stayed within their separate 1,800-second/2,048-MiB caps. These two solver processes have finished; do not launch duplicates.

- [R105 scoped disposition and full evidence](audit/reviews/R105_SCOPED_DISPOSITION_20261219.md)
- [Acceptance, risks and continuation report](audit/reviews/CONTINUATION_AND_ACCEPTANCE_20261219.md)
- [Rolling queue](audit/ROLLING_QUEUE.md)

**Scheduled follow-through:** a fresh 18:14 UTC lookup reports the existing Kryptos Research Continuation coordinator **paused**, despite the earlier configuration receipt reporting it enabled. Its hourly schedule remains configured, but that is not an active worker or assurance of another run. This session has not resumed it or inferred why it was paused. The current foreground session continues the work described above. See [the observation](audit/CONTINUATION_OBSERVATION_1814_20261219.json) and [runbook](audit/CONTINUATION_RUNBOOK_20261219.md).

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

The [draft implementation](audit/p35/draft_implementation/), [reviewed launcher](audit/p35/launcher/) and [independent score auditor](audit/p35/score_recount_20261219/) now have concrete synthetic deployment evidence. The preserved runtime is available, but its successful replay does not adopt the complete production pipeline. The production integration is now merged; exact-model transfer proof, final round/QA/source pins, restricted-reader access and the scoped different-model review remain required. D-8 already supplies owner authorization once those validity gates hold; no new per-run owner sign-off is required.

A candidate must account coherently for all 97 letters under one derived method/key, meet the frozen evidence requirements, agree with the published positions only in the separate post-freeze check, and be independently reproduced. No plaintext is nominated for external submission. A finite public-claim check found no authenticated public solution in the sources inspected; see [docs/K4_PUBLIC_RELEASE_CHECK_20261219.md](docs/K4_PUBLIC_RELEASE_CHECK_20261219.md).

Older status snapshots remain in Git history; this file replaces their obsolete active-work descriptions.
