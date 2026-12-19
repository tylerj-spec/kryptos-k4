# R106 phase 1 post-freeze recount

**Status: source prepared for review and publication; not executed.** No result
artifact was read while writing this auditor. The result commit and manifest
digest below were supplied by root as freeze metadata only.

This is a `SAME_MODEL_SEPARATE_CODE_PATH_RECOUNT`. It is engineering review of
one already frozen transcript. It is not different-model review, a second
profiling job, a recovery experiment, or a target search.

## Fixed scope

The auditor reads these immutable inputs from Git:

| Input | Fixed identifier |
| --- | --- |
| Original registration commit | `20cd1d7e71b59b0e6953f9a919da7531a9cb46ab` |
| Author source commit | `ca848a6e534e90730969c255bc26fe3c1d8c0759` |
| Author `SOURCE.sha256` digest | `814eca34e493f546ed567d6db98aadde9b3603c46484a1b536c38c6dbc7c97ce` |
| Author `INPUTS.sha256` digest | `c2d942336feb63016a970eec6d14f0a8fd820e130248e57e5ed2c00d8316f874` |
| Result commit | `8d94eae67c695c0d2bccacce7db17d24fa1622d5` |
| Result manifest | `r106/RESULTS_PHASE1.sha256` |
| Result manifest digest | `e00c0bc8bea136ce42f190fce806801e3d0f1c271934e60282d0927360205340` |

The result manifest must cover exactly every file in `r106/run_phase1_v1/`,
plus `r106/phase1_resource.json` and `r106/RUN_READINESS.json`. A complete run has
the ten writer-defined run files: `STARTED.json`, `PROGRESS.json`,
`CONTROLS.json`, `PROPOSALS.jsonl`, `RETAINED.jsonl`, `FIXTURE_RESULTS.json`,
`FINAL_STATES.json`, `ORACLE_DIAGNOSTICS.json`, `RESULTS.json`, and
`WRITING_TIME.json`. Missing files, extra run files, duplicates, and hash
mismatches cannot produce a passing recount. Frozen failure or incomplete
wrapper evidence overrides any provisional feasibility verdict.

The frozen 26^4 quadgram model is checked for its registered SHA-256, exact
little-endian binary32 size, and finite entries. Values are multiplied by
10,000 in binary64 and rounded to nearest, ties to even. Integer scoring uses
all 94 windows. No model is trained or replaced.

## Independent and shared code boundaries

The recount implements its own SHA-256 counter stream, rejection sampling,
Fisher–Yates shuffle, fixture reconstruction, schedule accounting, transcript
state transitions, retention bookkeeping, timing sums, projection decisions,
schema checks, hash checks, and Git freeze checks.

It executes the already frozen, separately written `r106/reference106.py`
literal cipher and scoring reference from its checked Git blob. Its SHA-256 is
`24f5b2db2ecf09034bbbb9a64850d752e893244111d12928901bbf2a3027ad37`.
The auditor shares that reference with the author's in-run verification; it
does not claim an independent second implementation of every reference helper.
It never imports `kernel106.py`, `fixturegen106.py`, or `phase1.py` and never
invokes an optimizer, influence-matrix update, solver, timing repeat, or retry.

Each of the 10,000 saved proposal rows is matched against the registered
coordinates and random words. The auditor reconstructs only that recorded
proposal with the literal reference and checks its score before checking the
logged acceptance and retention decisions. This is a linear verification of a
fixed transcript, not a new run that generates candidate choices or measures
search cost.

## Exact checks

The recount checks:

- All ten exposed profiling fixtures and twenty correctness-fixture recipes,
  including the registered paragraph normalization, keys, supplied lag/signs,
  derived starts, ciphertext, and forward/inverse round trips.
- Exactly ten fixtures, four starts per fixture, 250 proposals per start,
  1,000 per fixture, 10,000 overall, 250 of each proposal type per fixture,
  and 2,500 of each type overall. Starts 0 and 2 have type counts
  `[63,63,62,62]`; starts 1 and 3 have `[62,62,63,63]`.
- Every proposal and acceptance stream word, including any rejection-sampling
  words; exactly 1,000 acceptance words per fixture even for improving moves.
  Initial states are rebuilt from their separate start domains and do not use
  planted keys or oracle diagnostics.
- Every old and proposed integer score, Metropolis decision at fixed
  temperature 3.5, applied/rejected state, strictly improving retention decision,
  overall-best update, and first-on-tie selection.
- Retained history in exact fixture/start/proposal order: all 40 initial bests
  followed by every logged strict improvement. The total must be
  `40 + strict_improvements`.
- All 80 final start records and ten global-best records in the exact writer
  order, including A, B, inverse b, c, starts, derived primer, 97 ranks,
  plaintext, integer score, provenance, nomination label, and the complete
  saved forward/inverse witness. Each witness is independently regenerated
  with the literal reference; the saved `valid` flag is insufficient.
