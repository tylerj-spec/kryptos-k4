# R106 final development version: conditional B moves versus longer joint walks

Date: 19 December 2026. **Prospectively adopted registration; no V2 implementation or execution has occurred.** Source, input, QA, named review and readiness freezes remain separate later requirements. The author has kept V1 result, model and truth contents unobserved while drafting. The exact machine-readable contract is [REGISTRATION.json](REGISTRATION.json). These two files must be committed and pushed before implementation. This document does not approve execution.

This is the **second and final exposed development version** allowed by the [original R106 work order](../../audit/reviews/R106_SYNTHETIC_WORK_ORDER_DRAFT_20261219.md). It asks whether a B change becomes useful after a fixed period of conditional adaptation. Cheap correct updates and the supplied-B prerequisite do not establish that random B has a useful optimization landscape.

## Prospective budget change and paired comparison

V1 and the earlier work-order proposal allocated **100,000 proposals per case**. V2 explicitly replaces that per-case update allocation with **864,800 proposals**, an **8.648-fold increase**, while retaining the same **60 seconds per case** and **1,800 seconds wall/aggregate CPU, 2,048 MiB** for the entire 25-case optimizer job. Both arms, every inner proposal and all retention count against those unchanged limits. The change is prospective and does not amend V1.

There are four trajectories but only **two distinct independently random initial states**. For each start index, make equal-value, separately mutable copies for the primary and diagnostic methods. Fix the trajectory order to primary 0, diagnostic 0, primary 1, diagnostic 1. Preserve all four initial records before the first proposal. Neither arm reads the other's results.

| Per case | Conditional primary | Longer joint diagnostic | Total |
|---|---:|---:|---:|
| Trajectories | 2 | 2 | 4 |
| A swaps | 384,000 | 345,920 | 729,920 |
| Inverse-B swaps | 400 | 43,240 | 43,640 |
| Constant changes | 24,000 | 21,620 | 45,620 |
| Chain-start changes | 24,000 | 21,620 | 45,620 |
| Kernel proposals | **432,400** | **432,400** | **864,800** |
| Acceptance words | 432,400 | 432,400 | 864,800 |

The complete job has **21,620,000 kernel proposals**. Equal proposal counts make a paired algorithm comparison possible; they do not isolate adaptation alone. The methods also differ in B frequency, reheating and selection of the inner best. Wall and CPU timings are reported by arm and stage, including shared case setup separately.

The diagnostic cannot replace the primary winner, supply primary nomination support, rescue a failed primary gate or authorize a third development version. This rule is fixed before either arm runs.

## Exact conditional algorithm

Each primary start first runs **18,000 updates with B fixed**. An 18-slot cycle has 16 A swaps, one constant change and one chain-start change. Temperature decreases linearly from 3.5 to 0.05 over those 18,000 updates. Store the initialization best and final states separately, then initialize the outer current state from its first-on-tie best.

Each start next performs exactly **200 outer blocks**:

1. Copy the complete outer **current** state and apply one uniformly selected inverse-B entry swap. Count and save this immediate state. It has no immediate acceptance decision and consumes no inner acceptance word.
2. Use that state as both inner current and inner best. Keep its proposed B fixed and run exactly **990 conditional updates**, or 55 cycles of the same 16:1:1 schedule. Reheat to 3.5 at each block and cool linearly to 0.05. Inner best includes the immediate B-swapped state; store inner best and inner final separately.
3. Consume one outer acceptance word and compare the inner best against the pre-block outer current. Starting outer temperatures are 3.5 and 30 for starts 0 and 1, each cooling linearly to 0.05 over the 200 blocks.
4. On acceptance, outer current becomes inner best. On rejection, restore every field and cached array of the original outer current. Counters, streams and retained evidence stay advanced. After an accepted worse move, the next block starts from that worse **current**, not the saved global best.

All decisions use the existing integer-score Metropolis formula: accept improvement/equality, otherwise compare `log((word+0.5)/2^32)` with the integer-score difference divided by `10000*T`. Every conditional or joint proposal consumes one acceptance word regardless of its branch. The delayed outer decision supplies the one word for its B proposal. Thus each primary start uses `18000 + 200*(1+990) = 216200` proposals and the same number of acceptance words.

Keep the first state on best-score ties. Track each start's global best across initialization and all evaluated blocks. A block state that improves the global best also beats the pre-block outer current, so its block cannot reject that improvement. The method uses an asymmetric optimized proposal; **no stationary-distribution or detailed-balance claim is made**.

## Exact diagnostic algorithm

