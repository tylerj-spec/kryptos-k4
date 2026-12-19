# Independent recount of final R106 development version

This is an additive **SAME_MODEL_SEPARATE_CODE_PATH_RECOUNT**. It checks frozen
saved evidence; it does not run an optimizer. It imports only its own modules
and the Python standard library. No solver, kernel, literal-reference,
evaluator or earlier recount module is imported. Generic Git/schema admission
and some literal equations are carried forward from this auditor's separately
written V1 recount.

The source was written without opening registered V2 or V1 result contents,
registered challenge/truth files, or registered model bytes. Registration and
implementation source schemas were read. The coordinator supplied resource-only
V1 timing facts during the earlier prospective method review; those facts are
not scientific inputs to this recount. There is no different-model/person or
concealed-validation claim.

## Fixed scope

The registration is commit `c79e17ae63d762952b50c797ea2c9fd124e10fe5`,
`REGISTRATION.json` SHA-256
`1fd9c5050c6b63cd2eedacd19719072e8e4c25cc79dfed7d0275e84c72930ced`.
The model remains SHA-256
`d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43`.
Actual published author source, named review and readiness freezes belong in
`PINS.json`; an unfilled record fails closed before registered inputs can be
opened. These are provenance pins, never substitute approval receipts.

For all 25 cases, the recount independently checks:

- Every saved full-state role: both alphabet permutations, inverse B, constant,
  all chain starts and primer ranks, all 97 plaintext/rank positions, complete
  forward and inverse witnesses, and the integer quadgram score.
- Four initial role records derived from two independently generated initial
  states; each diagnostic initial is an exact separately recorded copy of its
  paired primary state.
- All 814 distinct RNG-domain receipts per case. SHA-256 counter blocks,
  rejection sampling and Fisher-Yates initialization are implemented here.
  Proposal-word rejection counts are recomputed. Fixed ordinary acceptance
  streams are counted without hashing unused values; every outer acceptance
  word is reconstructed exactly.
- Every immediate B-swap state, using a separate literal reconstruction from
  the recorded pre-current key. It does not call the fast update kernel.
- Every outer Metropolis decision, its temperature and exact word, strict
  pre/post current-reference continuity, accepted inner-best reference, and
  complete rejection rollback. References must already have been emitted.
- All state-copy origins and proposal coordinates, initialization best/final
  separation, B invariance within conditional work, visible global strict
  improvements, first-score ties, lower-start ties, and all final/winner copies.
- The exact schedule totals: 864,800 proposals/acceptance words per case,
  21,620,000 across the job, 10,000 outer decisions, 100 trajectories, 50 paired
  random initializations, and 20,350 final stream receipts.
- The 1,218 mandatory witness roles per case plus all recorded global
  improvements; exactly 400 outer rows and 1,270 progress writes per case.
- The 10,000-row/64-MiB hard output limits, ordinary 9,984-row/63-MiB limits,
  unused failure witness reserve on success, retained file sizes, cumulative
  byte-counter sums, and the exact final checkpoint/result accounting changes.
- Both the external resource receipt and the separate controller observation
  after resource serialization. Both must be complete and within the sixty
  second case limits. Their command, process-group, identity, cleanup, hashes
  and self-inclusive byte counts must agree.
- The primary-only recovery and nomination gates, diagnostic-only nominations,
  all positive/decoy/rival counts, every reported per-case literal endpoint,
  and exact equality with the frozen evaluator's report, job result and final
  progress record. A diagnostic success cannot rescue the primary.

The standard-library model reader requires exactly `4 * 26**4` little-endian
float32 bytes, the pinned digest, finite entries and no possible signed-64-bit
94-term overflow. A float32 value is exactly representable in Python binary64;
its product with 10,000 needs at most 34 significant bits. Python's ties-even
`round` therefore implements the registered table conversion directly. Each
97-letter witness is scored by 94 independent scalar index lookups and an
integer sum.

## What the saved evidence does not establish

This is not a replay of the 21.62 million transient conditional/joint proposals.
Their scores and individual acceptance decisions are not regenerated.
Transient acceptance counters are checked for valid bounds and consistent
aggregation. All outer decisions are reconstructed because their inputs and
words are retained. The recount checks every improvement visible in saved
states; it cannot establish that an unrecorded transient improvement never
occurred. Completeness beyond saved evidence relies on the reviewed frozen
source and the registered recording contract.

Elapsed time and overwritten progress-byte totals are observations, not values
that can be recreated from final files. The recount verifies their receipt
joins, caps, counter sums, exact write counts, retained byte sizes and final
self-inclusive transitions. It does not claim an independent measurement of
past CPU time or of every overwritten checkpoint's original bytes.

