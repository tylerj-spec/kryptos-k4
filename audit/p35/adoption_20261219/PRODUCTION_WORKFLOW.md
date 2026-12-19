# Concrete workflow integration for review

`workflow_entry.py` is the executable main-push adapter. It accepts only the fixed metadata file `audit/p35/adoption_20261219/EXECUTE.json`, checks it against actual current main after admission, authenticates the running Actions job, and calls the existing production entrypoints. There is no arbitrary command, model override, preparation-in-Actions operation, or automatic next-phase dispatch. **No EXECUTE.json, active production workflow, actual plan, approval or reader identity is supplied by these engineering files.**

## Establish the real workflow identity, then adopt its final source

The coordinator may first add `.github/workflows/p35-production.yml` with only the source-test job below on pull requests. Its actual GitHub workflow ID can then be read from the run metadata. The final reviewed version adds the main-push job. The actual plan names that observed numeric workflow ID, the actual repository numeric ID, event `push`, and job `{id: production, name: P35 production}`. An existing workflow ID does not approve the final production source: pin the final YAML and every new adapter in the adopted source manifest and different-model delta review.

The production trigger changes only when the coordinator merges an actual `EXECUTE.json` update. Source, evidence, comments or unrelated merges must not independently trigger a target run. The phase and global create-only claims are still the decisive no-retry controls; Actions concurrency is only an additional scheduling aid.

The following is a complete deployment skeleton for that final YAML. It is documentation, not an active workflow. The coordinator must freeze its exact final bytes before adoption. Model construction is a separate target-free engineering action **before target preparation**. Production restores an already prepared model and fails on a miss; it never constructs a replacement. The observed main-branch cache readiness receipt described below belongs in the existing runtime/adoption evidence.

