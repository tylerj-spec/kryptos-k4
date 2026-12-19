# Production phase integration — source for review

This extends the earlier admission-only component. `production.py` supplies custody preparation, actual dispatch and the bounded later-phase driver; `production_contract.py` validates their contract, identity and claims; `postfreeze.py` supplies the later witnesses, packets and evaluations. `workflow_entry.py` accepts only an actual current-main phase metadata record and calls those fixed entrypoints. Every actual source path, workflow, runtime and plan must be included in the different-model adoption review. No real readiness/plan/roster is supplied, and no target/model/clue data, private seed or remote claim was accessed or created in developing these files. Frozen P33 and the old launcher's target refusal are unchanged.

## Available capabilities and preparation

Custodian preparation uses the fixed public GitHub API for live main, checked against fetched `origin/main`. The actual managed CA bundle may be set through `SSL_CERT_FILE`; TLS is never disabled and no caller-supplied-main fallback is provided.

The connector can create a branch, but has no general tag-create or workflow-dispatch operation. `prepare-intent` therefore produces a canonical claim proposal, after actual admission but before any target read or seed draw. The authorized custodian creates its one-file `claim.json` commit and the fixed **create-only** branch `p35-input-preparation-v1-attempt-1`. Never update/delete/force that branch or merge its audit tree over source. Later Actions jobs use their existing `contents: write` capability for phase/solver tags; their exact reviewed event may be main-branch push or dispatch.

`prepare` verifies the remote proposal bytes, request, workspace binding and current admission, creates an exclusive start marker, and invokes the unchanged aggregate wrapper. The child verifies its actual parent/process group, allocation and remote claim again before opening the one canonical source. It checks original byte/normalized hashes, makes one OS seed draw, and retains all 200 fixed nulls and permutation vectors, including duplicates. Private custody is outside every Git checkout and public output tree, in a 0700 directory/0600 exclusive file, with fsynced writes. A failure never redraws.

Preparation stops for an actual custodian Library save and exact byte readback. Actions does not have an invented Library capability. Available folder storage is not an already saved record. The public escrow attestation binds the private provider receipt, actual file/version identity hashes, exact bytes/SHA and readback SHA; raw IDs and custody stay private. Only then may escrow/preparation evidence and the hash-only commitment merge. Keep every claim/control/start/private record after failure; deleting markers or copying the request to a fresh path is not a permitted recovery. This assumes the trusted custodian/host in the existing protocol.

## Fixed plan and accounting

Production accepts only `audit/p35/adoption_20261219/READINESS.json` and `PRODUCTION_PLAN.json`. The latter must itself be pinned in the reviewed source manifest. Its schema is `p35-production-plan-v1`; exact fields and subordinate validation are in `check_plan`. It binds the actual round, workflow IDs/path/event/job, phase adapters/receipt paths, private storage arrangement, escrow/commitment paths and evaluation metadata. No filled approval template is supplied.

| Ordered phase | Work charged to its fixed allocation |
| --- | --- |
| prepare | Source, one seed, fixed batch/custody writes |
| preflight | Model/source/input checks, stage/boundary, solver claim and create/start |
| verify | All witnesses/classifier, exact O3 extraction, score auditor and hashes |
| whole_text_packet | Initial packet after full output freeze |
| lag_block_packet | Second packet after initial judgments freeze |
| blind_evaluation | Reviews/reveal/custody and saved-score comparison, no known letters |
| clue_evaluation | Repeat chronology, bind blind result, then canonical-letter comparison |

Each has positive integer wall/CPU limits, 2048 MiB, at most two workers and zero retries. **Both sums must be at most 1800 seconds.** Tests use 120/480/600/60/60/180/300 as an artificial partition; the actual plan must fix its reviewed allocation before preparation. Each create-only claim spends the entire allocation; unused time is never borrowed or returned. Later phases require every prior receipt in order, its exact sibling `RESOURCES.json`, matching readiness/claim/request/allocation hashes, ordered claim/main ancestry, a stopped wrapper and no surviving workers. Missing/failed receipts remain spent/unresolved.

