# Original 201-input public launcher replay — retrospective review

The original launcher run completed its solver and saved witness verification successfully. Its public C0051 stand-in ranked first among all 201 saved O3 scores, while all 200 shuffled inputs received `ABSTAIN`. This is useful evidence that the frozen runner reproduced the already public development answer and completed the full panel within its solver budget. The old launcher's writable staging alias prevents this run from establishing the corrected production isolation boundary.

This review reads existing artifacts and compares their saved values. It does not rerun a solver or verifier, load a language model, create a new shuffle or seed, open private custody or sealed truth, or access K4.

## Exact provenance

| Item | Observed value |
| --- | --- |
| Repository | `tylerj-spec/kryptos-k4` |
| Source commit | `11dd7d7030707b319b0e06d0584e57593d571d1c` |
| Source branch | `claude/p35-launcher-20261219` |
| Workflow | `460568845`, `.github/workflows/p35-launch-synthetic.yml` |
| Run | `50514041085`, run number 2, attempt 1, `success` |
| Job | `155864450069`, `synthetic-deploy`, `success` |
| Job interval | 2026-12-19 16:56:40–18:11:11 UTC, or 10:56:40–12:11:11 CST |
| Artifact | `17322494477`, `p35-synthetic-launch` |
| Artifact ZIP | 874,769 bytes |
| ZIP SHA-256 | `85d01e5b9fb5dee9805b6d82415b02cef1fd375a48f019e06bff1c4ea0ea4e80` |
| Artifact expiry reported by API | 2027-01-18 18:10:59 UTC |

The downloaded ZIP matches both the actual metadata digest and byte count. It contains 12 files. All seven output hashes recorded by the original launcher match the retained members. The input, feature, answer, resource and staging hashes agree across their original receipts. The original launcher, pipeline and reference source bytes at the run commit also match the hashes in `LAUNCH_RECEIPT.json`.

