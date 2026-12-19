# P35 exact-runtime transfer and fault controls — complete

Source: `a0a4d0e6ed5511eb975a542bd6f92f8d80e277a2`. [Actions run 50519021398](https://github.com/tylerj-spec/kryptos-k4/actions/runs/50519021398), attempt 1, completed successfully on a new hosted worker. Artifact 17321484423 contains the original proof receipts: 55,591 bytes, SHA-256 `be621992d0d703d07c3101275c7c2d47c6a044e7f0a22a93147219e5de1b8403`. Retention ends 19 March 2027.

After download, root independently verified the archive digest and all 71 file hashes in its control receipt, checked the actual completion/resource/cleanup records, and prepared PUBLIC_RESULT.json with the essential results. Raw Docker inspect data, internal runner paths, container identifiers and command logs remain in the original hosted artifact and local record; they are not republished in Git. The public summary identifies its raw source receipts by SHA-256 and is explicitly a derived minimized record.

## Exact image transfer

The job authenticated runtime artifact 17321690344 from run 50516852099 and source 7ffa769fa37b2ecc6658e1b74c78410cb8b9be15. It checked the complete ZIP and inner archive lengths/hashes, established that image `sha256:dd9f369d31ca23a87091d1132c951b675a747a81fd5c6096ce730cf2daa486ac` was absent, loaded the saved bytes, and verified that exact Linux/amd64 identity. The inner archive remained unchanged. No image rebuild or tag substitution occurred.

## Deliberate faults

All three boundary checks passed on the loaded image. Each unchanged inner aggregate wrapper produced its expected failure and left no live worker.

| Fault | Fixed inner limit | Observed termination | Live workers remaining |
|---|---|---|---:|
| Wall | 1 wall second | 1.004 wall seconds, expected wall-limit reason | 0 |
| CPU | 1 aggregate CPU second | 1.230 CPU seconds, expected CPU-limit reason | 0 |
| Memory | 256 MiB aggregate sampled RSS | 368.6 MiB at detection, expected memory-limit reason | 0 |

The wrapper samples every 0.25 seconds; the observed CPU/memory overshoots are retained, not described as continuous hard kernel limits. Two worker identities were checked for wall/CPU and three for memory. No control container remained at the final check.

The source-frozen V2 host orchestration budget was 90 wall / 60 CPU seconds and 2,048 MiB, with GOMAXPROCS=1. It completed in 4.305 wall seconds, 0.235 measured host CPU seconds and 45.2 MiB sampled host RSS. These host process-group measurements exclude Docker daemon and container work; the inner receipts establish the deliberate worker-limit tests.

## Scope and prior failure

The first transfer at run 50518462616 loaded the correct image but could not complete its first boundary probe because the host Docker client aborted under an inherited 1,024-MiB address-space limit. Its separate source and minimized failure receipt remain immutable. V2 declared its host correction before execution; the preserved image and all inner fault cases stayed unchanged. This successful source version does not erase the first failure.

This is same-model deployment engineering using a dummy model, with no real language-model read, candidate search, target input or target authorization. The earlier complete public C0051 replay separately tested model/optimizer packaging on this same preserved image. Together these receipts establish a transferable tested runtime, not final production custody, reader delivery or different-model adoption.