- All 30 oracle diagnostic states, positional agreement, affected-chain
  counts, and the forty random-initial scores. These are checked after the
  independent initialization/schedule reconstruction and have no selection
  role.
- Control report coverage and its registered counts: 20 fixtures, 320 changed
  states, 76 plaintext and 76 ciphertext corruption checks, 20 lost updates,
  180 malformed rejections, 20 round trips, 80 acceptance cases and 20
  retention cases. The original full control job is not executed again.
- All final progress counters and duplicated report fields, including 10,000
  reference comparisons, 40 completed starts, 80 final start witnesses and ten
  global witnesses. Frozen source and receipts must report zero S105 calls and
  zero retries.

Malformed JSON, duplicate keys, nonfinite numbers, wrong scalar types in exact
fields, unknown proposal fields, missing or extra rows, changed hashes and
changed states fail closed. Inputs are read from immutable commits, never from
the working tree's result directory. Blob and total-read size ceilings also
bound accidental oversized inputs.

## Cost and resource verdict

For each proposal the recount checks that its two positive, resolved timed
regions sum to `production_seconds`. It repeats the original chronological
floating-point accumulation order for each start, fixture and proposal type,
rather than regrouping sums and introducing avoidable last-bit differences.

Each of the ten projections must equal, without rounding before comparison:

```text
startup_seconds
+ matrix_setup_seconds
+ sum(four start setup times)
+ 100 * sum(all 1,000 production proposal times)
```

The threshold is **45.0 seconds for every fixture**, leaving fifteen seconds
below the registered future sixty-second case ceiling. The maximum, median,
all ten values and per-fixture Boolean decisions are checked. A consistent
cost miss yields a passing audit with engineering verdict `COST_NO_GO`.

Reference/audit time and output-writing time overlap in the author's
instrumentation; the recount does not incorrectly add them as disjoint
categories. It checks finite timing fields, timer properties and writing-time
chronology. It does not remeasure elapsed durations or certify timer accuracy.
Exact fixed NumPy array byte counts are recounted. The runtime-dependent Python
scalar-model memory estimate is retained and checked as a positive integer;
the wrapper's resource verdict remains authoritative.

The original wrapper receipt must be COMPLETE, exit zero, and within 600
seconds wall, 600 seconds aggregate CPU, and 2,048 MiB sampled aggregate RSS.
Its command must bind the one registered driver/readiness/output command and
its budget must match. INCOMPLETE, a nonzero exit, or overrun takes precedence
over a provisional `FEASIBLE_FOR_DEVELOPMENT` result. The wrapper's 250 ms
sampling limitation is unchanged; this recount does not certify unobserved
memory spikes or executions outside the frozen job.

## Review, source freeze and eventual execution

No execution is authorized by the existence of these files. Root will review,
publish and supply the actual audit-source commit before running the auditor.
The named `SOURCE_REVIEW.json` must approve the exact code, budget and README
hashes with `SAME_MODEL_CODE_REVIEW`, and explicitly state that no execution
was performed for that review. All four files must be present at the supplied
audit-source commit, and their local bytes must match those committed bytes.
The original author's source must be an ancestor of that audit-source commit.

The result freeze was published while this source was being written. The
chronology requirement is therefore a separately committed and reviewed audit
source **before recount execution and result inspection by this auditor**, not
an impossible requirement that this later source precede the already published
result commit. The result hash is fixed above and cannot be changed at the CLI.

Only after root's source freeze and authorization, use a fresh report and log:
All referenced commit objects must already exist in the local repository; the
auditor never fetches branches or falls back to working-tree result files.

```bash
python3 -B -I audit/run_bounded_agg.py \
  --manifest r106/recount/QA_MANIFEST.json \
  --log r106/recount/RECOUNT_RESOURCES.json \
  -- python3 -B -I r106/recount/recount.py \
  --audit-source-commit ACTUAL_PUBLISHED_AUDIT_SOURCE_COMMIT \
  --result-commit 8d94eae67c695c0d2bccacce7db17d24fa1622d5 \
  --report r106/recount/RECOUNT_REPORT.json
```

The recount's fixed budget is **120 seconds wall, 120 seconds aggregate CPU and
512 MiB**. Its direct parent must be the unchanged aggregate wrapper using this
manifest. It accepts no alternative fixture, model, seed, tolerance, proposal
budget, target file or optimizer command. The report must be a new file directly
inside `r106/recount`; existing paths are never overwritten.

A successful recount exits zero and reports `status: PASS` plus either
`FEASIBLE_FOR_DEVELOPMENT` or `COST_NO_GO`. A discrepancy exits 2 with
`GATE_FAILED`. A failed original resource receipt exits 2 with `INCOMPLETE`.
The report records the audit/author/result commits, file hashes, review labels,
input hashes, original resource receipt, exact counts, reconstructed stream
counts, per-start summaries and all cost projections. Nothing is written back
to the author source, inputs, result manifest or frozen run directory.
