# Current K4 research status — 20 December 2026

**No verified K4 plaintext solution. The P35-exploratory O3 search ran on K4: r136 stopped INCOMPLETE at its CPU cap with no output, and r137 completed with NO_SIGNAL_WITH_THIS_SEARCH (L226). That result excludes nothing. Both one-time P35 attempts are spent. Development rounds R138–R140 (no K4) built a two-permutation solver that recovers one unknown alphabet when the other is known, and showed that searching both free alphabets at once has no funnel at 97 letters (L227–L229). R106 phase 2 V2 (development only, no K4 input): its implementation PR #197 was merged at 17:07 UTC on 20 December; no V2 result is on main yet. No K4 experiment is running; R141 (type B, counts only) completed on 20 Dec (L230).**

The most recent K4 run is R137 (20 December). Its O3 primary (blind ID X067) had classifier confidence 0.0 and p_score 0.726, and both readers failed every one of the 201 texts. In the final comparison it matched 2/24 published letters, a chance-level score: 96 of the 200 shuffles matched at least as many. The earlier R127 primary matched **5/24**; R129 made that result **INCONCLUSIVE**, and the owner closed that lead on 5 December. Neither run recovered any K4 letters. See [audit/PLAINTEXT_PROGRESS.md](audit/PLAINTEXT_PROGRESS.md), [r137/RESULT.md](r137/RESULT.md) and [r136/RESULT.md](r136/RESULT.md).

## Current evidence and work

| Work | Verified state | Next action |
|---|---|---|
| P33 a1 independent acceptance | Answers #174 and reveal #177 merged. Original pooled/family gates met: 174/200 correct confident labels; 150/200 literal exact texts. O3 33/40 identified, 23 literal exact, 24/33 registered exact among correct identifications. Zero flagged contamination cases; every retained witness valid | Preserve tested scope; no tuning on this set |
| P38 x2 independent rivals | 2/50 confidently false O3 readings, both reset-feedback controls; 48 abstentions, zero equivalent readings. Correct prefixes and incorrect endings | Require one coherent complete 97-letter text, every lag block and no repairs; confidence or re-encryption alone is insufficient |
| R105 fresh-text audit | COMPLETE: #176 registration, #179 all-answer freeze, #180 separate reveal. 44/50 at least 90 correct, 33/50 at least 95, 21/50 exact; all 80 complete witnesses; all unchanged bars pass | Preserve the five high-scoring misses and the limited supplied-parameter/text scope |
| Original R105 replay | COMPLETE: every non-timing result matches; 42/50 at least 90, 31/50 at least 95, 17/50 exact, original time guard unchanged | Retain provenance and original recording limitations |
| R106 phase 1 | **FEASIBLE_FOR_DEVELOPMENT, merged #186 / L224.** All 10,000 proposed scores, stream/decision histories, 740 retained/final witnesses and 30 oracle records agree in the separate recount. Max projected 100,000-move case: 4.526 s versus the fixed 45 s bar | Preserve the complete result; this establishes correctness/cost, not unknown-alphabet recovery power |
| R106 phase 2 V1 | **DEV_NO_POWER_V1, merged #189 / L225.** 2.5 million proposals; 0/10 positives at 90/97 or exact. All 5,565 retained witnesses and evaluation agree in the independent code-path recount | Preserve the verified negative; no method exclusion, concealed-panel consumption or K4 input |
| R106 phase 2 V2 | Prospective registration #192 merged before implementation. Fixed conditional repair after each B swap versus an equal-work joint-walk diagnostic; 21,620,000 proposals total, unchanged 60 s/case and 1,800 s overall caps. Claude's source review found no blocking defect, and search and recount agreed on a full-size artificial case (#199, #200) | PR #197 (head `275f54b9`) merged 17:07 UTC, 20 Dec. A relayed handoff says the one registered V2 attempt started at 18:28 UTC in the executor's environment; no result or freeze is on main as of 19:45 UTC. When it posts: check it against its registration, then a different-model recount. No third development version. R140 (L229) predicts no blind recovery for this joint core |
| R138–R139 two-permutation solver (development, spent panels, no K4) | **L227, L228.** One word-model solver (`r138/wpt.cpp`) covers the RX2-O two-rotor and two free alphabets with a Gromark key. Objective check passes (1/48, 0/20 cases with a wrong one-swap neighbour at or above the truth). With one permutation supplied: true A 47/48 and 19/20; true B 45/48 (cell rule fails; the misses are 92–94/97 objective near-misses) and 20/20. Both unknown: 0/20, best 17/97 | The conditional stages are done; no third version. The joint stage is the open problem; see R140 |
| R140 joint-search funnel diagnostic (development, spent panels, no K4) | **JOINT_NO_FUNNEL, L229.** Started from the true pair with 8–10 of 26 entries displaced per permutation (35–47% of letters right), the frozen solver returned in 4/136 runs and usually fell back to chance level; at k = 10, 0/68. The objective recognises the truth but does not reward partial correctness | Local search over two free permutations at 97 letters is closed as a route (`docs/CIPHER_TYPES_TESTED.md` §17 item 1, the RX2-O joint line, deferred S3). Families with one structured and one free alphabet stay searchable with the conditional solver. No exclusion |
| P35 exploratory O3 | **EXECUTED; NO_SIGNAL_WITH_THIS_SEARCH, L226.** The adopted files are in `audit/p35/adoption_20261219/` (`PRODUCTION_PLAN.json`, `READINESS.json`, `production.py`, `workflow_entry.py`). Tyler approved each readiness core before any target access: r136 `666b7044…` and r137 `1e20e90b…`. r136 stopped INCOMPLETE at 21,600 CPU-s with no output. r137 completed: the solve took 3,398 s and 13,315 CPU-s, verify passed, the outputs were frozen, both readers judged all texts, the custody reveal was made and the clue check ran last | Both one-time claims are spent; do not rerun this search. A new K4 run needs its own registration, readiness-hash approval and the G3a reject check. Merge nothing to main during a phase window: a moved main spends the claim (`audit/reviews/R137_READINESS_CLAUDE_CHECK_20261220.md` §3) |
| P39 historical operations | K1/K2 worksheet reproductions and CP procedure reviewed; no distinct new K4 construction established | Preserve qualified source/error-channel evidence; no unsupported cipher sweep |
| Historical devices (F4) | M-94 with its 25 documented disks was EXCLUDED under its registered settings by R130 (L218). The M-138-A strip cipher and wheel ciphers with unknown disks are recorded as untestable at 97 letters, because free alphabets absorb the cribs (`audit/reviews/F4_HISTORICAL_DEVICES_CATALOGUE_20261205.md`) | Do not repeat; ranks 2–3 of the catalogue remain for later |
| K5 intake | Approved filtered official-source check completed 19 Dec; no authenticated K5 ciphertext found | Keep R133 waiting for authenticated provenance; repeat only the approved intake procedure |
| Historical batch B / R114 / S123 | Narrow R105 verification complete; broader claim/pipeline reviews remain open | Finish the remaining scoped audits; dependent K4 deployment is not cleared by the narrow R105 result |

