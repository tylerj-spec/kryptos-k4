# One public fixture in the corrected P35 runtime

This engineering replay closes the real-model packaging gap left by the short dummy-model boundary and resource
controls. It uses only the already-public P33 rehearsal-1 challenge **C0051**, with its fixed original ciphertext.
It does not generate a fresh capability panel, repeat the 201-input demonstration, read a truth/seed, or run K4.

The harness and workflow must be committed before execution. `run` refuses a dirty Git checkout. There is no
input-ID, input-file, ciphertext, solver-menu or target-mode override. The scope remains an engineering replay,
and every receipt says `production_admissible: false` and `fresh_power_claimed: false`.

## Execution contract

1. On an Ubuntu 22.04 hosted runner, verify the digest-keyed cached R59 model or build it with the unchanged
   `build_model.sh` under the existing optional-model limits: 3,600 wall seconds, 7,200 aggregate CPU seconds and
   8,192 MiB. The model must match the exact registered SHA-256. This is the explicit engineering use of that
   prospective budget; it does not adopt a target experiment.
2. Pull `python:3.11-slim-bookworm`, retain its image inspection, and create a new temporary build context whose
   `FROM` uses the pulled immutable repository digest. The tracked Dockerfile is unchanged. Retain the exact
   generated Dockerfile, requirements and base-digest receipt. Resolve the built runtime once to an immutable image
   ID, which is used for both boundary checks and the solve.
3. Verify the original protocol SHA-256, all 21 content pins and the sorted 22-path allowlist including the
   protocol. Copy only those source files, the separately pinned aggregate wrapper, one ciphertext-only JSON and
   its budget. The exact pinned model is a separate read-only mount. Source, monitor and input roots are disjoint
   from the fresh writable output mount; no checkout, old answers, corpus, truth, seed or evaluator is mounted.
4. Apply the corrected launcher's actual mount/network/non-root/runtime checks. Python 3.11, NumPy 2.2.6 and
   single-thread numerical settings must match. Preserve the observed patch version and mount flags.
5. Run the unchanged full `run_frozen.py` once with four workers, all competing families and the original
   classifier. Limits are **600 wall seconds, 600 aggregate CPU seconds and 12,288 MiB**, enforced by the exact
   unchanged aggregate wrapper inside the container namespace. The original **300 reported CPU-second per-case
   limit** is checked after features complete; it is not represented as a per-task watchdog. No retry is allowed.
6. Independently verify the saved eight-family feature menu, timing fields, exact answer/input/protocol/model
   hashes, classifier output and all **8 × 97-position forward witnesses** with `p35_reference.py`. Compare the
   complete new C0051 answer object with its already-public original answer object, including label, confidence,
   ranking, z values, plaintext and claim whenever present. Global answer-document hashes necessarily describe
   different input files and are checked against their respective documents rather than compared as equal.
7. Run the new independent `score_recount.py` on the one saved feature row under a separate **300 wall-second,
   300 aggregate CPU-second, 2,048-MiB** budget. Its fixed production model pin and numerical envelope must pass.
   Keep the saved scores and candidate unchanged.

The receipt binds the entire original public challenge and answer file hashes, the exact one-case input hash,
all staged source/model/budget hashes, source Git commit, actual runtime image ID, pinned base-image evidence,
boundary observations, complete outputs, resource logs, witness report and score recount. Failures remain
INCOMPLETE with retained artifacts; a successful exit cannot be silently substituted for missing evidence.

## Scope and next boundary

`.github/workflows/p35-real-model-smoke.yml` triggers only when its own workflow or this new smoke harness changes
on the designated engineering branches. Changes to result artifacts or the score auditor do not automatically
repeat the solver. The job uploads complete failure evidence and suppresses no required failure.

This replay may demonstrate that the corrected runtime reproduces a spent public example. It adds no fresh
recovery-power evidence and supplies no K4 result. The actual target registration, reviewed admission launcher,
pre-start merged custody check, fixed reviewer roster and restricted reviewer contexts, target image/source pins
and final QA/adoption review remain separate requirements. No local smoke execution is claimed by this source.
