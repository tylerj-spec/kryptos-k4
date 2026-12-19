# Original R105 replay: the frozen GO reproduces

Date: 19 December 2026.

Affected ledger IDs: L194. This is additive verification evidence; no frozen ledger or experiment file was edited.

Validation: one execution of the original hash-checked `run105.py` and `solve105.py`, with the original inputs, seeds, search settings, thresholds and resource limits. The run completed. Every recorded non-timing result value matches the original freeze.

Independent review: ChatGPT reran the fixed Claude-authored algorithm. This is independent execution, not an independently implemented solver. The mathematical review and the separate sealed fresh-text panel are distinct audit components.

## Decision

**The original R105 conditional synthetic GO is computationally reproducible.** The comparison status is `MATCH_EXCEPT_CLOCK_FIELDS`, with **zero non-timing differences**. All fifty M1 rows, all thirty M2 rows, all ten E1 rows, every gate result, solver setting and recorded source digest agree with `r105/run_v1/RESULTS.json`.

The only exempted JSON field names are `wall_s`, `cpu_s` and `cpu_after_s`. The output files are not byte-identical: their recorded clocks differ. `COMPARISON.json` records both file hashes and the complete empty non-timing difference list.

This verifies an original conditional solver experiment. Its main study supplies the cipher alphabet B, lag and signs, with F = A. It does not demonstrate joint recovery of two unknown alphabets or any recovery of K4.

## Recounted outcomes

The comparator independently recounts these endpoints from the fifty saved plant rows. A match means a synthetic plaintext letter in its correct position, across the entire ninety-seven-letter test message.

| Endpoint | Original freeze | Replay |
|---|---:|---:|
| Exactly 97/97 letters | 17/50 | 17/50 |
| At least 95/97 letters | 31/50 | 31/50 |
| At least 90/97 letters; registered primary recovery endpoint | 42/50 | 42/50 |
| At least 80/97 letters | 45/50 | 45/50 |
| At least 90 letters, lags 1 through 5 separately | 9, 8, 9, 9, 7 out of ten each | 9, 8, 9, 9, 7 out of ten each |

Thus the reported 84% recovery figure means **42/50 with at least ninety correct letters**. Exact full-plaintext recovery is **17/50, or 34%**. The replay supports the distinction already made in `r105/audit/ERRATUM_1.md`.

The gauge gate passed 100/100 plants, the sign-reflection gate passed 100/100, and the stage-one reference comparison matched all 1,020 points. The original G3 check reported zero failures among 100 solver outputs. Both registered GO bars pass again: at least 35/50 primary recoveries with at least 5/10 at every lag, and at least 90% of primary recoveries strictly above the maximum null score.

The maximum score among the thirty nulls is again **-458.8817**. All 42 primary recoveries exceed it. However, **seven of the eight plants below ninety correct letters also exceed it**. The score comparison therefore does not certify a correct plaintext. The unchanged diagnostics again attribute five of the eight misses to the scorer, with the other three lost at stage one, stage three and annealing respectively.

The exploratory E1 study completed all ten plants without triggering its original time guard. Its best sign class is correct in 10/10 cases, with at least ninety correct letters in 8/10. These recorded results also match exactly.

## Execution and provenance

The replay ran from a separate minimal directory, with output directed to this new audit directory. Original `r105/run_v1/` files were not overwritten. The runtime contained the two R105 source files, the original autokey implementation, original Carter OCR input, original quadgram model, QA resource manifest and aggregate resource wrapper. The Carter file is absent from this checkout; its original tracked Git blob supplied the copy and digest verification. Its content hash matches the original protocol manifest.

All twelve entries in the original protocol, source and output manifests matched before execution and were reverified afterward. All seven runtime files, including the QA manifest, were also reverified after execution. The pre-run manifest is retained as `INPUT_SOURCE_MANIFEST.json`; the execution receipt binds its SHA-256 digest.

| Execution detail | Observed value |
|---|---|
| Start | 2026-12-19 16:09:49 UTC |
| Finish | 2026-12-19 16:21:43 UTC |
| Wrapper result | COMPLETE, exit code 0 |
| Wall time | 713.021 seconds |
| Aggregate CPU time | 711.788 seconds |
| Aggregate sampled peak resident memory | 447.7 MiB |
| Original enforced caps | 1,800 wall seconds; 1,800 aggregate CPU seconds; 2,048 MiB |
| Original E1 CPU guard | 1,300 seconds, unchanged |
| Solver invocations / retries | One registered run; zero retries |
| Python / NumPy | 3.12.16 / 2.3.5 |
| Worker setting | Original source sets OpenBLAS, OMP and MKL thread counts to one |

Execution occurred in the connected ChatGPT workspace, not the user's personal laptop or GitHub Actions. The process has finished. No replacement run, new environment or adjusted search was used.

The original CI configuration specifies Python 3.11 and a broad NumPy range. Despite the documented environment difference, this execution reproduces every non-timing value. The precise original NumPy version is not asserted.

## What remains outside this replay

1. **Fresh-text generalisation and separation of solver and truth.** The original runner generates and evaluates its plants in one process. Its optional truth diagnostic is consulted after the winner is selected; this replay preserves that original arrangement. It is not a newly sealed test. The concurrently registered eighty-case audit panel is separate; none of its private truth was read or used here.

2. **Full retained encryption witnesses.** The original G3 verifies the recurrence from the lag onward. The mathematical model permits completion of the free additive primer, but the original output file does not retain an explicit full ninety-seven-position witness. Reproduction of that check does not repair the historical recording limitation. The separate panel has its own full-witness requirement.

3. **An independently written solver.** The replay uses identical original source, model and text. Independent execution can reproduce the same implementation error. The separate mathematical review addresses equations and invariants; this report does not replace it.

4. **Other audit items and K4.** No K4 ciphertext entered this runtime. This replay does not close every R102–R105 claim, resolve the separate R114 issue, verify S123, authorize an unregistered target search, or supply a candidate K4 plaintext.

This result satisfies the original-execution portion of the R105 prerequisite review. The root auditor should combine it with the mathematical findings and the fresh-text panel when recording the scoped R105 disposition and deciding the existing conditional R106 work order. The computation supplies no basis for a blanket Batch B closeout.

## Evidence in this directory

- `REPLAY_RESULTS.json`: the unchanged runner's reproduced result object.
- `RESOURCE_LOG.json`: original aggregate wrapper's resource and completion record.
- `LIVE_RECEIPT.json`: exact launch command, runtime, cap, input-manifest digest and final status.
- `STDOUT.txt`: captured original runner and resource-wrapper output.
- `INPUT_SOURCE_MANIFEST.json`: original frozen hashes and execution environment.
- `compare_replay.py`: exact structured comparison plus independent aggregate recount and digest checks.
- `COMPARISON.json`: comparison outcome, recounted endpoints, digests and verification paths.
- `REPLAY_SCOPE.md`: scope and comparison rules prepared before seeing this replay's output.
- `CHECKS.sha256`: hashes for all stable artifacts in this directory.

From the repository root, `sha256sum -c audit/reviews/r105_original_replay_20261219/CHECKS.sha256` verifies this bundle. The recorded comparison can be inspected directly; no new solver execution is needed.