```yaml
name: P35 reviewed production phases
on:
  pull_request:
    paths:
      - 'audit/p35/adoption_20261219/**'
      - '.github/workflows/p35-production.yml'
  push:
    branches: [main]
    paths:
      - 'audit/p35/adoption_20261219/EXECUTE.json'
permissions:
  contents: read
  actions: read
env:
  OMP_NUM_THREADS: '1'
  OPENBLAS_NUM_THREADS: '1'
  MKL_NUM_THREADS: '1'
  GOMAXPROCS: '1'
jobs:
  artificial-source-tests:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-22.04
    timeout-minutes: 8
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11.18'
      - name: Fixed artificial admission tests
        run: |
          python3 -B -I audit/run_bounded_agg.py \
            --manifest audit/p35/adoption_20261219/ENGINEERING_TEST_BUDGET.json \
            --log "$RUNNER_TEMP/P35_ADMISSION_QA.json" -- \
            python3 -B -I audit/p35/adoption_20261219/test_admission.py
      - name: Fixed artificial source tests only
        run: |
          python3 -B -I audit/run_bounded_agg.py \
            --manifest audit/p35/adoption_20261219/PRODUCTION_SOURCE_TEST_BUDGET.json \
            --log "$RUNNER_TEMP/P35_COMMON_QA.json" -- \
            python3 -B -I audit/p35/adoption_20261219/test_production.py
          python3 -B -I audit/run_bounded_agg.py \
            --manifest audit/p35/adoption_20261219/PRODUCTION_SOURCE_TEST_BUDGET.json \
            --log "$RUNNER_TEMP/P35_POSTFREEZE_QA.json" -- \
            python3 -B -I audit/p35/adoption_20261219/test_postfreeze.py
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: p35-artificial-source-qa-${{ github.run_id }}-${{ github.run_attempt }}
          path: ${{ runner.temp }}/P35_*_QA.json
          if-no-files-found: error
          retention-days: 90
  production:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    name: P35 production
    runs-on: ubuntu-22.04
    timeout-minutes: 180
    concurrency:
      group: p35-production-attempt-one
      cancel-in-progress: false
    permissions:
      contents: write
      actions: read
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11.18'
      - name: Install the exact reviewed host numerical dependency
        run: python3 -m pip install --require-hashes -r audit/p35/launcher/requirements.txt
      - name: Read only fixed phase metadata
        id: phase
        run: |
          python3 -B -I - <<'PY'
          import json, os
          from pathlib import Path
          path = Path('audit/p35/adoption_20261219/EXECUTE.json')
          if path.stat().st_size > 16384:
              raise SystemExit('Oversized dispatch metadata')
          phase = json.loads(path.read_bytes())['phase']
          if phase not in ('preflight', 'verify', 'whole_text_packet', 'lag_block_packet', 'blind_evaluation', 'clue_evaluation'):
              raise SystemExit('Invalid Actions phase')
          with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
              output.write('requires_model=' + ('true' if phase in ('preflight', 'verify') else 'false') + '\n')
          PY
      - uses: actions/cache/restore@v4
        if: steps.phase.outputs.requires_model == 'true'
        with:
          path: ${{ runner.temp }}/p35-model/lm6.bin
          key: r59-lm6-b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a
          fail-on-cache-miss: true
      - name: Execute only the admitted current-main phase
        env:
          GH_TOKEN: ${{ github.token }}
          GITHUB_TOKEN: ${{ github.token }}
        run: |
          git fetch --no-tags origin main
          python3 -B -I audit/p35/adoption_20261219/workflow_entry.py
      - name: Retain phase and scientific evidence
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: p35-phase-evidence-${{ github.run_id }}-${{ github.run_attempt }}
          include-hidden-files: true
          if-no-files-found: error
          retention-days: 90
          path: |
            ${{ runner.temp }}/P35_ENTRY_RESULT.json
            ${{ runner.temp }}/p35-production-*/ADMISSION.json
            ${{ runner.temp }}/p35-production-*/ACTIONS*.json
            ${{ runner.temp }}/p35-production-*/PHASE*.json
            ${{ runner.temp }}/p35-production-*/RESOURCES.json
            ${{ runner.temp }}/p35-production-*/WORKER*.json
            ${{ runner.temp }}/p35-production-*/BOUNDARY.json
            ${{ runner.temp }}/p35-production-*/stage/STAGING_RECEIPT.json
            ${{ runner.temp }}/p35-production-*/materialization/*.json
            ${{ runner.temp }}/p35-production-*/RUNTIME*.json
            ${{ runner.temp }}/p35-production-*/PRESTART_CLAIM.json
            ${{ runner.temp }}/p35-production-*/DISPATCH*.json
            ${{ runner.temp }}/p35-production-*/CONTAINER_STARTED.json
            ${{ runner.temp }}/p35-production-*/LAUNCH_RECEIPT.json
            ${{ runner.temp }}/p35-production-*/ENTRY_FAILURE.json
            ${{ runner.temp }}/p35-production-*/container.stdout.txt
            ${{ runner.temp }}/p35-production-*/container.stderr.txt
            ${{ runner.temp }}/p35-production-*/heartbeat.jsonl
            ${{ runner.temp }}/p35-production-*/solver_output/**
            ${{ runner.temp }}/p35-production-*/VERIFIED.json
            ${{ runner.temp }}/p35-production-*/LM6_RECOUNT.json
            ${{ runner.temp }}/p35-production-*/SINGLE_SOLVE_CLAIM.json
            ${{ runner.temp }}/p35-production-*/WHOLE_TEXT_PACKET.json
            ${{ runner.temp }}/p35-production-*/LAG_BLOCK_PACKET.json
            ${{ runner.temp }}/p35-production-*/BLIND_EVALUATION.json
            ${{ runner.temp }}/p35-production-*/CLUE_EVALUATION.json
```

The 180-minute job ceiling is an outer failure stop, not a replacement or extra allowance for any scientific phase. One preflight/solve job can include cache restore, 15 minutes of target-free image transfer, eight minutes of preflight, at most 120 minutes of solver wall time, and setup/evidence overhead. Every scientific phase still has its own much smaller registered allocation. Later phases do not repeat the solve or runtime controls. Only preflight and verification need the model. Its path is fixed and its binary hash is checked inside the bounded phase; the cache name never substitutes for a content check.

