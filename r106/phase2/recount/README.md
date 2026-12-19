# Independent R106 Phase 2 recount

This is a **SAME_MODEL_SEPARATE_CODE_PATH_RECOUNT**. Its author is `/root/lm6_recount`, ChatGPT / GPT-6 Astra Pro. The source was written without opening the registered Phase 2 challenge/truth/model bytes or any joint, baseline or evaluation outputs. Source schemas, registration and manifest metadata were available. This is not a different-model/person review or concealed recovery test.

The program imports only the standard library. It neither imports nor executes `kernel106.py`, `reference106.py`, `protocol2.py`, `evaluate2.py`, S105, or any optimizer. Cipher encryption, decryption, primer derivation, quadgram quantization/scoring, counter streams, public construction and outcome rules are separately expressed here.

## Fixed contract

The registered author source is `b1f71c11410b3cbbd082ee90384d9211fa59d367`, the named source review is `c35696c1e38cd71fe92d02be42278de2e1f78da9`, and readiness is `a5371f6142b573143a335b03df7f8f26c102d293`. The canonical registration and all four author manifest digests are fixed in the source. Root supplied only the following published freeze identifiers and completion status while this source was being written; no outcomes or artifact contents were read. The CLI values must match these pins and form the registered readiness → joint → baseline → evaluation ancestry, with distinct later phases.

| Phase | Fixed output commit |
|---|---|
| Joint | `fddad6632497e399f877d6db99137586605b20e7` |
| Baseline | `975ed2be0207299fe8f6e0e9fe8f24917c92910c` |
| Evaluation | `0687d4af24a685af77580bc760a3e24b1becc599` |

The separately supplied evaluation manifest SHA-256 is `c5d0be4723e23c9ce9c93e9c4842a2859afefc7aef1ed22ea13ee336ef4e239d` and is also checked before its contents are used.

The actual recount must run under the unchanged aggregate wrapper with **300 seconds wall, 300 seconds aggregate CPU, 2048 MiB, zero retries**, using this directory's `QA_MANIFEST.json` and fixed `RECOUNT_RESOURCES.json` log. A report is never overwritten. Source/review failures produce `GATE_FAILED`; missing later freezes or a failed input job produce `INCOMPLETE`; neither can become PASS. An input resource failure is considered before expecting a complete case-file set. A failed preflight may therefore be represented by its frozen attempt and resource receipts alone.

The recount report itself is written before its external wrapper exits. Its internal `PASS` is admissible only together with a subsequently **COMPLETE** recount resource receipt within the registered caps. Retain both, including failures. This code does not grant another run after interruption.

## What is checked

- Every file in each frozen source/input/output manifest is hashed. Frozen output trees must equal their manifests. Successful joint, baseline and evaluation bundles must contain exactly **208, 18 and 6 files**, respectively, including attempt/resource receipts. Regular Git files only are accepted. Individual blobs are capped at 256 MiB; they are not persistently cached.
- The public builder is independently reconstructed after all successful answer freezes are admitted. This verifies the reused prose, key streams, uniform controls, shuffled routes, reset primers and discrepancies, shuffled case order, opaque IDs and challenge schema. It is deterministic input verification, with no model scoring or optimization.
- Model bytes must match the registered SHA-256 and exact headerless `26**4` float32 size. Little-endian float32 values are read with `struct`, checked for finiteness and converted using binary64 multiplication by 10000 and ties-even rounding. No NumPy scoring code is imported. The scalar score sums all 94 quadgrams of each 97-letter text.
- Every initial/strict-improvement history record, all 225 final records and both baseline records receive full forward encryption, independent inverse reconstruction, all-rank/start checks, inverse-B and derived-primer checks, and scalar score verification. Counts refer to records; equivalent repeated keys/texts are not deduplicated.
- Separate SHA-counter code reconstructs all initial states and the registered draws for all 100 starts, including rejection sampling and one acceptance word per proposal. It checks 2,500,000 registered proposal counts and the fixed move totals. It does **not** construct or score transient proposals.
- Retention order, strict score improvement, saved best/final copies, first-on-tie/lower-start selection, nomination thresholds, exact positive/decoy/rival denominators and 80/90/95/97 endpoints are independently recounted. A nominated exact rival remains an equivalent plaintext requiring disposition, not a false-plaintext count.
- The two supplied-B adapters must be P00 then P09, use their frozen true B and exact registered seeds, call S105 once each with `trace=None`, and supply valid whole-message witnesses. Frozen baseline results cannot initialize the earlier joint job.
- Mandatory control totals, source/model pins, process identities, same-PGID claims, worker counts, per-case caps, aggregate resource receipts, exclusive attempt hashes and the complete reconstructed evaluation report are checked. This verifies the saved receipts, not continuous observations that were never recorded.