Each paired diagnostic start runs one uninterrupted **216,200-update** joint walk. It retains V1's 20-slot cycle: 16 A swaps, two inverse-B swaps, one constant change and one chain-start change. Starting temperatures 3.5 and 30 cool linearly to 0.05. Its proposal and acceptance streams are independent of the primary streams, despite the shared starting state. There is no inner polishing, reheating or extra restart.

For descriptive reporting only, choose the diagnostic's own higher-scoring start-best, lower start index on a tie. Its descriptive nomination requires score at least -4,300,000 and agreement at 90 or more positions with its **other diagnostic** start-best. Neither arm may use the other arm as nomination support, and diagnostic nominations have no promotion authority.

This comparison can reveal a failure of move timing that simple extra joint work does not cure. It may also show both methods overfitting the quadgram score or missing the same basins. Even a diagnostic success with a primary failure remains descriptive.

## Unchanged public cases and fixed dependencies

Reuse the exact 25-case file from [V1](../phase2/PREREGISTRATION.md), source commit `b1f71c11410b3cbbd082ee90384d9211fa59d367`, challenge SHA-256 `99410cf7e26d6e79ae8b35e99cfa840b07fb3633c5867e0e316c7f41e5a06dce`. Case IDs, order, ciphertext, lag and signs remain unchanged. The ten positives, ten operational decoys and five reset-feedback rivals remain in their original denominators. No case is selected from an observed result.

The existing challenge file contains four V1 stream-domain maps. **Preserve those bytes, validate their old schema, and ignore those maps as executable V2 seed inputs.** Derive V2 streams from the new fixed prefix `R106-P2-DEV-v2` and the opaque case ID. The registration fixes every paired, initialization, block, outer and diagnostic domain and the unchanged SHA-256 counter/rejection sampler. Do not regenerate the cases or truth with the new prefix.

The phase-1 kernel, literal reference, quadgram bytes and aggregate wrapper retain their exact existing hashes. Pin Python 3.12.16, NumPy 2.3.5, Linux x86_64/little-endian and one numerical thread. No gauge reduction, word seed, dictionary initialization or known-key warm start is added. Full inherited model-training provenance is unresolved.

V1 outputs, recovered keys, scores and the supplied-B results are not search inputs. **No new S105 call is authorized.** Earlier frozen baselines may be cited descriptively by the evaluator only after V2 answers are frozen. This is exposed development with procedural truth separation, not concealed validation.

## Complete, bounded retention

Save every complete key, derived primer, all 97 ranks, raw plaintext and integer score for the following roles. Full-state rows receive distinct case-global IDs `DNNN:E######`, even when two roles contain identical states. Stream records include domain, words consumed, blocks generated and buffer position. References must point to an already emitted state; final copies must match their declared source states.

| Case file | Required witness rows |
|---|---:|
| `INITIAL_STATES.jsonl` | 4 |
| `PRIMARY_STAGES.jsonl` | 1,204: four initialization best/final records, plus three records for each of 400 outer blocks |
| `FINAL_STATES.jsonl` | 10: each trajectory's best/final, then both arm winners |
| `GLOBAL_IMPROVEMENTS.jsonl` | Every per-start strict global improvement |

The fixed inventory is **1,218 full-state rows per complete case**, before global improvements. A block-local improvement that does not beat its start's global best is represented by block best/final evidence and counters, not another full history row. `OUTER_BLOCKS.jsonl` has exactly 400 rows containing pre/immediate/best/final/post state references, scores, outer decisions, per-stage work and timings. Each row carries only its own two inner stream receipts and cumulative outer-proposal/outer-acceptance receipts, without repeating earlier blocks. It does not embed uncounted duplicate witnesses.

Both arms share a **10,000 emitted full-state-row and 64-MiB cumulative serialized case-output cap**. Count repeated roles and every case-output write, including progress replacements, logs and external resource evidence. Reserve **16 rows and 1 MiB inside those totals** for failure and cleanup. Ordinary writes must stop before exceeding **9,984 witness rows or 63 MiB**. A complete encoded full-state row is at most 16 KiB.

If a pending write would exceed the ordinary allowance, preserve the complete pending event and counters in `RETENTION_LIMIT_FAILURE.json` using that reserved pool, then stop the case and whole job. Do not truncate, drop the just-evaluated improvement, silently skip final records or switch methods. A retention limit is **INCOMPLETE**, never negative recovery evidence. Aggregate answer files contain bound state references and summaries; complete witnesses remain in the case files.