The unchanged public challenge/truth digests are required. Their schema,
identities, strata and positive/reset-rival forward/inverse constructions are
checked after all execution freezes are admitted. This is reuse of the fixed
exposed development panel, not regeneration or concealed custody.

## Source and execution gates

The actual recount has the separately registered **300-second wall and CPU,
2,048-MiB, zero-retry** budget in `QA_MANIFEST.json`. The parent must be the
unchanged aggregate wrapper with this exact manifest and fixed
`RECOUNT_RESOURCES.json` log path. The auditor leads that accounted process
group; its Git subprocesses remain within it.

Before registered data access, the executable checks its own source manifest,
local bytes, actual source commit, and a separately committed named review.
It then checks the author registration/source/review/readiness ancestry,
source/input/truth manifests, actual readiness and reviewed runtime metadata.
Only after complete joint and evaluation freezes, both wrapper receipts and
their provenance have been admitted are model, challenge and truth bytes read.
The exact complete file sets are 283 joint files and six evaluation files.
An INCOMPLETE wrapper receipt overrides apparent output success and missing
complete-file inventory. No incomplete run is counted as a recovery negative.

The coordinator publishes the source and then a real review receipt at
`r106/phase2_v2/recount/SOURCE_REVIEW.json`. Its required fields are:

```json
{
  "schema": "r106-v2-recount-source-review-v1",
  "decision": "APPROVE_POST_FREEZE_RECOUNT",
  "audit_source_commit": "ACTUAL_PUBLISHED_40_HEX_COMMIT",
  "audit_source_manifest_sha256": "ACTUAL_64_HEX_SOURCE_MANIFEST_DIGEST",
  "reviewer": "ACTUAL_REVIEWER",
  "reviewer_model_or_person": "ACTUAL_MODEL_OR_PERSON",
  "independence": "SAME_MODEL_CODE_REVIEW"
}
```

This is a schema illustration, not an approval record. A valid different-model
or person review may instead carry `DIFFERENT_MODEL_OR_PERSON`; the auditor
does not infer that status from a separate agent or context.

After actual source/review publication, all execution freezes and coordinator
authorization, the fixed invocation is:

```sh
python3 -B -I audit/run_bounded_agg.py \
  --manifest r106/phase2_v2/recount/QA_MANIFEST.json \
  --log r106/phase2_v2/recount/RECOUNT_RESOURCES.json -- \
  python3 -B -I r106/phase2_v2/recount/recount.py \
  --audit-commit ACTUAL_AUDIT_SOURCE_COMMIT \
  --review-commit ACTUAL_NAMED_REVIEW_COMMIT \
  --joint-freeze ACTUAL_JOINT_FREEZE \
  --evaluation-freeze ACTUAL_EVALUATION_FREEZE \
  --report r106/phase2_v2/recount/RECOUNT_REPORT.json
```

An existing report, including a symlink, is refused. Reports are create-only.
Hash/schema/witness contradictions produce `GATE_FAILED`; incomplete resources
or a missing later freeze produce `INCOMPLETE`; both return nonzero. An internal
`PASS` remains conditional on the enclosing wrapper subsequently reporting
COMPLETE. Publication/fetching and one-attempt enforcement across machines
remain coordinator responsibilities. No frozen record is overwritten.

## Artificial engineering evidence

`ENGINEERING_QA.json` was written before the first test invocation. Its fixed
allocation is 60 seconds wall/CPU and 512 MiB. Tests create artificial float32
bytes in memory and synthetic text/keys only. They import no author modules and
open no registered inputs, truth, model or result files.

The first 11-test run covered core mathematics, streams and state boundaries.
The second 16-test run added the complete case schema, self-inclusive output
accounting, post-resource-write cap rejection and primary-only outcomes. Both
passed; both resource receipts are retained. Detailed measurements and hashes
are recorded in `ENGINEERING_RESULTS.json`.

The complete artificial record fixture has 1,218 saved witnesses and 400 outer
summaries, built with an explicitly artificial zero score table. It is a test
of the saved-evidence contract. It does not claim that its unrecorded inner
transients or overwritten checkpoints were generated by a real search. Tests
also reject corrupted words, reference origins, state copies, ties, primer,
plaintext, ranks, score, inverse alphabet, float32 size/hash/nonfinite entries,
progress-write counts, byte totals and post-write deadlines.

No registered recount has been executed during source preparation.

## Source module naming correction

The Git admission module is named `git_records.py`. Its former basename
matched the repository guardrail's output-name classification during source CI.
`SOURCE_NAMING_CORRECTION.md` records this source-only correction and its bounded
import-resolution check. The earlier engineering summary and resource receipts
remain unchanged historical evidence for the earlier source names and hashes.
