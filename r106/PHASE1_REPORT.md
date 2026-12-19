# R106 phase 1 — FEASIBLE_FOR_DEVELOPMENT

**Actual K4 result:** no target was read and no K4 plaintext was generated.

**Demonstrated capability:** exact joint-state updates and a measured cost projection on exposed synthetic development fixtures. Recovery power was not tested.

**Coverage:** the two-free-alphabet plaintext-feedback model with F = A, supplied lag 1–5 and supplied signs. Nothing is excluded. No target deployment is authorized by this result.

## Frozen chronology

| Step | Commit |
|---|---|
| Registration before source implementation, merged in PR #184 | `20cd1d7e71b59b0e6953f9a919da7531a9cb46ab` |
| Source, public fixtures and environment freeze | `ca848a6e534e90730969c255bc26fe3c1d8c0759` |
| Source-specific review | `e51b8a298feca065bc8b7e88366cfc28bc240c1b` |
| One-job readiness | `ff072d2eb6a091dc164eace30a16ec891c943e2c` |
| Complete raw output and resource freeze, before interpretation | `8d94eae67c695c0d2bccacce7db17d24fa1622d5` |
| Separately reviewed recount source, before recount execution | `b7cd2b79794f48ce9722a6c84d789a40b67b3eb0` |

The result manifest SHA-256 is `e00c0bc8bea136ce42f190fce806801e3d0f1c271934e60282d0927360205340`. The original local freeze was committed as `f39ebd4461ebcff6b38b3767e94472b84c304945`; direct Git push had no available credentials. The identical output files were then published through the authorized GitHub connector in the result commit above. This transport change did not rerun the job or modify its output bytes.

## Correctness and cost

The single job completed all twenty lag/sign control cases and ten profiling fixtures. It checked all 10,000 proposed states against the separate literal decoder before applying their acceptance decisions. There were zero disagreements. Each of the four move types occurred 2,500 times; all forty random starts completed. The model's entire integer-score table agreed between the two readers.

The controls included 320 changed states, 76 plaintext mutations, 76 ciphertext mutations, twenty deliberately omitted decoder updates, 180 malformed-input rejections, twenty complete round trips, eighty acceptance cases and twenty retention cases. All passed.

The retained record contains 650 initial or strictly improving best-state witnesses, eighty final start/best records and ten global-best records. The post-freeze recount independently reconstructed all 10,000 recorded proposed scores, all stream words, acceptance/retention decisions and exact state histories. It regenerated **740 complete state witnesses**, plus thirty exposed oracle diagnostic records and all thirty fixture round trips. Its verdict is **PASS / FEASIBLE_FOR_DEVELOPMENT**. These mechanical witnesses certify implementation consistency, not recovery of the planted plaintexts.

The unchanged projection is startup + matrix setup + four-start setup + 100 times the measured 1,000-proposal production cost. Every fixture passed the fixed 45.000-second bar. The maximum projected 100,000-proposal case cost was **4.525834497663254 seconds**, and the median was **3.8217051196934335 seconds**. These are measured projections on the recorded executor, not timings of a completed 100,000-proposal recovery search.

| Job | Wall seconds | Aggregate CPU seconds | Sampled aggregate peak RSS | Budget |
|---|---:|---:|---:|---|
| Registered phase 1 | 6.266 | 5.593 | 69.7 MiB | 600 s wall / 600 s CPU / 2,048 MiB |
| Separate transcript recount | 2.257 | 2.122 | 61.1 MiB | 120 s wall / 120 s CPU / 512 MiB |

Both aggregate-wrapper receipts are COMPLETE with exit zero. There was one registered profiling attempt, zero retries and zero S105 calls. Memory accounting retains the wrapper's 0.25-second sampling limitation. The recount repeats timing arithmetic without remeasuring clocks or certifying unobserved spikes.

## Interpretation and next step

The rank-update formulas are usable and fast enough to develop a bounded random-start joint search. That is the full positive finding. Neither the short profiling walk nor the true-key and nearby-key diagnostics measure recovery from unknown A and B. In particular, recomputing a valid primer lets many wrong keys re-encrypt exactly; full witness agreement cannot substitute for true-plaintext checks on concealed validation.

The next useful step is a separately registered synthetic development test asking whether random starts can reach the correct-message region at all. It needs fixed budgets, meaningful negative and rival controls, a supplied-B baseline and complete keys. Only a successful development result can justify preparing a fresh concealed validation panel. No such panel or target run is licensed by phase 1.

The author, source reviewer and recount author are same-model ChatGPT agents. The literal reference is separately implemented, and the recount has its own streams, fixture reconstruction, state bookkeeping and checks; it shares the already frozen literal cipher reference. This is explicitly **SAME_MODEL_SEPARATE_CODE_PATH_RECOUNT**, not different-model promotion. The recount author read no results while writing its source; its source reviewer disclosed earlier access to frozen public oracle diagnostics during separate phase-two planning.

Inherited quadgram training provenance remains unresolved. The narrow R105 prerequisite was independently verified earlier; this result does not close the broader batch-B/R114/S123 audit or change the closed R127–R129 K4 lead.

## Evidence

- `PREREGISTRATION.md`, `SOURCE.sha256`, `INPUTS.sha256`, `ENVIRONMENT.json`, `RUN_READINESS.json`.
- `reviews/ROOT_SOURCE_REVIEW_20261219.md`.
- `run_phase1_v1/`, `phase1_resource.json`, `RESULTS_PHASE1.sha256`.
- `recount/RECOUNT_REPORT.json`, `recount/RECOUNT_RESOURCES.json`, `recount/RESULTS.sha256`, and `recount/SOURCE_REVIEW.json`.
