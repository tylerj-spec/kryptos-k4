# V2 source/output contract

This file is part of the source freeze; the separately published registration remains authoritative. No actual execution is implied. JSON is UTF-8, sorted keys, compact separators, finite numbers and one trailing LF. JSONL rows use that encoding independently. Full-state rows are at most16KiB.

## Full states and reference semantics

The four witness files are `INITIAL_STATES.jsonl`, `GLOBAL_IMPROVEMENTS.jsonl`, `PRIMARY_STAGES.jsonl`, `FINAL_STATES.jsonl`. A row has exactly the12 registration state fields plus10 metadata fields:

`A,B,b,c,starts,primer,ranks,plaintext,integer_score,L,s1,s2,case,arm,start,event,event_sequence,state_id,global_proposal,block,local_proposal,source_state_id`.

The kernel's default `nomination` field is removed. The explicit list contains12 state fields and10 metadata fields. `state_id` is `DNNN:E######`; sequence is consecutive across all four files in emission order. Reference shape throughout output is `{state_id,integer_score}`. `source_state_id` is null or a strictly earlier row with equal12 state fields AND equal three proposal-coordinate fields. Copies preserve actual state coordinates, so a final current state need not have the last proposal index. The source reference normally stays within one arm/start; diagnostic initial S copies primary initial S.

Events/files and complete counts:

- `initial`:4 rows, primary0/diagnostic0/primary1/diagnostic1, all before any proposal.
- `global_improvement`: variable per-start strict global improvements; never every local inner improvement.
- `initialization_best`, `initialization_final`:2 per primary start, before its blocks.
- `outer_immediate_B`, `inner_best`, `inner_final`:in that order for each block0..199 and primary start; together with initialization roles,1,204 stage rows.
- `final_start_best`, `final_start_state`:each trajectory in primary0/diagnostic0/primary1/diagnostic1 order; then `arm_winner` primary and diagnostic.10 final rows.

Initial coordinates are `(-1,null,-1)`. Primary initialization proposal t is `(t,null,t)`. Immediate B for K is `(18000+991*K,K,-1)`. Its inner t is `(18001+991*K+t,K,t)`. Diagnostic t is `(t,null,t)`. Copies retain these original coordinates. An inner best/final can refer back to the immediate-B proposal.

## Counts, streams and blocks

The common count object has exactly `kernel_proposals,proposal_types,accepted_types,acceptance_words,outer_decisions,outer_accepted,global_improvements`. Type arrays have four integer entries A/B/c/start. Primary accepted B counts are outer decisions; conditional accepts are counted even in rejected blocks. Ordinary diagnostic B accepts are ordinary local decisions. The immediate B proposal consumes no immediate acceptance word. `pending_outer_decisions` is separately0 or1 in progress.

`OUTER_BLOCKS.jsonl`:400 rows, primary0 blocks0..199 then primary1 blocks0..199. Fields are:

`schema="r106-v2-outer-block-v1",case,start,block,swap={u,v},pre_current,pre_global_best,immediate,inner_best,inner_final,post_current,post_global_best,temperature,acceptance_word,accepted,inner_counts,block_counts,cumulative_start_counts,streams,timing_before_summary_write`.

Each of the seven state roles is a `{state_id,integer_score}` reference. On acceptance, `post_current` is the `inner_best` reference; on rejection it is `pre_current`. Next block's `pre_current` equals the previous `post_current`. The first is the initialization-best reference. Global-best references may name an exact retained copy of the first highest-scoring state; compare state plus coordinate, not only event name. They cannot point into the future.

`inner_counts` charges990 conditional proposals; `block_counts` charges that plus the B proposal/outer decision. `cumulative_start_counts` includes initialization and completed blocks. `streams` has `inner_proposals,inner_acceptance,outer_proposals,outer_acceptance`; each value is `{domain,words_consumed,blocks_generated,buffer_position}`. Outer receipts are cumulative, inner receipts are only this block. The literal swap and outer word can be reconstructed without transient inner replay.

`timing_before_summary_write` contains wall/CPU seconds for the block through state retention/decision. Its own serialization and forced checkpoint are additionally timed in the trajectory summary's `block_summary_and_checkpoint_time`. The trajectory and external case observations include both parts.

## Case result and progress

`CASE_RESULT.json`:

`schema="r106-v2-case-result-v1",status="COMPLETE",case,schedule,counts,completed_trajectories=4,pending_outer_decisions=0,initial_refs,starts,arms,streams,paired_setup_timing,model_sha256,new_S105_calls=0,resource_status="PENDING_EXTERNAL_CASE_WATCHDOG",worker_timing_before_result_write,output_accounting`.

`schedule={initialization:18000,blocks:200,inner:990,joint:216200}`. `initial_refs` keys are `primary/0,diagnostic/0,primary/1,diagnostic/1`. `starts` is in that execution order. Every start summary contains `arm,start,counts,best,final,initialization,block_summary_and_checkpoint_time,timing,initial_domain,domain_refs`. Primary initialization contains `{best,final,counts,timing}`; diagnostic initialization and block-summary timing are null. `domain_refs` lists only newly created domains for that trajectory; the paired initial domain is named separately. The final `streams` map has exactly814 unique domain keys and exactly one final receipt for each.

