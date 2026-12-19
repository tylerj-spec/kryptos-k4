# R106 phase 1 source review

Reviewer: ChatGPT, GPT-6 Astra Pro, primary coordinating agent.

Reviewed source commit: `ca848a6e534e90730969c255bc26fe3c1d8c0759`.

Decision: **APPROVE_PHASE1_SOURCE_AND_RUN**, one registered synthetic engineering job only.

Independence: **SAME_MODEL_CODE_REVIEW**. The implementation author and this reviewer are separate agents of the same model. The literal reference is a separately written code path; this is not a different-model scientific promotion or recovery-power certification.

## Scope and chronology

The unchanged registration was published at `20cd1d7e71b59b0e6953f9a919da7531a9cb46ab` before implementation, then merged in PR #184. The source freeze follows that registration. The independently verified R105 prerequisite allows this next synthetic development step under the adopted rolling operating procedure. This review permits neither target input nor a recovery experiment.

The source manifest SHA-256 is `814eca34e493f546ed567d6db98aadde9b3603c46484a1b536c38c6dbc7c97ce`; the input manifest SHA-256 is `c2d942336feb63016a970eec6d14f0a8fd820e130248e57e5ed2c00d8316f874`. Every listed local file was hashed against its manifest before source publication. The reviewed reference is `r106/reference106.py`, SHA-256 `24f5b2db2ecf09034bbbb9a64850d752e893244111d12928901bbf2a3027ad37`.

## Algebra and separate implementation

I checked the recurrence against the registered encryption equation. With sigma equal to minus the product of the two signs, the chain starts, influence matrix and constant vector give the same rank recurrence as the literal decoder. Swapping two inverse-B entries changes a rank by the signed rank difference times the difference of their matrix columns. Changing the constant changes ranks by its signed constant-vector multiple. Changing a chain start affects exactly that chain with the registered alternating or constant sign. An A swap changes only the rank-to-letter map.

The primer is recomputed from the first L ciphertext ranks and the proposed chain starts after every move. Reusing the original primer after a B swap would be wrong. The author included an explicit small counterexample test for this failure mode. The literal reference derives B from its inverse permutation and recomputes the whole recurrence without importing the optimized kernel, matrix construction or delta formulas.

The primary and reference score readers separately decode the same pinned float32 table. Both convert to the registered integer scores using nearest ties to even. Conversion arithmetic is exact before rounding for these float32 values promoted to float64. The registered control phase compares every converted table entry and every changed-state score. The full 94-window rescore is included in production time. The signed int64 intermediate arrays safely cover the 97-position influence calculations.

## Fixture recipe, schedule and controls

I reviewed the ASCII normalization, ten fixed public paragraphs, twenty lag/sign controls, SHA-256 counter construction, unbiased rejection sampling and Fisher-Yates permutation recipe. The proposal and acceptance streams are separate. Four starts per fixture use the fixed 250-proposal schedule, yielding 10,000 proposals and equal totals for all four move classes. The acceptance word is consumed for every proposal. Strict improvement retains the earliest state on ties.

The controls cover all twenty lag/sign combinations, all four move classes, boundary positions, valid forward/inverse round trips, malformed inputs, deliberately corrupted plaintext/ciphertext, and a skipped decoder state update. These controls still must pass in the one registered job; source review does not substitute for that result.

## Timing and state validation corrections

During review I required two corrections before source freeze. The driver now checks the proposed ranks, plaintext, primer, score and acceptance decision with the literal reference **before applying** the decision. Production timing is split around that reference check: construction/decision and application/retention/bookkeeping both count. Reference checks and audit-file writes remain separately accounted.

The overall-best initialization and copies across the four starts also count toward production setup or proposal time. Scalar checks independently verify current, start-best and overall-best states and strict tie handling. The cost projection is the unchanged registration formula: measured startup plus matrix setup plus four-start setup plus one hundred times the measured 1,000-proposal production cost. Every one of the ten fixtures must remain at or below 45.000 seconds. This is an engineering projection on the recorded environment, not a promise about recovery time or another machine.

The final counters now distinguish 40 completed starts, 80 final start/best witnesses and ten overall-best witnesses. Initial bests and every strict retained improvement are additionally written with full keys and forward/inverse witnesses. Compact proposal rows and atomic progress snapshots preserve partial evidence if the job fails.

## Execution boundary and interpretation

The driver requires real registration/source/review Git ancestry and matching file bytes, a source-specific readiness receipt, the frozen Python/NumPy environment, explicit single-thread numerical settings and the aggregate resource wrapper as its direct parent. It accepts only the fixed public fixture file and fixed output directory. An existing run directory is refused. There is no arbitrary ciphertext input, hidden test, target input, retry or S105 call.

The single job is limited to 600 wall seconds, 600 aggregate CPU seconds, 2,048 MiB, one worker, 10,000 proposals and zero retries. The wrapper receipt overrides any provisional engineering verdict. Output and resource receipts must be frozen before interpretation, then independently recounted. Any failure is retained; a corrected attempt would require a separately registered successor.

The QA mode follows R105's schema convention for intentionally exposed synthetic truth. It is explicitly not a blind recovery claim. No failed blind-input tripwire caused a mode change. Complete inherited quadgram training provenance remains unresolved and is disclosed; this phase makes only a correctness/cost claim using those pinned bytes.

No registered profile or twenty-fixture control suite had been run at review time. Six separate artificial engineering checks had passed. A later **FEASIBLE_FOR_DEVELOPMENT** result would permit only planning the next synthetic recovery stage, with its own controls and preregistration. It would establish no K4 plaintext, no cipher-family identification and no exclusion.
