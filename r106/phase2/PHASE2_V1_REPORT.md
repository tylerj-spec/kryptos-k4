# R106 Phase 2 V1 — no demonstrated recovery power

**Result: DEV_NO_POWER_V1.** This exposed synthetic development version recovered **0/10** planted positive messages at each registered endpoint (80, 90, 95 or 97 of 97 positions). The independent post-freeze recount agrees with the complete frozen evaluation. There is no K4 run, candidate, family exclusion or concealed-power claim.

## What was tested

The source searches both unknown alphabets, the modular constant and the lag-chain starting ranks for the F = A plaintext-feedback construction. Lag 1–5 and the two signs are supplied. The public development set has ten positive messages, ten operational decoys (five uniform and five shuffled positives), and five reset-feedback rivals. These are exposed development inputs, including prose reused from Phase 1; they are not a fresh concealed gate.

Each of the 25 cases received exactly four starts with 25,000 proposals per start: **2,500,000 proposals** in all. The fixed move totals are 2,000,000 alphabet-A swaps, 250,000 inverse-B swaps, 125,000 constant moves and 125,000 chain-start moves. Search consumes ciphertext, supplied lag/signs and the fixed language model; truth is used only after output freeze. All cases, failures and original answer records are retained. There was one joint attempt and no retry.

## Outcomes

| Registered endpoint | Result |
| --- | ---: |
| Positive messages at least 80/97 | 0/10 |
| Positive messages at least 90/97 | 0/10 |
| Positive messages at least 95/97 | 0/10 |
| Exact positive messages | 0/10 |
| Correct positive nominations at least 90/97 | 0/10 |
| Wrong positive nominations | 0/10 |
| Operational-decoy nominations | 0/10 |
| Rival nominations requiring disposition | 0/5 |

Every lag has zero positive recoveries at 90/97. Zero false nominations does not demonstrate useful discrimination when the solver also recovers no positive messages. The predeclared recovery bar was at least six positives at 90/97, at least one of two per lag, and at least two exact messages. It failed.

The two later supplied-B controls were fixed before the joint run and executed only after its answers were frozen. P00 recovered 97/97 under the supplied true B, while its joint result matched 3/97. P09 matched 4/97 in both arms. These are descriptive controls, with exactly one unchanged S105 call each and `trace=None`; they are not a new S105 gate. Neither result initialized or changed the earlier joint search.

## Independent recount

The separately written standard-library auditor imports none of the author's kernel, reference, protocol, evaluator or S105 modules. Its source and named review were published before its first registered input/model/result access. It independently reconstructed the public inputs, SHA-counter draw consumption, float32-to-integer quadgram scoring, recurrence, primer and all saved full-message witnesses.

It checked **5,565 witness records**: 5,338 retained-history records, 225 final-state records and two supplied-B baseline records, each across all 97 positions. It also checked the exact 208/18/6 output file sets, source and model hashes, retention ordering, tie/nomination rules, resource receipts, denominators and complete evaluation reconstruction. The author control suite passed 1,600 proposal comparisons, 160 complete witnesses, 80 corrupt-primer checks and 40 invalid-lag checks. The recount's own analytic witness and seven corruption checks passed.

The recount returned PASS, zero errors and `frozen_evaluation: MATCH`. Its external aggregate wrapper then completed within the fixed allocation. Its report's internal resource status correctly remains `PENDING_EXTERNAL_WRAPPER_RECEIPT`, because the report is written before that wrapper finishes; the separately frozen COMPLETE resource receipt supplies the final evidence.

This is **SAME_MODEL_SEPARATE_CODE_PATH_RECOUNT**, authored by /root/lm6_recount and source-reviewed by /root/r106_review (both ChatGPT / GPT-6 Astra Pro). It is not different-model/person scientific promotion. Transient proposals, transient scores and every acceptance decision were not replayed; the audit verifies the saved witnesses, deterministic streams/counters and frozen source/work contract. Inherited model-training provenance remains unresolved.

## Observed resources

All four jobs completed once, with zero retries. Memory is sampled aggregate resident memory; the wrapper also imposes its documented per-process address-space limit.

| Job | Wall seconds | Aggregate CPU seconds | Sampled peak MiB | Registered wall/CPU limit |
| --- | ---: | ---: | ---: | --- |
| Joint search | 45.154 | 41.545 | 79.0 | 1800 / 1800 |
| Two supplied-B controls | 14.039 | 14.413 | 380.4 | 180 / 180 |
| Frozen evaluation | 6.020 | 5.854 | 69.6 | 300 / 300 |
| Independent recount | 8.766 | 8.766 | 21.9 | 300 / 300 |

Every job had a 2048 MiB cap. All 25 joint case workers stayed below their 60-second individual cap; the maximum observed wall time was 2.072543181 seconds. These timings do not certify the cost of a different algorithm.

## Immutable chronology

| Stage | Commit |
| --- | --- |
| V1 registration | `aef301645ad6fc8c5f056b44fb6ada20be122b3b` |
| Author source/input freeze | `b1f71c11410b3cbbd082ee90384d9211fa59d367` |
| Named source review | `c35696c1e38cd71fe92d02be42278de2e1f78da9` |
| Readiness | `a5371f6142b573143a335b03df7f8f26c102d293` |
| Joint outputs | `fddad6632497e399f877d6db99137586605b20e7` |
| Baseline outputs | `975ed2be0207299fe8f6e0e9fe8f24917c92910c` |
| Evaluation outputs | `0687d4af24a685af77580bc760a3e24b1becc599` |
| Independent recount source | `e4770ea4a5f3a1bab6c8964c2f826bc90118e947` |
| Named recount-source review | `073f01fb7a954d10db2281f47254fa2898c0f14b` |
| Independent recount outputs/resources | `111adbc998b37f94e15361ec77f51b66f2ab435f` |

Recount report SHA-256: `2b56a5cfc11ba85c6bdc602c6e114808cfb71ea72b4f51255ac768d80787f281`.

Recount resources SHA-256: `dc4fe4ef71b2f353d8436dcc9b7a4b0350bef6bc5f74c72e7c79742aa239852d`.

## Decision and next action

V1 has not demonstrated the recovery power needed for a concealed panel or target access. The original work order allows at most two documented development versions. A second version must have its exact method, changed proposal allocation, streams, retention, primary/comparator distinction and unchanged hard resource limits registered before implementation and execution. It cannot modify V1, select from extra hidden runs, count a diagnostic arm as its primary, or automatically extend to a third version. This result does not establish that K4 uses or excludes this construction.
