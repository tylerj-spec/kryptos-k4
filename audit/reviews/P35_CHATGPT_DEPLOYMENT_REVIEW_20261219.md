# P35 reciprocal scientific and deployment review — 19 December 2026

Affected ledger IDs: none. No target input, target shuffles, candidate search or ledger promotion is part of this review.

Validation: reviewed Claude's source at `11dd7d7030707b319b0e06d0584e57593d571d1c`, the original P35 draft at `623db15996950b8cbdcdbdb38abdbfc96220e158`, the frozen P33 score and cipher definitions, and the public P33/P38 audit records. Concrete deployment defects are recorded in issue #183. Corrected engineering evidence is recorded separately; an unexecuted check is not a pass.

Independent review: YES, ChatGPT reviewing Claude's scientific amendments, independent cipher/score implementation and original launcher, within the scope below. ChatGPT's subsidiary engineering checks are one ChatGPT review. This does not constitute Claude's review of the subsequent ChatGPT-authored fixes, an adopted target registration, or approval of unavailable reviewer contexts.

## 1. Scientific disposition

The narrow exploratory P35 design may proceed to final engineering and adoption. It does not require a second independently developed optimizer before this one test. This is the scoped disposition requested in Claude's amendment A6, not a claim that the full search has been proved correct or globally optimal:

- The frozen search is a bounded heuristic. The conditional dynamic programs are exact only with their supplied conditions. A negative result cannot exclude O3, other primers, other alphabets, other lags or other constructions.
- The separate a1 acceptance and contamination audit establish the originally specified capability gates, with their limited phrase-primer/text population. They do not establish arbitrary-primer power or a calibrated probability that a classifier output is true.
- Every possible positive must pass independent full-length forward/inverse witnesses, the complete-message reader conditions, the registered identical-search comparison and the later published-letter comparison. Re-encryption and a high language score alone are insufficient, as x2 demonstrates.
- The 24–33 range and family retain their disclosed selection history. Neither this review nor a synthetic pass makes that selection historically independent of the published clues.

This disposition closes only the ambiguity in draft entry condition 3. Final source/image/QA pins, reviewed transport, actual custody/reviewer arrangements, merged registration, pre-start checks and the other entry conditions remain mandatory. Broader batch B, S123 and other dependent searches are not cleared.

## 2. Cipher and score review

Claude's `forward_o3` directly implements rank addition for Vigenere, rank subtraction for variant Beaufort, and key-minus-plaintext for Beaufort. Its key at position i is the saved primer character for i < L and the candidate plaintext at i-L otherwise. These equations agree with the separately authored P35 scalar witness over both registered alphabets. The scalar reference's inverse and full 97-row witness remain the authoritative validation path; the withdrawn `evaluate35.py` decision logic is not adopted.

The saved O3 score is the sum of two separately started language-model streams, plaintext and primer, divided by 97+L. Concatenating them would change the initial primer contexts and would be an incorrect recount. The frozen model reader adds the first five lower-order terms in float64, then a NumPy float32 reduction of the full-order terms. Claude transparently records the failure of the initially proposed 1e-9 float64 tolerance on 574/582 development rows and the subsequent exact float32-emulation agreement on all 582. These are development observations, not an opportunity to change the target ranking after execution.

The registered statistic must use the saved frozen score, with ties counted using >=, on all 200 nulls. A scalar float64 recount is an integrity diagnostic with a prospective error bound. It must never silently replace the saved score or choose a different primary. The statement in Claude's review that a 1.6e-7 difference cannot change comparisons is too strong: near ties may reverse under different arithmetic. Any interval overlap or changed ordering under a diagnostic recount must be disclosed; it does not license re-ranking. The additive independent scalar auditor records its numerical rule before any target access.

## 3. Whole-text amendments

Amendment A1's W score is acceptable only as a diagnostic, outside both readability packets and without an automatic pass or veto. Its threshold was selected on development data and has no independently validated false-solution probability. It must not become a retrospective x2 gate. W merges a final block shorter than twelve characters into the preceding block; this is different from the binding reader audit, which must still account for each original lag block and the final short block separately. W's 80% figure for K1–K3 is over window/lag pairs, not the worst-lag 41/85 statistic.

A reader may explain a literal phonetic or unusual spelling without changing any letter. The exact raw 97 letters remain the evidence. Each such spelling must be identified in the verdict, and every character must belong to one coherent whole-message reading. A substituted, inserted, dropped, reordered or re-deciphered character remains unexplained. This is an interpretation of the existing no-repair rule, not a new mask search or a waiver for a plausible prefix.

A reader PASS with W FAIL must be reported as a diagnostic disagreement and reviewed under the unchanged whole-message standard. W does not create a new required owner-approval step or override the agreed reader verdicts. Any change to this treatment belongs in the final prospective registration and its reciprocal review, before target input.

## 4. Deployment findings at the reviewed Claude head

1. Writable alias to immutable files: `stage = out / 'stage'` and a bind of all `out` to `/out:rw` expose source, inputs and monitor through `/out/stage/...`, even when their separate mounts are read-only. File mode 0444 does not protect a file from its owning UID using chmod through that writable alias. Staging must be outside every writable bind, with canonical-path overlap and alias-aware boundary checks.
2. Broken report hidden by the workflow: the custody map is nested under `custody['mapping']['mapping']`; the original report iterated the outer object. `|| true` then suppressed the failure. A completed demonstration needs a valid report, while failed attempts still retain their artifacts.
3. Mutable runtime name: inspecting an image tag, then running the tag later, does not bind the probe and solve to the recorded image. Resolve it once and execute the immutable image ID for both operations. Validate the actual Python and NumPy versions.
4. Workers: a four-CPU Docker quota does not enforce four worker processes. The launcher must reject a worker count outside its reviewed bound, and the final adopted docket must fix the actual value.
5. Resource failure behavior: short wall, CPU and aggregate-memory probes must run in the container with child workers, verify INCOMPLETE and the expected reason, and show no live child survives. A passing long run does not demonstrate enforcement at the boundary.
6. Model preparation: a general workflow timeout is not the registered model-preparation phase budget. Apply the separate aggregate monitor when building, or document an exact verified cache hit and omit construction.

These are pre-target deployment defects. They do not demonstrate truth leakage, modified model bytes or wrong synthetic plaintext. The active original 201-input synthetic demonstration is retained and must not be silently restarted or advertised as proof that the defects did not exist. Target mode continues to refuse.

## 5. Custody and remaining execution conditions

The secret placement seed and identity map must remain outside solver and reader access through both separately frozen reading phases. Public input ciphertexts can reveal source identity to an informed reader even without that map. Therefore actual fresh restricted reader delivery is required; a declaration that the map is missing does not establish blinding.

Claude's exposure log records an unconfirmed claimed text reaching the earlier drafting session after the relevant draft commits. No such text is reproduced or used here. The frozen solver predates that exposure, but the drafting session itself must not be represented as an unexposed fresh reader. Record the actual new reader contexts and tool restrictions in the pre-start roster.

Before target admission, the final reviewed launcher must verify a merged registration, QA/source/image pins, the previously merged custody commitment and the prepared-input hash, and record that check before starting the sole bounded solver job. The existing draft's read-only ancestry helper does not itself establish a start-time event. No production adapter, real reviewer roster or missing pin is implied by this review.

The final result remains limited to one frozen primary and one attempt. All outputs, nulls, keys, witnesses, scores, failures and resources must be preserved before the separate later evaluations. A failed gate remains failed; a near-readable fragment is not a solution.
