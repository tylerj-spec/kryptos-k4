# Before-target model availability — source for review

This component prepares the already fixed R59 binary and proves that the future main-branch P35 job can restore it. It does not prepare a ciphertext batch, generate a placement seed, create a custody/solver claim, execute a cipher solver, inspect any target or grant target admission. No actual model readiness report is supplied with this source.

## One producer and one fresh restorer

The workflow uses exactly this fixed cache key and path:

```text
p35-lm6-b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a-v1
$RUNNER_TEMP/p35-model/lm6.bin
```

The producer runs only after the source is frozen, reviewed and merged to main. Its admission cross-checks the real Actions environment against the run-attempt/jobs APIs, the exact source commit and workflow path, and the complete main-push history. Only this workflow's first main run and first attempt are accepted. A later source push, manual rerun or partial rerun cannot rebuild. The first run and its evidence must remain retained; the read-only history check does not claim to survive deliberate deletion of that history. No remote reservation/tag/branch is created.

Admission also checks that the fixed P35 custody-preparation branch and global solver tag do not exist. It verifies the committed source manifest, all original builder/dependency pins, exact Python 3.11.18 and Linux/amd64 host, and a fresh absent model directory. The model worker verifies its actual aggregate-wrapper parent/process group before doing work.

The complete pinned NumPy installation, original `build_model.sh` invocation, all its children and the final exact-byte model hash are within **3600 wall seconds, 7200 aggregate CPU seconds and 8192 MiB**. Those limits are explicitly adopted for this owner-authorized **target-free engineering preparation only**. No old draft file is relabeled as target approval. The builder, corpus code, model-builder C++, canonical hash file and existing Carter training-source hash remain pinned and unchanged. Public downloads retain the original builder's content checks; the final binary must match the exact model SHA and layout-derived length.

After a complete measured producer result, the workflow preserves the binary once as an immutable Actions artifact, with compression level zero and overwrite disabled. It then saves the new exact cache key/path. Cache-save success is established by the actual REST cache entry, not merely a successful action exit: GitHub's cache action can warn without creating a cache in some permission cases. The original binary artifact remains available if cache storage fails or later evicts the entry. See the official [cache action](https://github.com/actions/cache), [cache API](https://docs.github.com/en/rest/actions/cache) and [artifact action](https://github.com/actions/upload-artifact) documentation.

The dependent restorer is a separate hosted job. It records that its model directory was absent **before** running the restore-only action. An exact hit is required by the action and by the helper's checks of `cache-hit`, `cache-primary-key` and `cache-matched-key`. There are no prefix restore keys, model build fallback, cache save or artifact overwrite on this host.

Within a **600 wall / 600 aggregate CPU / 2048 MiB** validation phase, the restorer authenticates both jobs and their shared workflow/source, checks that their hashed host-instance bindings differ, hashes the restored model, and validates the unchanged main cache ID/version/key/ref. It verifies the producer proof artifact's actual outer digest and all six original receipt members, including resource and admission links. It separately downloads the preserved model artifact and checks its outer ZIP digest/length, sole safe regular `lm6.bin` member, expected uncompressed length and full streamed model SHA. No model table is executed or optimized by the restorer.

## Resource and transport boundaries

| Operation | Actual enforcement |
| --- | --- |
| Producer computation, pip and builder children | Unchanged `audit/run_bounded_agg.py`; 3600 wall / 7200 CPU / 8192 MiB |
| Producer binary upload | Separate 20-minute Actions step deadline |
| Cache save | Separate 10-minute Actions step deadline |
| Entire producer job | 100-minute outer deadline |
| Cache restore | Separate 10-minute Actions step deadline |
| Restorer metadata, model hashing, artifact downloads and streamed verification | Unchanged wrapper; 600 wall / 600 CPU / 2048 MiB |
| Entire restorer job | 35-minute outer deadline |