## Source freeze and named review before execution

`SOURCE.sha256` covers exactly `recount.py`, `test_recount.py`, both QA files and this README. Publish that manifest and its five files in an audit-source commit. A later separate review commit must contain `r106/phase2/recount/SOURCE_REVIEW.json` with:

```json
{
  "schema": "r106-phase2-recount-source-review-v1",
  "decision": "APPROVE_POST_FREEZE_RECOUNT",
  "audit_source_commit": "ACTUAL_40_HEX_COMMIT",
  "audit_source_manifest_sha256": "ACTUAL_64_HEX_DIGEST",
  "reviewer": "NAMED_REVIEWER",
  "reviewer_model_or_person": "ACTUAL_MODEL_OR_PERSON",
  "independence": "SAME_MODEL_CODE_REVIEW"
}
```

This is a schema example, not an approval. `DIFFERENT_MODEL_OR_PERSON` is accepted only when a real review warrants that label. No review receipt is fabricated by the author. The execution checkout must descend from the review commit, and all five local source files must still match the audit-source freeze. These gates run before any registered data/result/model access. Publishing and fetching commits remain the coordinator's responsibility; the auditor performs no network access or Git mutations.

After all freezes exist and root authorizes the actual recount:

```bash
python3 -B -I audit/run_bounded_agg.py \
  --manifest r106/phase2/recount/QA_MANIFEST.json \
  --log r106/phase2/recount/RECOUNT_RESOURCES.json -- \
  python3 -B -I r106/phase2/recount/recount.py \
  --audit-commit AUDIT_SOURCE_COMMIT --review-commit AUDIT_REVIEW_COMMIT \
  --joint-freeze JOINT_FREEZE_COMMIT --baseline-freeze BASELINE_FREEZE_COMMIT \
  --evaluation-freeze EVALUATION_FREEZE_COMMIT \
  --report r106/phase2/recount/RECOUNT_REPORT.json
```

Evaluation uses `r106/phase2/EVALUATION_OUTPUTS.sha256`, covering all `evaluation_v1/` files plus `evaluation_resources.json` and `evaluation_ATTEMPT.json`, matching the earlier bundle convention. Omitting a later freeze can only produce INCOMPLETE; all three are required for PASS.

## Artificial checks and limitations

`ENGINEERING_QA.json` fixes the separate **60 wall / 60 CPU / 512 MiB** artificial-check budget before the first check. Tests use analytic toy texts, constructed float32 bytes, artificial counter domains, malformed metadata and synthetic outcome rows. They open no registered model, challenge, truth or result files and call no solver. Use a fresh resource-receipt name for every source correction, retaining failed checks:

```bash
python3 -B -I audit/run_bounded_agg.py \
  --manifest r106/phase2/recount/ENGINEERING_QA.json \
  --log r106/phase2/recount/engineering_resources_v1.json -- \
  python3 -B -I r106/phase2/recount/test_recount.py
```

The actual recount also runs one analytic toy witness and seven deliberate corruption checks before registered data access, inside its 300-second allocation. Corruptions cover primer, final plaintext position, score, starts, inverse alphabet, ranks and alphabet permutation.

The first bounded development check passed ten tests. Static follow-up then identified that the documented relative aggregate-wrapper path needed normalization before the parent-command comparison. The correction accepts equivalent relative/absolute paths while continuing to reject wrong or duplicate manifest/log flags. A separate new resource receipt is retained for the final eleven-test suite; the first successful receipt remains intact. Neither suite performs a registered run or opens its data.

The retained transcript does not contain all transient candidate scores and acceptance decisions. This recount therefore cannot independently certify every transient decision or prove that no unrecorded improvement existed. It verifies the frozen source/work contract, deterministic draw consumption, recorded counters, retention order and all saved witnesses. No optimizer replay, polishing, extra restart, target access, concealed-panel generation or historical submission is implemented. Full inherited model-training provenance remains unresolved.
