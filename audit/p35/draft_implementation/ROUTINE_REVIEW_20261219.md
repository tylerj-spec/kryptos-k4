# Routine same-model review of the P35 draft — 2026-12-19

**This is NOT Claude's required different-model sign-off.** ChatGPT authored the draft and implementation, and another ChatGPT agent performed this routine review. Subsidiary agents of one model do not supply independent scientific approval. This document does not admit a target, authorize execution, complete the broader P33/P34 audit, or certify a K4 plaintext.

Reviewer: ChatGPT, agent `/root/batch_b_r105_audit`. Scope: read-only review of the P35 draft against its prospective registration, independent synthetic pure-function checks, and review of the resulting custody and input-contract corrections. The reviewer wrote only this review document; the construction agent owns the implementation and test reports.

## Disposition

No remaining concrete defect was identified in the reviewed draft's cipher equations, fixed-primary extraction, classifier reproduction, complete-null calculation, or revised synthetic custody/reviewer contracts. The draft is ready for the required different-model source and scientific review. It remains a **synthetic draft with unresolved execution/adoption requirements**, listed below.

No optimizer, target ciphertext, target clue file, private experiment truth, or Git mutation was used in this review. No K4 computation or plaintext claim follows from these checks. The target-source digest was treated only as the already supplied pin; its source file was not opened.

## Exact reviewed versions

Paths in this table are relative to this directory unless otherwise stated. All eight digests were checked against the final files before this review was saved.

| Artifact | SHA-256 |
| --- | --- |
| `../DRAFT_PREREGISTRATION_20261219.md` | `5c522488e7e3096a8f6739bb3b4fbee72e094673098a4df25bf6ea27a6c58245` |
| `p35_pipeline.py` | `3e9e9b6213cfcb1c58aa32ba71330d8a695b750d1052592c91e4be1eb4a0e262` |
| `p35_reference.py` | `af5b4fc0508ec5bac580ff593c7358b01c1d7d4a8ad8c60e0f9a8f64f2c67e41` |
| `test_p35_draft.py` | `fcbe5dde0e498aac25efb9844f5861f8abf82310848eab8766dde54dc515d735` |
| `README.md` | `7be494103cf646fcf053a169c2e91fc38f77a23636e706769b66a592648b9a52` |
| `SYNTHETIC_TEST_MANIFEST.json` | `7643dab24c195120a52dd4cbc3d2202b8abeb338aad44ae3d19bdd22f5b83d12` |
| `SYNTHETIC_TEST_RESOURCES.json` | `2be22713577f0ddff9c464f13d07bfd3ea452c636736b838b2074a1e75d7f7b1` |
| `SYNTHETIC_TEST_REPORT.json` | `ba62580938e401047b79377882d0beb2258ae579597e63cffd27a1c6b699aa81` |

The reviewer also read the frozen P33 runner, O3 selection/scoring implementation, classifier, calibration, scalar evaluator contracts, and aggregate wrapper. The classifier cross-check used unchanged `audit/p33/solver/classify33.py`, SHA-256 `12fdbd40acca1dca36009ca54daa3a151e345ddd98cb66d74b7ef93fa47babb0`. Importing its normal scoring support reads the public aggregate quadgram table; it does not run the optimizer or read a target.

The final test report records the earlier custody-revised manuscript SHA-256 `b92ceec1b64144da6a83c3a3128b8f86cfde0117532e632d32311d197a710b20`. The subsequently reviewed manuscript above adds the accurate implementation handoff, the complete before-clue merge sequence, a pre-run roster requirement and mandatory independent saved-score recount. It changes no implementation, test, primary, public null, budget or numerical threshold. The historical test report is retained unchanged. The newer preregistration's mandatory recount supersedes the README's earlier wording that adoption should decide whether to add it.

## Findings resolved before adoption

