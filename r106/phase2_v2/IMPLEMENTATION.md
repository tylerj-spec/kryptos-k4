# Final V2 implementation and execution handoff

This source implements the prospectively published final development registration at `c79e17ae63d762952b50c797ea2c9fd124e10fe5`. Registration and its README remain unchanged. The implementation author has not opened registered challenge bytes, truth, model bytes, V1 results or V2 results. No registered V2 job, S105 baseline, target search or evaluation was run during implementation.

## Source responsibilities

| File | Responsibility |
| --- | --- |
| `protocol3.py` | Fixed pins, fresh SHA streams, move/temperature/acceptance definitions and published-readiness checks |
| `search3.py` | Two conditional trajectories and their paired long-joint diagnostic trajectories |
| `retention3.py` | Complete witnesses, canonical earlier references, cumulative serialization counters and reserved failure evidence |
| `controls3.py` | Artificial miniature adaptation checks against the unchanged literal reference, across all20 lag/sign settings |
| `jobs3.py` | Exclusive attempt, aggregate wrapper, same-group sequential case workers and external case watchdog |
| `freeze3.py` | Complete immutable Git output bundles, including failed attempts |
| `evaluate3.py` | Post-freeze literal saved-witness, stream/count, nomination and outcome checks |
| `test_engineering3.py` | Artificial adapter, retention, failure and process tests only |
| `SCHEMA.md` | Exact saved-state, count, stream, resource and bundle contract for independent recount |

The pinned `r106/kernel106.py`, `r106/reference106.py` and `audit/run_bounded_agg.py` are unchanged. The optimized kernel is used only by search/controls. Evaluation uses the scalar reference and does not import search or controls. The separate independent recount must not import any optimizer, evaluator or literal-reference helpers.

## Fixed algorithm and interpretation

Each case has two independent initial states, copied into four trajectories. Both primary starts perform18,000 B-fixed initialization proposals, then200 blocks of one B swap followed by990 conditional proposals. An outer decision uses the inner best, which includes the immediate B state. The B proposal consumes its one acceptance word only at that decision. A rejected block restores the complete prior current state; an accepted worse block becomes the next current state. The per-start global best is retained separately and may include a good state observed during a subsequently rejected block.

Each diagnostic trajectory performs216,200 ordinary joint proposals from its paired initial state, using independent fresh streams. The fixed execution order is primary0, diagnostic0, primary1, diagnostic1. Exactly864,800 kernel proposals and864,800 acceptance words are charged per case. Only the two primary start bests determine primary nomination and development gates. Diagnostic nomination is calculated only from its own two starts and remains descriptive.

This comparison has equal proposal counts across arms; it also changes B frequency, reheating and selection of the inner best. It does not isolate one factor, establish a B gradient, or justify a stationary-distribution/MCMC claim. Equivalent alphabets are possible; complete forward/inverse witnesses and plaintext recovery are the endpoints. Neither arm can authorize a target run or a third development version.

## Admission and published sequence

The coordinator publishes three distinct ancestry stages after registration: actual source, a named review of that exact source, then approved readiness. `RUN_READINESS.json` is intentionally absent from implementation. Code does not manufacture approval, commit, push, fetch, or modify a review.

Readiness must use schema `r106-v2-readiness-v1`, status `APPROVED_FOR_ONE_FINAL_V2_JOB`, the actual `source_commit`, and the exact digests of `SOURCE.sha256`, `INPUTS.sha256` and `TRUTH.sha256`. Its `review` binds the actual review commit/path/hash, decision `APPROVE_FINAL_V2_SOURCE`, source commit, reviewer identity/model and candid independence label. Its `method_review` is exactly the published registration-review reference in `protocol3.py`. Registration→source→review→readiness ancestry is checked; source, review and readiness must be distinct commits already present locally.

The19-entry source manifest includes the16 new source/protocol files and the three unchanged dependencies. Input/truth manifests use the already published hashes; they were written from metadata without opening their data during development. Actual admission hashes the frozen source and challenge/model bytes under the joint aggregate allowance. Search never opens truth. Legacy V1 seed maps are verified as unchanged metadata and then excluded from executable V2 inputs; V2 derives all814 domains from opaque case IDs.

The coordinator runs the single registered job only after review/readiness publication:

```text
python3 -B -I r106/phase2_v2/jobs3.py --launch joint --readiness-commit ACTUAL_PUBLISHED_READINESS_COMMIT
```

The commit token above is documentation, not an approved value. The launcher claims `joint_ATTEMPT.json` exclusively before entering the unchanged aggregate wrapper. Existing attempts or outputs cannot be reused. It sets numerical thread counts to one. The controller requires the fixed parent wrapper and published readiness before creating a result directory or importing search.