Checkpoint after every 1,000 total case kernel proposals, each outer block and each trajectory. Snapshots carry active stream records and aggregate completed counters only, without cumulative lists of every prior block's streams. Record a pending outer decision while a B proposal's inner adaptation is running. The final `CASE_RESULT.json` carries one map of all **814 distinct stream receipts**: two paired initial, four primary initialization, four outer, 800 block-inner and four diagnostic streams. Trajectory summaries reference that map. Local inner acceptances still count when their enclosing block is rejected; they are local algorithm decisions, not claims that every accepted inner state belongs to the final outer path.

## Outcomes and identifiability

Use the original fixed plaintext endpoints 80/90/95/97 and the same recovery requirements: at least **6/10 positives reach 90**, at least **one of two at every lag reaches 90**, and at least **2/10 reach all 97**. Apply these to the primary's highest-scoring start-best only.

Primary nomination requires an integer score of at least **-4,300,000** and agreement at **90 or more positions with the other primary start-best**. Only those two independently initialized primary starts count. Admission to preparation of a separately registered concealed panel still requires at least four correct primary nominations at 90/97, no nominated positive below 90 and no operational-decoy nomination. Every nominated reset rival needs written scope disposition. An exact alternative representation of a rival is not automatically a false plaintext.

A complete primary failure is `DEV_NO_POWER_V2`. Recovery without nomination/rival readiness is `RECOVERY_PASS_VALIDATION_BLOCKED`; passing the fixed primary bars is `DEV_PASS_V2`. Any missing work, failed mandatory check, resource interruption, retention limit or witness disagreement prevents a complete recovery verdict, even if an earlier arm finished.

Report both arms' per-case paired differences, stage score gains, plaintext endpoints, nominations and runtime. A repaired score after B changes is useful only if post-freeze literal recovery supports it. Improvements on wrong plaintexts, decoys or rivals can reveal score overfitting. Two failed arms do not exclude the cipher family or prove that all conditional schedules fail.

Literal planted-key equality is not a success requirement. Unused letters and affine gauges admit equivalent alphabets. For unit `u` modulo 26 and shifts `t,v`, the transformation `a'=u*a+t`, `b'=u*b+v`, `c'=u*c+v-(s1+s2)*t`, `primer'=u*primer+v-s1*t` preserves the mapping. Full plaintext and full forward/inverse witnesses remain the endpoints.

## Resource feasibility, review and order

The phase-1 maximum projected cost of 4.526 seconds per 100,000 proposals scales arithmetically to **39.14 seconds per V2 case**, or about **979 seconds for 25 cases**. A 1.5-times allowance reaches **58.71 seconds per case**. This is a projection from phase-1 measured work, not a V2 timing certificate; nested bookkeeping and the required retention can exhaust the 60-second ceiling.

Use one serial case worker under one controller, in the same aggregate process group. The external per-case watchdog and CPU limit cover startup, model initialization, both arms, all inner updates, output and cleanup. No nested case wrapper may create another accounting group. Preserve a timed-out or interrupted attempt, stop the job and permit no retry, resume, automatic reduction or third version.

Before readiness, freeze meaningful artificial checks under **120 seconds wall/CPU and 1,024 MiB**. They must cover all lag/sign settings, independent rank/score/primer witnesses, paired-array independence, exact schedules and branch-independent draws, immediate-B best selection, best-versus-final roles, accepted-worse next-current behavior, complete rejected-block rollback, ties, temperature endpoints, primary-only nominations, output limits, deliberate watchdog failure and altered-input refusal. These checks use artificial fixtures and perform no registered recovery experiment. Their exact deterministic recipes/counts belong in the source freeze. Repeat the required frozen controls at the beginning of the one measured job, inside its 1,800-second allocation.

Commit and push this registration first. Then publish exact new source/input/model/QA manifests, named source/method review and separate readiness. Run once; freeze and publish the entire successful or failed answer/resource bundle before evaluating recovery. A complete successful answer freeze permits the **separate 300-second/2,048-MiB evaluation** and **separate 300-second/2,048-MiB independent recount**, each with zero retries. These are explicit verification allocations, not optimizer extensions.

The independent recount must verify every saved full witness and scalar score, paired initial states, exact stream consumption and counts, block/retention order, primary nominations and outcome copies. It does not replay every transient proposal or certify unrecorded proposal scores. Its report needs its own subsequently complete resource receipt.

This final version creates no historical-search authority and no solution claim. A concealed test, different-model scientific promotion or historical experiment would require its own adopted plan and evidence. Comparator success cannot reopen the development limit.