Checkout, interpreter setup, cache-service save/restore and artifact-service upload are outside the declared computation process groups. Their CPU/RAM are not claimed by those resource receipts. Step/job wall deadlines constrain those transport/setup operations. Downloads performed by the verifier itself are inside its aggregate group. Numerical native thread settings are fixed to one; `GOMAXPROCS=1` limits concurrently executing Go code without claiming an OS-thread-count limit. The budgets describe the serial controller and its children without asserting a process-count limit that this wrapper does not enforce. A failed or missing resource/worker result remains incomplete; there is no automatic rebuild or rerun.

## Source freeze and triggering

`SOURCE_MANIFEST.json` pins exactly the new executable/test/budget/workflow files and the seven original model/wrapper dependencies. The helper checks both filesystem hashes and committed HEAD blobs. It rejects a dirty checkout or changed allowlist. All Actions are pinned by full commits supplied from the observed public action refs:

- Checkout: `11d5960a326750d5838078e36cf38b85af677262`.
- Python setup: `a26af69be951a213d495a4c3e4e4022e16d87065`.
- Cache save/restore: `0057852bfaa89a56745cba8c7296529d2fc39830`.
- Artifact upload: `ea165f8d65b6e75b540449e92b4886f43607fa02`.

Pull requests run only committed-source checks and the artificial suite. The main-push trigger lists the exact source/budget/manifest/workflow paths. Evidence, test receipts and documentation-only commits do not trigger another pair. There is no workflow-dispatch trigger. Concurrency queues main runs; the authenticated first-run rule prevents queued later invocations from rebuilding.

## Retained evidence and later use

The producer uploads its one model binary artifact and a separate small proof bundle containing `ADMISSION.json`, `WORKER_STARTED.json`, `WORKER_RESULT.json`, `RESOURCES.json`, `PHASE_RECEIPT.json` and `STORAGE_RECEIPT.json`. The artifact's ID, ZIP digest/bytes, logical member, exact model SHA/bytes, cache identity and original producer-receipt SHA are recorded from actual values.

The restorer uploads only its small original admission, worker, resource and finalized phase records. Its `p35-main-model-cache-readiness-v1` worker result binds both authenticated jobs, source freeze, actual exact cache-hit outputs, cache ID/version/ref and the verified model artifact/member. The **final phase receipt must also be COMPLETE**; a worker result alone cannot certify that the resource monitor completed successfully. Finalization checks the original admission, worker-start and complete result hashes and role/runtime/model links, and its output is create-only. The coordinator obtains the final evidence artifact's actual storage identity after upload and links it in a separate storage receipt. No file asserts an upload result before it exists.

Raw compiler/pip/HTTP diagnostics, partial ZIPs and temporary corpus bytes remain in the private local scratch directories, outside the uploaded small evidence. No environment dump, token, raw hostname, Docker inspection or target-bearing artifact is collected. Essential original resource records remain preserved. Explicit minimized failure receipts are uploaded when a step fails; partial artifacts never become successful readiness.

Once this actual evidence is reviewed and merged, the production plan can bind the cache key/path and the preserved binary artifact. Cache eviction must not lead to construction after target preparation. A future approved artifact-restoration path can reuse the verified archived bytes and their exact identities; this component does not silently alter the frozen production launcher or invent that later admission.

## Artificial source QA

`test_model_readiness.py` contains fixed, small public stand-ins for API records, model bytes, cache metadata and ZIP members. It exercises first-main/attempt and custody refusal, job/host/source linkage, resource errors, exact cache keys, archive inventories/symlinks, the joined fresh-restore proof, and finalization with preserved failure/no-overwrite behavior. All subprocesses and live HTTP are forbidden in these tests. The real model, corpus download, cache service and actual workflow are not executed by the artificial suite.

Run the suite only through `ARTIFICIAL_TEST_BUDGET.json` under the unchanged aggregate wrapper. Source publication and an artificial PR job do not establish model readiness; the two actual reviewed main jobs must subsequently produce the evidence described above.