Sources: [run](https://github.com/tylerj-spec/kryptos-k4/actions/runs/50514041085), [exact job](https://github.com/tylerj-spec/kryptos-k4/actions/runs/50514041085/job/155864450069), [artifact metadata](https://api.github.com/repos/tylerj-spec/kryptos-k4/actions/artifacts/17322494477), and [frozen workflow](https://github.com/tylerj-spec/kryptos-k4/blob/11dd7d7030707b319b0e06d0584e57593d571d1c/.github/workflows/p35-launch-synthetic.yml). The accompanying `PUBLIC_REVIEW.json` records every retained member hash and the exact source hashes without republishing raw logs or candidate text.

## Numerical result from saved outputs

The public rehearsal-1 C0051 ciphertext matches exactly one input, slot `X172`. All 201 input strings have length 97 and the same letter multiset. Inputs, feature rows, answers and primary witness records have the same 201 distinct IDs. Every feature row contains the exact eight-family menu.

| Saved result or direct comparison | Value |
| --- | ---: |
| Input / feature / answer rows | 201 / 201 / 201 |
| Saved family candidates | 1,608 |
| Primary O3 witness records | 201, each with 97 positions |
| Auxiliary witness records | 1,407, each reporting 97 positions verified |
| Original verifier's `all_witnesses_valid` | `true` |
| Original verifier's `independent_review_claimed` | `false` |
| Stand-in classifier family / confidence | `O3` / `1.0` |
| Stand-in saved O3 score | `-0.8303735687220393` |
| Null saved scores at least as high | 0 of 200 |
| Saved-score rank fraction | `1/201 = 0.004975124378109453` |
| Highest null saved score | `-1.2173389292680301` |
| Median null saved score | `-1.258980237864531` |
| Lowest null saved score | `-1.3006277908571064` |
| Null classifier labels | 200 `ABSTAIN` |
| Confident O3 null labels | 0 |
| Maximum reported per-case CPU | 91.67 seconds, below the original 300-second cap |

The complete stand-in answer row equals the [already public original rehearsal answer](https://github.com/tylerj-spec/kryptos-k4/blob/11dd7d7030707b319b0e06d0584e57593d571d1c/audit/p33/acceptance/rehearsal-1/answers.json) after changing only its case ID from `X172` to `C0051`. This comparison includes every answer-row field; it is not a new comparison against sealed truth. The input identification uses the [original public challenges file](https://github.com/tylerj-spec/kryptos-k4/blob/11dd7d7030707b319b0e06d0584e57593d571d1c/audit/p33/acceptance/rehearsal-1/challenges.json).

The rank fraction is calculated directly as `(1 + nulls_ge) / 201` from the original saved `cands.O3.lm6` numbers. No independent LM6 rescore was performed. The witness counts and success claim come from the original saved verifier report; this review checks its provenance and inventories without rerunning its cipher calculations.

## Original measured solver resources

| Resource | Observed | Original allowance |
| --- | ---: | ---: |
| Wall seconds | 4,405.209 | 7,200 |
| Aggregate CPU seconds | 17,177.329 | 21,600 |
| Sampled aggregate peak RSS, MiB | 6,404.1 | 12,288 |
| Per-process peak RSS, MiB | 1,698.3 | Per-process address-space ceiling of 12,288 |

The original resource receipt is `COMPLETE`, exit code 0, with no failure reason, 17,512 samples and a 0.25-second sampling interval. The launcher reports four solver processes, no retries, solver exit 0 and verification exit 0. These resource figures cover the solver's process group. They do not account for model preparation, host verification or the optional reporting command.

The original receipt records Python 3.11.18, NumPy 2.2.6, exact model SHA `b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a`, and pre-run image ID `sha256:7b19dda314af0cae93219e8ab5c967e444fc430d9e83d667996acbce261be0cb`. It records the base digest `python@sha256:239247b4474bd06f64928957080b8b3f0e6b889288c1d1c9cbe77ad489628254`. These are the identities recorded by this original run, not a retained-image transfer proof.

## Why this remains limited engineering evidence

**Writable staging alias.** The [original launcher](https://github.com/tylerj-spec/kryptos-k4/blob/11dd7d7030707b319b0e06d0584e57593d571d1c/audit/p35/launcher/launch.py) creates its stage beneath the output directory, then mounts the whole output directory read-write. Consequently, the separately read-only source, input and monitor mounts are also reachable through writable paths under `/out/stage`. The boundary probe tests the direct read-only mounts and never tests these aliases. Its recorded `all_ok: true` is therefore insufficient. The artifact intentionally excludes `stage/source`; the retained 22-file staging pin receipt does not establish post-run source immutability.

**Mutable image reference.** The launcher records an inspected image ID but passes `p35-runtime:synthetic` to both probe and solver. It does not use the later corrected launcher's single resolved immutable image ID.

**Missing optional report.** There is no `SYNTHETIC_REPORT.json` in the artifact. The workflow appends `|| true` to the report command, so its successful job and step status cannot establish report success. Source inspection also identifies an incompatible custody-map traversal in the [original helper](https://github.com/tylerj-spec/kryptos-k4/blob/11dd7d7030707b319b0e06d0584e57593d571d1c/audit/p35/launcher/synthetic_check.py): it expects a flat mapping while the [original pipeline](https://github.com/tylerj-spec/kryptos-k4/blob/11dd7d7030707b319b0e06d0584e57593d571d1c/audit/p35/draft_implementation/p35_pipeline.py) nests that mapping. No raw job traceback was inspected, so this review does not assert a particular observed exception. Whole-text diagnostics and sealed-truth correctness metrics were not recreated.

**Development replay scope.** The stand-in is a reused, already revealed public fixture. The result is not a fresh power experiment, K4 result, independent model-score verification or production readiness approval. The original stage receipt explicitly retains `SYNTHETIC_ONLY_DRAFT` and `execution_ready: false`; the workflow's target-refusal step succeeded.

Only this review and its minimized JSON record are proposed for publication. The raw artifact stays separately retained. No Docker/host logs, candidate plaintext, primer, custody map, seed or sealed truth is copied into this review directory.