## Live work and completed jobs (checked 20 December, 19:45 UTC / 1:45 p.m. Central)

- No K4 target process is running. r137 is terminal, and its records and receipts are merged in `r137/`.
- PR #197 (R106 V2) is merged; its single registered execution belongs to the executor named in its readiness
  record. Do not duplicate its implementation or launch a second attempt.
- Do not rerun these completed jobs:
  - R106 phase 1 and its recount ([r106/PHASE1_REPORT.md](r106/PHASE1_REPORT.md));
  - R106 phase 2 V1 ([r106/phase2/PHASE2_V1_REPORT.md](r106/phase2/PHASE2_V1_REPORT.md));
  - the P35 synthetic deployment and replays (runs 50514041085, 50516035706 and 50516852099).
- The preserved P35 runtime is tied to artifact `17321690344`. Its GitHub retention ends 19 March 2027, and an expired
  artifact cannot be replaced by rebuilding a different image (`audit/p35/launcher/runtime_50516852099/STORAGE_RECEIPT.json`).
- On identical, deterministic work, r136's hosted runner used at least 1.62× r137's CPU time. Future budgets should allow
  for that spread between runners.
- Future coordinators must inspect actual later commits and processes before acting.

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

No K4 experiment is registered.
- **Next development step:** when R106 V2's result posts, check it against its registration and recount it with a
  different model.
- **R141 done (L230):** type B, counts only, approved by Tyler (core b09743d3). Progressive key (L13) and any decimal
  stream incl. Gromark (L14) stay excluded with one wrong published letter or one or two carving slips between the runs;
  ciphertext autokey (L17) stays excluded at short and middle lags; nothing above chance. L17's lag range is narrower than
  recorded (see `r141/RESULT.md`).
- **R142 done (L231):** type B, counts only, approved by Tyler (core 92fa5f6f). The two-rotor odometer with one
  sculpture-keyed wiring and one free wiring has no feasible setting on K4 in any mode (one wrong letter or one carving
  slip allowed); independent recount agrees. EXCLUSION_STANDS.
- **R143 done (L232):** type B, counts only, approved by Tyler (core 18be52e8). K3's double rotation (5,000 routes,
  both orders) with K1/K2's periodic keyword substitution and one free alphabet has no feasible setting on K4, with no
  error or one wrong letter; independent recount agrees. EXCLUSION_STANDS.
- **Standing procedure (Tyler, 20 Dec):** `audit/PINNING_PROCEDURE.md` (entropy budget, pinning framework
  `k4kit/pinning/`, SAT backend, outcome semantics).
- **Any new K4 run** needs:
  - a new registration for a historically defensible construction;
  - planted controls;
  - a readiness core approved by Tyler before any target access;
  - the G3a reject check: every produced plaintext is compared with the 24 published letters right after the freeze,
    and anything under 24/24 is rejected (`audit/FUTURE_TEST_GUARDRAILS.md`).
- **Published letters and positions stay out of all search and selection inputs.**

External K4 hypotheses received on 20 Dec (period-29 constraints, rotor-turnover multi-key, cylinder and strip claims, a
K2 tail check) are logged with dispositions in
[audit/reviews/EXTERNAL_HYPOTHESES_INTAKE_20261220.md](audit/reviews/EXTERNAL_HYPOTHESES_INTAKE_20261220.md):
- Period 29 is one of the periods the 24 published letters cannot test (L03).
- The cylinder and strip families are already EXCLUDED (M-94), structurally incompatible (Bazeries), or untestable
  (M-138-A and unknown disks).
- None of these hypotheses is registered.

A candidate must account coherently for all 97 letters under one derived method/key, meet the frozen evidence requirements, agree with the published positions only in the separate post-freeze check, and be independently reproduced. No plaintext is nominated for external submission. A finite public-claim check found no authenticated public solution in the sources inspected; see [docs/K4_PUBLIC_RELEASE_CHECK_20261219.md](docs/K4_PUBLIC_RELEASE_CHECK_20261219.md).

Older status snapshots remain in Git history; this file replaces their obsolete active-work descriptions.
