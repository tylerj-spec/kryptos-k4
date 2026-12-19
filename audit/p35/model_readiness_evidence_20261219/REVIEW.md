# Actual before-target model availability — completed first main pair

The first main-branch model producer and its fresh-host restore-only verifier both completed successfully. This closes the observed model-availability check for the exact P35 cache key and path. It does not grant target admission, certify a K4 plaintext, or promise that a cache will remain available indefinitely.

The evidence comes from [run 50522555869](https://github.com/tylerj-spec/kryptos-k4/actions/runs/50522555869), attempt 1, workflow `460637727`, at merged source commit `1b1e1b4ab842f2349ae7c055ff0abb9e2d114b4e`. The run completed on 2026-12-19 at 12:20:19 CST / 18:20:19 UTC. An independent public API history read found exactly one main-push run for this workflow: this run, attempt 1.

## Actual result

| Item | Observed result |
| --- | --- |
| Producer job | `155890928283`, success; 12:17:53–12:18:51 CST |
| Fresh restorer job | `155891284696`, success; 12:18:58–12:20:18 CST |
| Producer model builds | Exactly 1 |
| Restorer model builds | 0 |
| Automatic retries | 0 |
| Model file | `lm6.bin`, 1,285,089,632 bytes |
| Model SHA-256 | `b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a` |
| Actual Python / NumPy | 3.11.18 / 2.2.6 |
| Host platform | Linux/amd64 |
| Distinct host-instance bindings | Confirmed from the original admission records |
| Model absent before producer build | `true` |
| Model absent before restorer cache action | `true` |
| Exact cache hit | `true`, with both primary and matched keys equal to the fixed key |

The fixed cache key and path are:

```text
p35-lm6-b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a-v1
$RUNNER_TEMP/p35-model/lm6.bin
```

The producer and restorer record the same main-branch cache identity: ID `12416675975`, ref `refs/heads/main`, version `41fae243622c634e44d759c6498b8a79a6fe6f014be27756eff516faf26af37b`, compressed size 583,758,265 bytes. The producer created that cache at 18:18:47.174450 UTC. The restorer verified both the cached model and the separately preserved binary artifact.

These claims are supported by the original [producer phase receipt](original/producer/PHASE_RECEIPT.json), [producer storage receipt](original/producer/STORAGE_RECEIPT.json), [restorer worker result](original/restorer/WORKER_RESULT.json), and [restorer final phase receipt](original/restorer/PHASE_RECEIPT.json). Both final phases are `COMPLETE`, with empty error lists and complete original resource records.

## Exact storage identities

| Artifact | ID | ZIP bytes | ZIP SHA-256 |
| --- | ---: | ---: | --- |
| Exact model binary | 17323841588 | 1,285,089,760 | `3c86ef91eb1e54be86e17e37a9ad5f748267103850861cc5e83058833fe68d40` |
| Producer evidence | 17323562379 | 6,037 | `90818409836a4e3092b769fa475295acf195884cbf2b7f18ad0e55ea2f99164d` |
| Restorer evidence | 17323651660 | 7,855 | `cdb8fc449f871ae1b29b046ce5d0d00e4cc373b8993a3b89fc91d7bece653be4` |

The review downloaded only the two small evidence ZIPs. Both actual ZIP digests and byte counts match the GitHub artifact API. Their exact inventories contain six producer JSON files and five restorer JSON files, with no extra members, directory entries, encrypted members or symlink entries. All 11 original JSON files are retained byte-for-byte under `original/`, with source artifact/member identities, byte counts and hashes in `ORIGINAL_RECEIPT_HASHES.json`.

The hosted restorer downloaded the 1.285 GB binary artifact, checked its outer ZIP digest and length, required the sole safe regular member `lm6.bin`, and streamed that member to verify the exact model length and SHA. This review validates the original restorer's receipts and their source/job/storage links; it does not claim a second local download or model execution.

The API reports an expiry of 2027-03-19 at 18:17:47 UTC for all three artifacts. `STORAGE_RECEIPT.json` preserves the actual storage metadata. Retaining the small original JSON records makes their resource and linkage evidence available after artifact expiry; it does not itself preserve the large model binary forever.

## Original computation resources

| Phase | Wall seconds | Aggregate CPU seconds | Sampled aggregate peak RSS, MiB | Per-process peak RSS, MiB | Exact allowance: wall / CPU / MiB |
| --- | ---: | ---: | ---: | ---: | --- |
| Producer | 25.115 | 19.914 | 2,553.3 | 2,525.1 | 3,600 / 7,200 / 8,192 |
| Restorer | 50.692 | 6.706 | 67.9 | 43.2 | 600 / 600 / 2,048 |

Both original monitor receipts report `COMPLETE`, exit 0 and no failure reason. The producer has 99 samples; the restorer has 199. The unchanged monitor uses a 0.25-second sampling interval and a per-process address-space ceiling equal to the phase RAM allowance. Sampled aggregate RSS can miss shorter spikes.

The producer measurement includes the pinned NumPy installation, one unchanged builder invocation and its children, and final model hashing. The restorer measurement includes its worker-internal metadata checks, cached-model hashing, the two artifact downloads, and streamed ZIP/member verification.

Initial admission and source checks, finalization, producer storage-binding metadata, checkout, interpreter setup, cache-service save/restore including extraction, and artifact-service uploads occur outside these bounded worker process groups. Their aggregate CPU/RAM are not established by the worker receipts. The [frozen workflow](https://github.com/tylerj-spec/kryptos-k4/blob/1b1e1b4ab842f2349ae7c055ff0abb9e2d114b4e/.github/workflows/p35-model-readiness.yml) supplies separate step/job wall deadlines: 20 minutes for binary upload, 10 minutes each for cache save/restore, and 100/35 minutes for the complete producer/restorer jobs. Thread environment settings and `GOMAXPROCS=1` do not establish a general process/thread-count limit.

## Source and receipt validation

The committed `SOURCE_MANIFEST.json` was fetched at the actual run commit. Its exact SHA is `8f685630b9f5911c0fd3cf9e8d87a1eac422761c913fffc91086fdc9139e6022`, and its 13-file pin set matches both original admission records. The operative helper and workflow hashes are:

- `model_readiness.py`: `3c0fb2fcdefe6794a4dbb06ca21e25b1934b1dddda1612739720f80d07120253`.
- `.github/workflows/p35-model-readiness.yml`: `6ee8245ee7620507f9178d9730ac3856c1284797ca75866b4a4a83d157179bb4`.

The original producer final phase SHA is `677bf16ee1b09b92422a06a1f56cc32c4c520743386db4259a0406d7a71df669`; the original restorer final phase SHA is `a70816f578b5e3c7f2b0b79717b3dda9110f6b582c1b529c2943313016c11c5b`.

The review checks each admission, worker-start, worker-result and resource hash against its final phase; requires embedded worker/resource documents to equal the original members; and checks the transferred producer phase hash against both storage and restorer receipts. Static run/job/source identities match the final Actions API. Cache identity, exact key/path, model digest/length, preserved artifact and member identities, and distinct host-instance bindings agree across both roles. Both final phases remain within their exact declared allowances.

An additional **retrospective same-model source-only engineering review** by `/root/lm6_recount` checked these exact helper/workflow/manifest hashes and found no passing-path blocker. That reviewer did not inspect actual model, cache, artifact or target data and did not execute code. This is neither prospective approval nor the project's different-model independent-review gate.

## Retention and scope

The exact original small JSONs were inspected before copying. They contain public repository/run/job/artifact identities, source and content hashes, and one-way host-instance bindings. They contain no token, signed download URL, raw hostname/boot ID, private custody, or raw pip/compiler/HTTP/Docker log. Resource commands contain ordinary interpreter/repository paths and public artifact IDs/digests. No original receipt was redacted or rewritten.

`PUBLIC_RESULT.json` is explicitly a derived summary, separate from the original receipts. No source was changed, no job rerun was requested, and no cache was modified or evicted during this review. The large binary was not downloaded here.

The first-main rule assumes retained workflow history and does not act as a durable reservation against privileged deletion or workflow recreation. This success demonstrates fresh-host availability at the observed time. A later cache miss must still fail closed, and it does not authorize rebuilding after target preparation. Actual target readiness, independent review, reader access, custody and launch commitments remain separate requirements.