The solve keeps its separate 7200 wall/21600 CPU/12288 MiB/four-worker contract with its monitor inside the container. Optional exact-model preparation retains 3600/7200/8192 and must occur before target preparation; production restores the already prepared exact model and fails on a cache miss. Runtime transfer/loading is an explicitly target-free prerequisite with its own 900-second wall deadline inside the longer production job. It never claims host process-group or Docker daemon CPU/RAM accounting.

## Real launch and failure evidence

Actions identity is derived from the environment and checked against live run-attempt/jobs APIs: exact repository/workflow/ref/event/source, first attempt, clean checkout and a unique configured running job, with complete pagination. This is trusted-host environment-plus-API authentication, not OIDC against a malicious host. See GitHub's [run API](https://docs.github.com/en/rest/actions/workflow-runs), [jobs API](https://docs.github.com/en/rest/actions/workflow-jobs) and [variables](https://docs.github.com/en/actions/reference/workflows-and-actions/variables).

The fixed materializer's actual ZIP/member/archive/platform/image identities must equal reviewed storage. It loads retained image bytes on a fresh runner, never rebuilds. `GH_TOKEN` supports that download and `GITHUB_TOKEN` supports claim/API calls; neither is mounted in the solver. Bounded host Docker calls inherit `GOMAXPROCS=1`; numerical thread counts are one.

Inside bounded preflight, the corrected helpers stage exactly 22 frozen files, wrapper/input/budget and separately pinned model with disjoint read-only mounts, non-root/no-network access and an initially empty writable output. Exact Python/NumPy are checked. The same child rechecks merged custody/input, creates the global sole solver tag, retains it, creates the container without starting, checks state/main, writes intent, and calls **one Docker start**. Docker's observed container start is recorded; a separate P33 subprocess-start timestamp is not claimed.

The parent cannot start a solver. It observes that existing container, records heartbeats, checks in-container resources, retains outputs and cleans up. Success is `SOLVE_COMPLETE_UNVERIFIED`; per-case caps/witnesses/content hashes are handled in bounded verification. Timeout, uncertain claim/start, missing output, nonzero exit or cleanup failure stays incomplete, without retry. A preflight failure after dispatch forces container removal; interrupted phase groups are checked and killed.

Raw host diagnostics, private requests and transfer scratch stay in private control storage. Publish minimized claim/phase/resource/runtime evidence and the required full scientific freeze, not the entire control directory. Workspace and cleanup diagnostics use hashes/counts; complete scientific features, answers, keys and solver logs still belong in the freeze.

## Later phases

The `phase` CLI invokes the fixed `postfreeze.run_phase` inside its allocated process group; the auditor child gets no additional budget. See that module's exact phase parameter and freeze contracts. Pre-admission checks validate canonical clue-source metadata but never read its bytes.

Post-solve checks separately validate the real historical adoption and actual current main/source/registration/roster/review, allowing only legitimate QA stage progression with original mode/budget/linkage intact. The historic snapshot is labeled separately. Preparation/preflight cannot use this later gate. Actual different-model review and fresh restricted reader delivery remain external dependencies, never automatic PASS records.

## Source tests

Run `test_production.py` through the exact aggregate wrapper using `PRODUCTION_SOURCE_TEST_BUDGET.json` and a fresh log path. Five development runs passed as coverage grew: 14, 16, 18, 21, then 26 tests. The fifth used 0.502 seconds wall, 0.311 CPU and 28.5 MiB sampled aggregate RSS within the 120/120-second, 1024-MiB ceiling. The separate 11-test postfreeze suite passed in 8.266 seconds wall and 8.109 CPU with 113.9 MiB sampled aggregate RSS. Exact receipts are retained. All external API/Docker/process calls are mocked; input/model/source stand-ins and seeds are explicitly artificial. These are engineering tests, not deployment or independent-model review. The concrete final workflow skeleton, exact phase values and before-target model-readiness receipt scheme are in `PRODUCTION_WORKFLOW.md`.
