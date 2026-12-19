# R106 phase 2 V1 implementation — awaiting source review and execution readiness

This implements the published registration at `aef301645ad6fc8c5f056b44fb6ada20be122b3b`. The registration and fixed prose were published before this source was written. Nothing in this directory is a target runner, concealed validation, successful recovery claim or permission for a second development version. The phase-1 kernel and separate literal reference are reused unchanged.

## Components and inputs

| File | Purpose |
|---|---|
| `protocol2.py` | Fixed constants, counter streams, exact move/temperature rules, byte manifests, Git/readiness checks |
| `build2.py` | Deterministic public preparation only; no search or model-based selection |
| `search2.py` | Four independently initialized starts, exactly 25,000 proposals each, complete retained states |
| `controls2.py` | The once-only registered artificial correctness controls across all 20 lag/sign settings |
| `jobs2.py` | Exclusive attempt claims, aggregate-wrapper launch, same-PGID external case watchdog, isolated supplied-B adapter |
| `freeze2.py` | Complete/failed artifact manifest creation and immutable Git-blob loading for later stages |
| `evaluate2.py` | Post-freeze scalar witnesses/scores, stream-draw recount, fixed endpoints and nomination rule |
| `test_engineering2.py` | Small artificial adapter tests; no registered input, model, control-suite or S105 calls |

The preparation order is P00–P09, then U_1,S_1,...,U_5,S_5, then R_1–R_5, followed by the registered `case-order` shuffle. The phrase “for each L” in the registration fixes this interleaving. Challenge IDs D000–D024 and solve streams are assigned only after that shuffle. Preparation is deterministic; there is no selection, retry or filtering.

`inputs/challenges.json` contains only ID, ciphertext, lag, signs and registered solver-stream domains. `public_truth/TRUTH.json` separately holds the public mapping, messages, keys, shuffle routes and reset primers. The search neither imports the builder nor reads truth bytes. The source manifest may hash builder source, and readiness reads build/truth manifest hashes as metadata. This is procedural separation of exposed development data, not an OS confidentiality boundary.

The immutable model SHA-256 is `d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43`; complete training provenance remains unresolved. Runtime is Python 3.12.16, NumPy 2.3.5, Linux x86_64, little-endian, with each numerical-library thread variable explicitly set to one. No runtime substitution occurs automatically.

## Preparation and artificial checks

The registration has already been published, so the fixed public builder may run before the source freeze:

```bash
python3 -I audit/run_bounded_agg.py --manifest r106/phase2/PREPARATION_QA.json --log r106/phase2/preparation_resources_v1.json -- python3 -I r106/phase2/build2.py --prepare
```

Identical prepared bytes are accepted; replacement with different bytes is refused. This command writes 25 challenges, corresponding public truth and a preparation receipt. It performs no optimization, reads no model scores, and invokes no S105 solver.

`ENGINEERING_QA.json` was written before the artificial checks. The bounded command is:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -I audit/run_bounded_agg.py --manifest r106/phase2/ENGINEERING_QA.json --log r106/phase2/engineering_resources_v1.json -- python3 -I r106/phase2/test_engineering2.py
```

The nine checks use 80 artificial proposals with an artificial integer score table, acceptance endpoints, the twenty-slot mix, rejection-sampler byte vectors, nomination boundaries, changed-input rejection, same-group completion, deliberate 0.15-second timeout and cleanup, missing readiness, exclusive writes, resource failure precedence and preservation of a preflight failure before an output directory exists. They do not call `controls2.run_controls` or any registered case/baseline. A failure receipt must be preserved; a corrected-source engineering check must use a new receipt name and explain the correction. It is not a fresh registered experiment attempt.

The registered control suite later runs once inside the joint job. Its fixed totals are 20 lag/sign settings, 80 initial state checks, 1,600 proposed rank/score comparisons and acceptance/retention checks, 160 final whole-message witnesses, 80 corrupt-primer rejections and 40 invalid-lag rejections. Proposal types are 1,280 A swaps, 160 inverse-B swaps, 80 constant changes and 80 chain-start changes. It uses artificial algebraic texts and every start temperature at early/intermediate/final schedule positions. A control failure stops the registered job before development cases.

## Freeze and readiness contract

Before execution, commit/push these manifests and all covered files:

| Manifest | Covered bytes |
|---|---|
| `SOURCE.sha256` | All new executable source, QA/environment/README, unchanged phase-1 kernel/reference, unchanged S105 source, aggregate wrapper |
| `INPUTS.sha256` | Opaque challenge JSON and exact quadgram model |
| `TRUTH.sha256` | Public truth JSON |
| `BUILD_INPUTS.sha256` | Published registration, public prose and exact exposed phase-1 input |

No approved readiness file is fabricated here. A later `RUN_READINESS.json` uses schema `r106-phase2-readiness-v1`, status `APPROVED_FOR_ONE_PHASE2_SEQUENCE`, and includes `registration_commit`, the actual `source_commit`, all four manifest SHA-256 values under their filenames, `phase1_recount`, and `review`.

`phase1_recount` has `status: PASS`, fixed `report_commit: 2bfbd28830c2c79464e39681556f47e712fce1fa`, `report_path: r106/recount/RECOUNT_REPORT.json`, and `report_sha256: 71ee27f4e540ba3dda5a585e9fef0a1df8380343b63cf0524bc7cfad8d6b8dca`. The fixed Git report must say `PASS` and `FEASIBLE_FOR_DEVELOPMENT`.

`review` requires `decision: APPROVE_PHASE2_SOURCE_AND_SEQUENCE`, the same `source_commit`, named `reviewer` and `reviewer_model_or_person`, explicit `independence` (`SAME_MODEL_CODE_REVIEW` or `DIFFERENT_MODEL_OR_PERSON`), frozen `path`/`sha256`/`commit`, `independent_reference_path: r106/reference106.py`, its pinned SHA-256, and `independent_reference_status: REVIEWED_SEPARATE_CODE_PATH`. The review commit follows the source commit. Same-model source review is labeled candidly; it is not different-model scientific promotion.

The readiness file itself is then committed/pushed. Its real commit is supplied as `--readiness-commit`, avoiding a self-referential commit field. The program verifies locally available Git blobs and ancestry registration → source → review → readiness → execution checkout. Publishing/fetching the actual commits remains the coordinator's responsibility; the program never fetches silently.

## The one registered sequence

The following are command templates for the coordinator **after** named review, complete source/input freezes and pushed readiness. Replace symbolic commit arguments with real full commit IDs. Do not invoke them for tests.

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -I r106/phase2/jobs2.py --launch joint --readiness-commit READINESS_COMMIT
```