`production.runtime_prerequisite` enforces **900 seconds total wall time** around the actual materializer child even inside the longer job. It records the deadline result and original materialization-receipt hash, kills/checks its client process group on failure, and makes no preflight/global solver claim if transfer is incomplete. Docker daemon transfer/load CPU and RAM are not measured by a host process-group monitor; no receipt claims otherwise. A timeout can leave a partially loaded image, so there is no delete-and-retry path. The original materializer still requires its exact image to be absent on the fresh host. The materializer's separate public engineering controls are not rerun here.

The upload list intentionally separates required scientific evidence from transfer archives, the 1.2-GB model, private custody and broad host diagnostic dumps. Retain the original host stdout/stderr locally or in an appropriate private operational artifact for failure investigation; publish only necessary minimized engineering evidence. The solver's actual container stdout/stderr and all original scientific outputs remain required freeze evidence. The coordinator should verify the final uploaded artifact identity/digest and inventory before treating upload as durable retention. An upload failure never licenses a rerun.

## Actual model readiness before target preparation

An earlier successful feature-branch build does not establish that the eventual main workflow can restore its cache. GitHub cache matching includes both branch scope and a version derived partly from the cached path. The final main workflow therefore needs observed evidence for **its exact key and `$RUNNER_TEMP/p35-model/lm6.bin` path**. The older key can be retained, but its earlier `$RUNNER_TEMP/lm/lm6.bin` path must not be silently treated as the same cache version. See GitHub's [dependency caching reference](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching#restrictions-for-accessing-a-cache).

Before custody preparation, run a separate reviewed target-free workflow on main. Its producer uses the exact existing `build_model.sh` under the optional 3600-wall/7200-CPU/8192-MiB ceiling and saves only the exact digest model at the final path/key. A dependent job on a fresh runner uses `actions/cache/restore@v4` with `fail-on-cache-miss: true`, no restore-prefix fallback and no construction command. It hashes the restored bytes under a small explicit engineering budget. These are model-availability operations, not another P35 solver run or power experiment. The producer's budget file supplies limits only; its prior `DRAFT` label must not be relabeled as an approval.

The readiness report should be emitted from actual observed values, with this concrete schema:

| Field | Required observed content |
| --- | --- |
| `schema`, `status` | `p35-main-model-cache-readiness-v1`, `COMPLETE` only after successful restore and content check |
| `scope`, `target_data_accessed`, `solver_executed` | `TARGET_FREE_MODEL_AVAILABILITY`, `false`, `false` |
| `repository`, `ref`, `source_commit` | Fixed repository, `refs/heads/main`, actual reviewed workflow commit |
| `workflow_id`, `run_id`, `run_attempt` | Actual API-authenticated workflow/run identifiers; first attempt |
| `producer`, `restorer` | Distinct actual job IDs/names and each job's exact source/run binding |
| `cache_key`, `cache_path`, `cache_hit` | The fixed full key above, logical `$RUNNER_TEMP/p35-model/lm6.bin`, actual exact-hit result |
| `cache_metadata` | Actual API cache entry ID/version/ref when available, or a hash of the complete authenticated cache-service receipt; no invented identifier |
| `model_sha256`, `model_bytes` | Digest `b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a` recomputed from the restored file, actual byte length |
| `producer_resource_log`, `restore_resource_log` | Original receipts, their exact hashes and budgets; neither omits worker children |
| `artifact` | Actual uploaded receipt artifact ID/digest/member inventory after upload, linked by a separate storage receipt if necessary |

Merge that actual report and its retained evidence before adoption/custody preparation, and reference it in the existing gate docket's `evidence` list and final runtime/source-review disposition. This adds concrete availability evidence to the existing exact-model prerequisite; it does not add a new scientific score threshold. The source adapter does not pretend that a JSON `cache_hit` assertion authenticates the cache by itself. The final reviewed workflow checks the real action result, authenticated job data and restored model hash. If no such observed readiness exists, do not prepare the target. If the production restore later misses, it stops without constructing a replacement or starting a solver.