| Finding | Checked resolution and remaining boundary |
| --- | --- |
| The original public seed determined the supposedly hidden placement ID. The former public freeze also included the raw mapping. | Placement now uses one separate 32-byte OS-generated secret seed. The seed, map, permutation vectors and source identity remain together in a private record outside the checkout. A strict hash-only commitment is public before execution; the matching reveal must follow both review freezes. The public null seed, null ciphertexts, thresholds and solver are unchanged. |
| A reviewer with public input/feature artifacts could recognize the original ciphertext despite a private seed. | The preregistration and README explicitly require fresh restricted reviewer contexts, custodian-only packet delivery, and recorded access restrictions. They correctly call this procedural blinding rather than cryptographic anonymity. The code alone cannot enforce or certify this operational boundary. |
| The two reviewers were checked only per case, permitting a different pair across the 201-case panel. | A single global roster is frozen with the outputs and bound by both review documents. Every case must use its exact IDs and versions. The final delta also compares normalized declared identities, counts same-model subsidiaries/versions once, and prevents them from satisfying the different-builder requirement. The adopted pre-run docket must fix the actual roster earlier; current code only checks consistency from the output freeze onward. Identity authentication and that earlier timing remain operational requirements. |
| Top-level solver-input fields were unrestricted even though individual case fields were strict. A private field could reach staging and fail only during the later mapping check. | Input validation now requires exactly `scope`, `menu`, and `challenges`, plus exactly `id` and `ciphertext` per row. The rejection occurs before staging. |
| Segmentation uppercasing/filtering silently ignored digits and non-ASCII letters; Unicode case expansion could alter letter counts. | Passing readings now allow only ASCII letters, whitespace and punctuation before exact raw-letter preservation is checked. The block phase must retain the original segmentation. |
| The result omitted some registered reporting details. | Evaluation now retains raw source score, strict rank, the `>=` null-tail count, original label/confidence, and every null's scalar score, matches, readability and classification. |

The preregistration's dated custody revision expressly supersedes the old placement procedure. Sections 4, 7, 8.2 and 8.3 align with the implementation: commitment before the prospective launch; no raw map in the public output freeze; both review phases before reveal; reconstructed mapping before clue access; and a candid explanation of what Git history cannot prove. Section 8.3 expressly requires separate merges of outputs, whole-text judgments, lag-block judgments and custody reveal in that order. The revised README correctly describes seven commands, ten freeze roles, the global roster, and the absence of an execution launcher.

## Cipher, primary, classifier and statistical assessment

The independent reference uses the same literal alphabet for plaintext, ciphertext and key roles. Its modular equations and inverses are correct:

| Mode | Forward rank equation | Inverse rank equation |
| --- | --- | --- |
| Vigenere | `c = p + k` | `p = c - k` |
| Variant Beaufort | `c = p - k` | `p = c + k` |
| Beaufort | `c = k - p` | `p = k - c` |

All equations are modulo 26. For O3, positions before lag L use the complete saved primer; subsequent positions use plaintext at index `i-L`. The reference checks primer length, AZ/KA alphabet, all three modes, and lags 24–33. Its 97-row witness includes the primer region and feedback source indices. It also checks the saved auxiliary constructions, including ragged routes and omission alignment. A full valid witness establishes construction consistency, not the intended plaintext's truth.

The primary is exactly the saved `features.jsonl` object's `cands.O3` for every input, including those classified as another family or ABSTAIN. The frozen solver evaluates all 60 labelled settings at stage one, applies its existing order-six work to the first three stage-one configurations, and retains its existing final winner. There is no readability-based or clue-based replacement in the draft.

The existing `lm6` statistic scores both the 97-letter plaintext and the primer, divided by their combined length. The draft accurately describes this statistic. Classifier reproduction agrees with the frozen code for omission penalties, word-alphabet replacement, nesting, O3's length guard, null normalization, ranking, confidence and saved rounding.

The primary tail statistic is `(1 + count(null S >= source S))/201`, using all 200 nulls regardless of classifier outcome. Ties count against the source. With this denominator, `p <= 0.01` permits at most one null at or above the source score. The separate known-letter match diagnostic uses the same complete denominator and cannot rescue failed primary criteria. Neither number is a probability that the ciphertext has been solved or a correction for the project's historical/adaptive testing.

The evaluator rejects missing/nonfinite scores or missing IDs, validates the output, review and reveal ancestry before its clue-loader callback, and rechecks all saved witnesses. Its passing synthetic candidate flag requires original O3 classification/confidence, the score bar, both whole-text/block reviews and all 24 positions. A successful process exit or valid hashes alone do not grant scientific acceptance.

## Checks actually performed by this reviewer

The reviewer ran small Python programs with bytecode writing disabled. They used generated strings and manufactured classifier features, not target input or new capability data.

| Check | Actual result |
| --- | --- |
| Direct modular arithmetic and inversion for two alphabets, three modes and every pair of ranks | 4,056 cells passed |
| Independently calculated ciphertexts for all registered O3 settings, varied primers, primer/feedback transitions and final partial blocks | 60 settings; 5,820 position witnesses passed |
| Independently sorted coordinate-grid traversal for two turns, widths 4–24, both directions, lengths 97 and 98 | 1,764 permutations agreed |
| Synthetic feature rows compared with unchanged `answer_one`; deterministic generator seed 35105, varied scores and lags at/around the guard | 1,200 complete answer objects agreed, including all five family labels and ABSTAIN |
| Valid synthetic commitment/private-custody and global-roster contracts | Accepted as intended |
| Extra top-level private input, public placement seed, raw public mapping, changed private seed, digit insertion, Unicode insertion, per-case reviewer substitution, missing null | All eight rejected as intended |
| Add-one probability with zero exceedances, one tied null, and all tied nulls | All three exact values agreed |