The launch entry writes one exclusive `joint_ATTEMPT.json` before invoking `audit/run_bounded_agg.py` with the fixed 1,800-second wall/CPU, 2,048-MiB QA and `joint_resources.json` path. An existing attempt, output directory or resource receipt refuses another launch. Never delete these to resume or retry. The measured controller creates `joint_v1` exclusively; the wrapper is its direct parent and the controller leads the accounted process group.

Case workers start sequentially without `setsid` or a new process group. The controller's watchdog includes worker startup/import, model loading, all four starts and output writes in the 60-second ceiling. It samples every 0.02 seconds, applies worker CPU limit 60 seconds, records `wait4` CPU/RSS, kills a timeout, reaps the direct worker and stops the whole job. Production workers do not fork; unexpected descendants or a PGID escape fail accounting. The outer wrapper includes the controller and all workers, inherits the address-space cap, and remains authoritative for total resources. Sampling has the inherited aggregate wrapper's short-spike limitation; it is not advertised as continuous RSS instrumentation.

Each case retains its initial best and every strict improvement in `IMPROVEMENTS.jsonl`, its four best/final pairs plus overall winner in `FINAL_STATES.json`, stream domains/counters and per-start acceptance/type counts in `CASE_RESULT.json`, and `RESOURCES.json`, process identity, stdout/stderr and atomic progress. Progress flushes every 1,000 proposals, at start completion and at case completion. The final combined `ANSWERS.json` has 225 full states. Complete search counts are 2,500,000 proposals: 2,000,000 A swaps, 250,000 inverse-B swaps, 125,000 constant changes and 125,000 chain-start changes. Case files and failure receipts survive an incomplete attempt; no result is promoted from a resource failure.

After the wrapper exits, hash the entire output bundle, including failures if any:

```bash
python3 -I r106/phase2/freeze2.py --freeze joint
```

Commit/push `JOINT_OUTPUTS.sha256`, every covered file and the attempt/resource receipts. A failure can be archived but cannot pass the next-stage completeness check. If preflight failed before creating the output directory, the freeze command accepts only an `INCOMPLETE` outer receipt plus the spent attempt marker and preserves both; it never infers completion from missing outputs. Only after a complete joint freeze:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -I r106/phase2/jobs2.py --launch baseline --readiness-commit READINESS_COMMIT --joint-freeze JOINT_FREEZE_COMMIT
```

The separate 180-second wall/CPU, 2,048-MiB baseline job uses the same watchdog semantics, at most 60 seconds per call, for P00 then P09 only. The worker receives the fixed ciphertext, true B, lag/signs and registered Python Random seed; it calls unchanged `solve(..., trace=None)` once. It derives a complete primer from the returned state and verifies the whole ciphertext/plaintext/score mechanically. No baseline reaches the earlier search. An ordinary heuristic miss is not repaired or rerun.

Then hash and commit/push the baseline bundle:

```bash
python3 -I r106/phase2/freeze2.py --freeze baseline
```

Only after that distinct descendant Git freeze:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -I r106/phase2/jobs2.py --launch evaluation --readiness-commit READINESS_COMMIT --joint-freeze JOINT_FREEZE_COMMIT --baseline-freeze BASELINE_FREEZE_COMMIT
```

Evaluation uses the separate 300-second/2,048-MiB allocation. It reads results from the stated Git blobs, verifies all saved witnesses and scores using the unchanged literal reference, checks construction/retention/counter/nomination rules, and reports 80/90/95/97 match endpoints for positives/rivals and all starts. It recounts stream consumption without constructing transient proposals. The 2.5 million transient candidate states are neither saved nor claimed to have been independently replayed. A later separately authored recount has its own registered 300-second allocation and source review; it is not automatically run here.

## Interpretation

`DEV_NO_POWER_V1` is a failure of the fixed development recovery bars, with every case retained in the denominator. `RECOVERY_PASS_VALIDATION_BLOCKED` means recovery passed but the fixed nomination rule or a nominated rival still blocks validation readiness. `DEV_PASS` is provisional until the evaluation resource receipt and independent recount pass; it authorizes no target work. Nominated exact rival recoveries are labeled equivalent plaintexts, not false recoveries, and still need the registered written scope disposition. No literal planted-alphabet equality or plaintext uniqueness is claimed.

No second version, extra start, concealed panel, target experiment or external submission is implemented or authorized by these files.
