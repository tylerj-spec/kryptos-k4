# R106 phase 1 implementation, awaiting source review and freeze

This implements the registered synthetic correctness/cost probe. The source is engineering work by ChatGPT; its separately written scalar reference is a second code path, not a second model. It is not a recovery solver or a target runner.

## Files and boundaries

- `kernel106.py`: NumPy influence matrices, exact rank updates, full integer quadgram rescoring, state construction and retention copies.
- `reference106.py`: independent literal encryption/decryption, scalar scoring and all-position witness checking. It imports no optimized helper.
- `fixturegen106.py`: the fixed public paragraph/fixture recipe and SHA-256 counter streams.
- `phase1.py`: preparation or the readiness-locked single registered job, full audit rows, checkpoints, controls and measurements.
- `test_engineering106.py`: six small engineering tests. They do not read the ten profiling fixtures or execute the registered 10,000 proposals.

All fixture truth is intentionally public development material. This phase makes no concealed recovery claim. A correct key/reencryption witness or attractive diagnostic score is not a true-plaintext certificate.

## Safe preparation

After the registration has been committed and pushed, public fixture generation is permitted before the measured job:

```bash
python3 -I r106/phase1.py --prepare --output r106/public_fixtures.json
```

This writes exactly the thirty registered public fixtures; it does not run the optimized kernel or profiling loop. Identical regeneration is idempotent. Replacement with different bytes is refused.

Small code checks can run separately, with output labeled as engineering only:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -I r106/test_engineering106.py
```

## Source freeze and readiness

Before the measured job, verify all source/input manifests and actual environment pins, review the source against the unchanged registration, and commit/push the source freeze. A later `RUN_READINESS.json` must cite the real source commit, the real review commit/file/hash, the fixed registration, and both manifest hashes. The review must identify the independent reference file/hash and confirm that its separate code path was reviewed. `SAME_MODEL_CODE_REVIEW` is an honest supported independence label; this phase does not require or claim major scientific promotion. The R105 dependency remains the separately verified prior result.

The readiness schema is `r106-phase1-readiness-v1`. Required top-level fields are `status` (`APPROVED_FOR_ONE_PHASE1_JOB`), `registration_commit`, `source_commit`, `SOURCE.sha256`, `INPUTS.sha256` and `review`. The review object requires `independence`, `decision` (`APPROVE_PHASE1_SOURCE_AND_RUN`), `source_commit`, `reviewer`, `reviewer_model_or_person`, `path`, `sha256`, `commit`, `independent_reference_path`, `independent_reference_sha256` and `independent_reference_status` (`REVIEWED_SEPARATE_CODE_PATH`). No fabricated approved readiness file is supplied with this implementation.

The runner requires the resource wrapper as its direct parent and validates its manifest, Git ancestry, source bytes, model/data hashes and runtime. It refuses another output directory or an existing `run_phase1_v1` directory. It does not discover or accept arbitrary ciphertext input.

Only after review and the pushed freeze, the one registered command is:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -I audit/run_bounded_agg.py --manifest r106/QA_MANIFEST.json --log r106/phase1_resource.json -- python3 -I r106/phase1.py --run --readiness r106/RUN_READINESS.json --output r106/run_phase1_v1
```

Do not use this command for a test run. Source review and manifests do not substitute for the readiness receipt. Do not delete a start directory to repeat the attempt.

## Output interpretation

The 10,000 proposal rows are streamed to JSONL; every hundred verified proposals the streams are flushed/fsynced and the progress record is atomically replaced. Complete keys and independent witnesses are retained for each new best and each final state. The wrapper's resource receipt remains authoritative: a killed or over-budget job is INCOMPLETE even if a provisional result file exists.

`FEASIBLE_FOR_DEVELOPMENT` establishes only zero measured implementation disagreements and the fixed cost projection on this environment. `COST_NO_GO` establishes only a failed cost bar. Control failure is `GATE_FAILED`; termination or incomplete counters are `INCOMPLETE`. No automatic retries, extra versions, S105 calls, held-out panel, historical target or external submission is part of this implementation.