The scalar and classifier checks used the final unchanged reference digest above. The targeted pipeline contract checks ran at pipeline SHA-256 `14145ac553c1509021765cb3cac4e182a2d7426f60f397b8b54a076595cb9ad4`. Afterward, the final roster identity tightening was reviewed without another optional suite run. Reversing only that textual delta in memory reproduced the earlier pipeline digest exactly; reversing the matching added negative test reproduced prior test SHA-256 `de2f3749be32f8ba588e011d43517d70619997a5ab8f4a29453a181a5365f98f`. Thus the final source changes after those checks were confined to the reviewed identity rules and their negative test.

These small reviewer programs were executed in memory and were not retained as a second test suite. Their summaries are recorded here; this is not a newly replayable acceptance panel. The construction agent's retained suite provides the versioned synthetic contract tests. The reviewer read that final suite, report and resource receipt but did not rerun the full suite or independently observe its process lifecycle.

The construction agent's final retained evidence reports **25/25 tests passing**, in **18.531 wall seconds, 18.512 aggregate CPU seconds, and 136.5 MiB sampled aggregate peak RSS**, under caps of 90 wall seconds, 60 CPU seconds and 1,024 MiB. Its environment was Python 3.12.16 and NumPy 2.3.5. That receipt is a synthetic implementation check, not an optimizer benchmark or qualification of the proposed production image. The earlier failure and intermediate test receipts remain recorded in the construction report rather than being erased.

## Remaining adoption work and limits

1. **Required different-model review and scientific admission.** Claude or a different person must review the final registration, equations, null, selection, resources, failure conditions and implementation. Resolve the actual remaining P33/P34 source/math and P38 risk decisions with their proper scope. Neither this same-model review nor an acceptance recount closes them automatically.
2. **Actual launcher, exact environment and process isolation.** Select and pin the real image/runtime, review the launcher, and demonstrate an unchanged-runner synthetic packaging replay and the declared resource controls. Place the aggregate monitor in the same worker namespace. Enforce the source/model allowlist, network denial, non-root execution, read-only mounts and fresh outputs. The present staging receipt deliberately has no qualified image or execution readiness.
3. **Before-start commitment and complete provenance.** The launcher must verify the merged commitment and input hash before starting the worker and retain the launch/check receipt. A later ancestry check cannot establish that timing. Adopted manifests must bind actual source/model/image/budget evidence, source provenance, the attempt ledger and packet-delivery records. The current draft is not that launcher.
4. **Custody and reviewer access enforcement.** Fix the actual global roster in the adopted pre-run docket, then establish clean reviewer contexts, real identities/model versions and access restrictions. Code consistency checks beginning at the output freeze do not prove that earlier choice or authenticate the reviewers. Public ciphertext/features remain identifiable. Git checks cover the declared reveal path; they cannot rule out another copy or outside disclosure. The synthetic suite uses mock history and reviewer records, not proof of actual custody or human judgment.
5. **Mandatory independent saved-score recount.** The verifier reproduces cipher witnesses and classification from saved scores, but does not independently recompute LM6 values or prove the search trajectory. It explicitly reports `model_scores_recomputed: false`. The latest preregistration requires a bounded independent recount of saved plaintext-plus-primer LM6 values using the exact pinned model, with a numerical comparison rule fixed and tested on synthetic data before adoption. The present implementation does not satisfy this requirement. The recount must not rerank candidates, change thresholds or alter the solver.
6. **Final target-specific preparation/evaluation and merged docket.** Implement and review the canonical-source and canonical-letter bindings without exposing known letters to the solver. Pin every new source and manifest, complete the scientific/admission records, and merge the final registration before target preparation. Declaring arbitrary input synthetic or renaming a mock flag is not a substitute for these steps.

The current work improves the reliability of a future experiment. It supplies no new target letters, no general cipher exclusion, and no candidate plaintext.

## Root publication addendum — documentation alignment only, 19 December

After the subsidiary review above, root aligned the current README with the reviewed latest preregistration: saved LM6 recomputation is mandatory unfinished adoption work, and the actual roster belongs in the pre-run docket while draft code verifies consistency from output freeze onward. The earlier README digest above is a historical review snapshot. The current README SHA-256 is `0098832cd509e95426508028180128db2f1b56f1498c09fac377f232f9868616`. Executable, reference, test and resource-manifest hashes are unchanged, as are all 25-test results. This additive note is by root; it does not manufacture another independent review or modify the historical engineering report.