The one joint allowance is1800 wall seconds,1800 aggregate CPU seconds and2048MiB. Mandatory artificial controls are included, followed by at most one same-PGID case worker at a time. Every case has60 wall/CPU seconds including directory creation, startup, source/input checks, model loading, both arms, witnesses, progress, cleanup and resource serialization/fsync. The root completion row measures again after that final write; a late overrun makes the whole job INCOMPLETE. No new process group or nested budget is created for case workers.

Full-state rows and all serialized case bytes share the registered caps. Ordinary writes stop before9,984 rows or63MiB. The reserved16 rows/1MiB retains the pending complete record and failure counters, leaving64KiB for external resource evidence. Repeated witness roles count as separate emitted rows; overwritten progress is charged every time. An output cap, case cap, process failure, missing evidence or incomplete control stops the whole job. It cannot be interpreted as a negative recovery result or retried.

## Output freeze and evaluation

After the wrapper exits, the coordinator freezes and publishes the entire output tree and both outer receipts:

```text
python3 -B -I r106/phase2_v2/freeze3.py --freeze joint
```

`JOINT_OUTPUTS.sha256` covers283 files on success. Failed preflight may have only attempt/resource receipts; partial trees and all failure evidence must also be frozen. The source does not regenerate missing files or replace failed attempts. No truth scoring is allowed unless complete successful output, source/readiness linkage and resource receipts pass.

Only after the joint output commit is published may the coordinator invoke the separate300/300/2048 evaluation:

```text
python3 -B -I r106/phase2_v2/jobs3.py --launch evaluation --readiness-commit ACTUAL_PUBLISHED_READINESS_COMMIT --joint-freeze ACTUAL_PUBLISHED_JOINT_FREEZE
python3 -B -I r106/phase2_v2/freeze3.py --freeze evaluation
```

Evaluation opens truth from its existing immutable input commit only after the joint complete-stage gate. It checks every saved full-state witness with the unchanged scalar reference, reproduces paired initialization and all proposal-stream draw counts, reproduces the exact B swaps and delayed outer acceptance words, validates retained selection/reference chains, and checks cumulative counters/resources. It does not replay transient conditional or diagnostic proposals. Final JSON has both arms' endpoints but only primary gates can set `DEV_PASS_V2`. A recovery pass with outstanding nominated-rival disposition remains `RECOVERY_PASS_VALIDATION_BLOCKED`. Complete primary failure is `DEV_NO_POWER_V2`; incomplete work has no recovery verdict.

The separately frozen independent recount, with its own300/300/2048 allowance, is required after publication. Its exact interface is owned by the recount source. A numerical/scalar witness pass remains evidence about this exposed synthetic experiment, not concealed validation or K4 plaintext.

## Artificial engineering evidence

The first declared120/120/1024 artificial attempt is preserved in `engineering_v1.txt`, `engineering_resources_v1.json` and `ENGINEERING_SOURCE_V1.sha256`. Fifteen tests passed; the corrupt-primer test expected `ValueError` while the unchanged literal witness raises `AssertionError`. The control was corrected to expect that exact exception. This was a test-contract correction before any registered execution.

The second artificial attempt passed all16 tests:2.009s wall,1.867s CPU and53.1MiB sampled aggregate peak. It is retained as `engineering_v2.txt` and `engineering_resources_v2.json`; its source/evidence versions are also preserved. Tests cover all20 literal control settings with4,480 proposed states plus80 initial states, branch-independent word consumption, temperature endpoints, accepted-worse warm starts, rejected-block cache preservation, immediate-B/inner-best/final selection, ties, complete source-reference coordinates, full pending evidence at both caps, cumulative byte accounting, same-group watchdog cleanup, missing readiness, failed-preflight freezing, and diagnostic non-rescue.

Root review then identified two missing mandatory gate checks. The third artificial attempt ran only those two added tests: changed challenge bytes are refused before JSON parsing, and a changed source pin is refused before challenge access or model loading. Both passed under the same declared engineering budget, in0.252s wall and0.239s CPU. Its single RSS sample was0.2MiB; wait4 reported a34.6MiB per-process peak, so the sample is not treated as the true memory peak. `engineering_v3.txt` and `engineering_resources_v3.json` retain this narrow run. Eighteen distinct artificial checks have passed across v2/v3; the full18-test suite was not rerun. The tests use temporary fake files and explicit artificial score tables; registered data/model paths and Git reads are blocked.

`ENGINEERING_EVIDENCE.json` binds these retained receipts and the final source manifest. These tests verify the adapter and accounting; they do not estimate V2 recovery power or runtime on the registered25 cases. The per-case and whole-job limits remain binding even if one arm finishes first.