`arms` has `primary,diagnostic`, each with `winner_start,best_state,start_best_refs,agreements_to_winner,nominated,score_threshold_integer=-4300000,agreement_threshold=90,authority`. Authority is `PRIMARY_GATES` or `DESCRIPTIVE_ONLY`. `best_state` names the full `arm_winner` row; `start_best_refs` name the corresponding `final_start_best` rows. Diagnostic support comes only from the other diagnostic start.

`PROGRESS.json` has `schema="r106-v2-progress-v1",case,status,counts,completed_trajectories,pending_outer_decisions,active_coordinates,active_streams,retention_before_checkpoint`. It is overwritten atomically. Only currently active streams appear; completed stream history is not repeatedly copied. The final snapshot has COMPLETE,4 completed trajectories,0 pending and an empty active-stream map. `active_coordinates` describes the last proposed coordinate, not necessarily final current's coordinate.

## Output accounting and case completion

`output_accounting` has `worker_serialized_bytes,external_log_bytes_observed,full_state_rows,reserved_full_state_rows,write_calls,bytes_by_file,writes_by_file`. Byte totals count every serialized write, including replaced progress. Final `CASE_RESULT` includes its own exact serialized size through a bounded fixed-length calculation. Empty file creation is zero serialized bytes. All worker ordinary writes plus observed logs must fit63MiB and9,984 witness rows.

On a retention limit, `RETENTION_LIMIT_FAILURE.json` preserves the complete pending `{file,is_full_state,record}` and complete failure counters/stream map. A generic `FAILURE.json` preserves the source error and counters. Both use reserved capacity and carry self-inclusive output accounting. The worker leaves64KiB of the1MiB reserve for external resource evidence. Neither failure may be promoted.

`RESOURCES.json` is written by the external controller after reaping the worker. Schema `r106-v2-case-resources-v1` includes `status,reason,exit_code,wall_seconds_before_receipt_write,cpu_seconds_before_receipt_write,aggregate_peak_rss_mb,wait4_peak_rss_mb,samples,sample_interval_s=.02,worker_pid,controller_pid,expected_pgid,observed_pgids,unexpected_descendants,cleanup,budget,command,workers=1,numerical_threads=1,retries=0,worker_output_accounting,external_log_bytes,resource_serialized_bytes,case_output_cumulative_bytes`. Its exact size and cumulative count include the resource file itself. Normal completion cannot use the reserved witness pool. Interrupted workers without a final counter have null accounting and remain INCOMPLETE.

The controller then measures wall/CPU again AFTER resource serialization/fsync. Its root `CASE_RESULTS.json` completion row has `schema="r106-v2-case-completion-v1",case,status,reason,wall_seconds_including_resource_write,cpu_seconds_including_resource_write,resource_sha256,case_output_cumulative_bytes,resource_serialized_bytes,worker_result_sha256`. The worker-result SHA is added only after successful completion. Both resource and post-write completion must pass60 seconds. A resource file prepared just before a deadline cannot override a failed post-write observation. Wrapper resources include all controller work.

## Root bundles, gates and later evaluation

Complete joint output has exactly283 files:25 times the11 declared case files; root `STARTED.json,CONTROLS.json,PROGRESS.json,CASE_RESULTS.json,ANSWERS.json,JOB_RESULT.json`; outer `joint_ATTEMPT.json,joint_resources.json`. Root answers contain50 case/arm summaries and saved-state refs, without duplicate full witnesses. Root case results contain completion metadata, not repeated814-stream maps. Root counts are `completed_cases,completed_trajectories,kernel_proposals,acceptance_words,proposal_types,outer_decisions,full_state_rows,arm_winners,new_S105_calls`. Expected fixed totals25,100,21620000,21620000,[18248000,1091000,1140500,1140500],10000,variable,50,0.

`CONTROLS.json` records the fixed20-setting artificial miniature schedule18 initialization/2 blocks/18 inner/56 joint,4480 proposals and80 initial states. Exact counts/recipe are in `controls3.py`; the model table is artificial `index%997-1100`, never the registered model. Control retention is in memory, with only the full count receipt published.

Readiness path is `r106/phase2_v2/RUN_READINESS.json`, schema `r106-v2-readiness-v1`, status `APPROVED_FOR_ONE_FINAL_V2_JOB`. It binds registration commit, actual `source_commit`, `SOURCE.sha256,INPUTS.sha256,TRUTH.sha256` digests, `review={decision:APPROVE_FINAL_V2_SOURCE,source_commit,commit,path,sha256,reviewer,reviewer_model_or_person,independence}`, and fixed `method_review={commit,path,sha256}`. Registration→source→review→readiness are distinct ancestry stages. A Markdown review is pinned as bytes, not parsed as a fictitious JSON receipt. Model/input hashing is admission work; no truth data are read by search.

Output manifests are `JOINT_OUTPUTS.sha256` and `EVALUATION_OUTPUTS.sha256`. A failed preflight with no output directory may freeze its outer attempt/resource receipts if INCOMPLETE. No complete-stage gate accepts that partial set. Git publication/fetching and one-run enforcement across machines remain the coordinator's responsibility. The controller does not create approval receipts, commit or publish.

Evaluation requires the complete successful joint manifest and resource/completion checks before loading truth. Its bundle has6 files: root STARTED/REPORT/PROGRESS/JOB_RESULT plus evaluation attempt/resource. Independent recount owns a separate source tree and must not import optimizer/evaluator/reference helpers. Neither evaluator nor recount is a transient optimizer replay or a concealed-power certificate.