## Concrete prospective phase values

These values are an implementable partition of the existing combined ceiling. They are **proposed values for the eventual reviewed plan**, not an adopted docket:

| Phase | Wall seconds | Aggregate CPU seconds | RAM MiB | Maximum workers | Retries |
| --- | ---: | ---: | ---: | ---: | ---: |
| prepare | 120 | 120 | 2048 | 2 | 0 |
| preflight | 480 | 480 | 2048 | 2 | 0 |
| verify | 600 | 600 | 2048 | 2 | 0 |
| whole_text_packet | 60 | 60 | 2048 | 2 | 0 |
| lag_block_packet | 60 | 60 | 2048 | 2 | 0 |
| blind_evaluation | 180 | 180 | 2048 | 2 | 0 |
| clue_evaluation | 300 | 300 | 2048 | 2 | 0 |
| **Sum of serial allocations** | **1800** | **1800** | **2048 concurrent** | **2 concurrent** | **0** |

Use `production.py` as `adapter` for prepare/preflight and `postfreeze.py` for the other five phases. Each `receipt_path` is the actual reserved round plus `/<phase>/PHASE_RESULT.json`; merge its exact sibling `RESOURCES.json` as well. The parent invokes at most one subprocess at a time in each phase, with numerical thread counts one. The aggregate wrapper remains the separate monitor. The four-worker solver has its unchanged separate contract.

## Metadata dispatch and evidence handoffs

`EXECUTE.json` has exactly `schema`, `phase`, `readiness_ref`, `plan_ref`, `predecessors`, `parameters`. The schema is `p35-main-phase-dispatch-v1`; refs are real merged `{commit,path,sha256}` objects. `predecessors` is the complete ordered sequence from prepare through the immediately preceding phase. Never insert an invented successful predecessor to make the next phase runnable.

For `phase: preflight`, parameters are exactly `custody_ref`, `escrow_ref`, `prepared_path`. The prepared path is a relative directory under the actual round, containing the original `solver_inputs/challenges.json` and `custody_commitment.json`. The sole predecessor is the actual merged preparation receipt. It comes from local custodian preparation and actual private Library save/readback, not an Actions-created replacement. Publishing the public prepared ciphertext batch does not disclose the private seed/map; readers still require the registered fresh contexts with no repository/ciphertext access. This is the existing procedural blinding limitation, not anonymity of public ciphertexts.

For `verify`, parameters are exactly `inputs_path`, `solver_output`, `launch_receipt_ref`, `launch_stdout_ref`, `launch_stderr_ref`, `custody_ref`. The first two are relative paths under the actual round; the entry converts them to safe checkout paths after admission. It supplies the fixed local model path itself. Before this dispatch, the coordinator preserves the original raw solve files under that round and merges the complete launch receipt and both original container logs. Raw solve files must be labeled unverified until this phase completes. No prior phase may read or interpret them to select a candidate.

The later parameter sets are exactly those in `POSTFREEZE.md`. Merge the completed verification receipt, its original resources and every file the verifier lists. Then create the complete output-freeze manifest at the reviewed fixed path. Dispatch whole-text packet production; deliver its exact bytes to the actual restricted reviewers; freeze their judgments. Dispatch lag-block packet production; deliver that exact packet to the same reviewers; freeze those judgments separately. Only then publish the matching private custody reveal in a distinct later commit. Dispatch blind evaluation, merge its report and phase receipt, then dispatch clue evaluation. The last step is the only canonical published-letter read.

Actual reviewer delivery, judgments, escrow save/readback and the different-model source review are external evidence. The workflow does not supply them, convert a Boolean into them, or advance automatically past their absence. Every dispatch remains subject to current main, unchanged adopted source, the evolving legitimate QA stage and the durable phase/global claim chain.
