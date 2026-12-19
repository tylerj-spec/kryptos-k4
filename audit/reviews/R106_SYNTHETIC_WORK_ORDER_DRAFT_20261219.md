# DRAFT R106 work order: bounded joint-alphabet synthetic development

Date: 19 December 2026.

Affected ledger IDs: none added. This develops the existing R106 item; L194 supplies a narrowly verified prerequisite.

Validation: planning only. No experiment was executed to prepare this document.

Independent review: ChatGPT draft for Claude implementation and ChatGPT audit. This is not a frozen preregistration or a new scientific result.

## 1. Authority, dependency and exact question

The approved [R102–R107 batch work order](BATCH_WORK_ORDER_R102_R107.md) already includes synthetic R106, conditional on an independently verified R105 GO. The [19 December scoped disposition](R105_SCOPED_DISPOSITION_20261219.md) clears that narrow prerequisite for **F = A**. It does not clear a target search. The original batch specifies no numerical R106 recovery bars or resource allocation: **every numerical proposal below is DRAFT and must be fixed in the reviewed preregistration before execution**. No additional blanket permission request is needed for valid work within the standing batch authority.

Commit and push the development preregistration before implementation, then freeze each declared source version before its measured job. This draft is the reviewable proposal for that registration, not an executable approval record.

Question: can a bounded solver recover a ninety-seven-letter synthetic plaintext while **both A and B are unknown arbitrary permutations**, with plaintext feedback through A?

Use the original model, writing `a = A^-1` and `b = B^-1`:

    b(C_i) = s1*a(P_i) + k_i                         mod 26, i < L
    b(C_i) = s1*a(P_i) + s2*a(P_(i-L)) + c           mod 26, i >= L

Unknowns are P, A, B, c and the L additive primer ranks k. **Initially supply L in 1–5 and the sign pair**; this isolates the joint-alphabet difficulty. Both alphabets remain completely hidden. Unknown-lag/sign search, other feedback alphabets or K4 contact would need their own explicit scope and registration.

R105's success does not validate this problem: supplying B fixes every ciphertext rank. A wrong B changes multiple positions and propagates through their feedback chains; evaluating one conditional solve does not demonstrate that an outer search can find B. R103's unrelated-passage result also does not establish unique English plaintext. Retain the scoped correction and evaluate recovery empirically, without a uniqueness or exclusion claim.

## 2. Recommended first step: measure feasibility before a joint search

**First deliverable: a small development-only profiling and correctness report.** Predeclare ten exposed synthetic fixtures, two per lag, spanning both sign classes. These are development data, never the held-out panel.

- Derive and implement one cheap joint-state update/scoring route. A B-symbol swap must account for all downstream rank changes. Compare cached/delta scores against independent full recomputation on **10,000 fixed update proposals in total**, including changes to each alphabet, the constant and chain starts.
- Measure complete proposal costs, setup, memory and how scores behave at true-key, perturbed-key and random starts. Truth-distance/oracle diagnostics are explicitly labelled development diagnostics; they cannot count as blind recovery.
- Allow **at most two full original S105 calls**, at supplied true B on development fixtures, solely as conditional cost baselines. No full S105 solve inside every B proposal. Any later use must have a fixed call count charged to the case budget.
- Report the projected work for the proposed four-start, 100,000-proposal-per-case ceiling, including all inner work. Require measured throughput with headroom for the sixty-second case cap; an optimistic asymptotic estimate alone is insufficient. Record where the landscape loses signal instead of assuming nearby keys are searchable.

Proceed only if the update/reference comparisons have zero disagreements, memory fits, and at least one concrete bounded architecture has a credible measured cost. Otherwise stop with a feasibility failure report. This first step establishes cost and correctness, **not** solver power.

## 3. Bounded development and DEV_PASS

Use a declared development set of **ten positive plants** (two per lag) and **ten operational decoys**, all separate from validation. Both alphabets, constant and primer are freshly generated; all alphabet orderings are eligible. A successful development recovery must start without either true alphabet or plaintext. Oracle-initialized probes are reported separately.

Allow at most **two documented development versions**, each frozen before its single measured development run. Development tuning is permitted only within that declared allowance. Retain both versions, every output and every failed case; no selected-restart reporting.

**DRAFT DEV_PASS:** all mandatory reference controls and retained full witnesses pass; at least **6/10** positives reach **90/97** correct letters, with at least **1/2 at every lag**; at least **2/10 are exactly 97/97**; and the complete per-case search fits its declared cap. A candidate-nomination rule, developed using only development data, must also be fully specified before validation. These are development admission bars, not validated performance estimates.

Failure after the two allowed versions is **NO_POWER under this development budget**. Preserve it; do not spend the held-out panel or silently add attempts. A different architecture can be proposed later with a new explicit registration record, not by rewriting this result.

## 4. Independent reference and complete output contract

Before any recovery gate, independently implement literal forward encryption and recursive decryption without importing the primary solver's recurrence, gauge or witness helpers. Exercise all four sign pairs and lags 1–5, including primer boundaries, repeated letters and complete ninety-seven-position round trips. Check any gauge/canonicalisation separately.

Each retained answer must include the unedited ninety-seven-letter plaintext, complete A and B permutations, c, L, signs, every primer rank, any internal offsets needed to reconstruct the key, score, nomination/abstention decision, solver seed, work counters and resource record. The independent checker must reproduce **all 97 ciphertext letters** and recover the same plaintext by decryption. A score or valid witness alone does not certify the historical plaintext.

Do not gate on literal equality to the planted alphabet strings: gauges and unused letters can make keys nonunique. Report any key comparison with its equivalence convention. Plaintext recovery is evaluated literally in position, and exact recovery remains separate from near recovery.

## 5. Fresh validation only after DEV_PASS and source freeze

After the development report is reviewed, freeze the algorithm, model bytes, normalisation, proposal/restart counts, tie-breaking, score thresholds, nomination rule and evaluator. Populate actual source/model/data hashes at that time; this draft supplies none.

A separate custodian then prepares **50 held-out positives** (ten per lag, balanced over sign classes) and **100 operational decoys**: fifty uniform ciphertexts and fifty shuffled ciphertexts made from separate synthetic messages. Match length and declared L/sign distribution. Keep decoy kinds separate in reporting. They are operational false-positive controls, not proofs that those strings lie outside the mathematical family. **Do not reuse wrong-B decoys from R105: B is now an unknown search variable.**

Use held-out prose from at least two declared source pools, with no Carter development windows or public R105 audit paragraphs. Record source provenance, exact normalisation and overlap checks. Preserve the inherited model's unresolved training-provenance limitation rather than claiming guaranteed training independence.

Commit the protocol and hash commitments before execution. Keep generation seeds, texts, keys and labels in separate custody; a public generation seed must not reveal the held-out answers. The randomized input bundle exposes only opaque IDs, ciphertext, supplied L/signs and independent solver seeds. No truth traces, true-B warm starts or labels reach the solver runtime. State honestly that this is procedural isolation unless an actual OS boundary is implemented.

Freeze **all** answer/status records and resource logs, push that freeze, and verify IDs and full witnesses before the custodian reveals truth. Run the frozen evaluator and a separately written scalar recount only afterward. A no-candidate result counts as a failed positive. A resource-killed run is INCOMPLETE, not a completed negative.

## 6. Proposed held-out endpoints and GO decision

These are **DRAFT R106 bars**, not claims about existing registration. The ninety-letter endpoint and 35/50 plus per-lag bars deliberately retain R105's comparison standard. The exact and nomination requirements below are additional proposals.

| Endpoint | Proposed requirement |
|---|---|
| Reference controls and complete retained witnesses | Zero disagreements or invalid outputs; every input ID accounted for |
| Near recovery of top-ranked plaintext | At least 35/50 with at least 90/97 correct, including at least 5/10 at every lag |
| Exact recovery of top-ranked plaintext | At least 10/50 with 97/97 correct |
| Useful nominations; prevents rejecting everything | At least 30/50 positives both nominated and at least 90/97 correct |
| False nominations on positive plants | At most 1/50 nominated with fewer than 90/97 correct |
| False nominations on operational decoys | 0/100, with both fifty-case strata reported separately |

A **nomination** means worthy of further full-text review, never “certified exact solution.” Its decision rule and numerical thresholds must be fixed using development data before validation; do not choose a threshold from the validation null maximum. Report exact-versus-near accuracy among nominees, including every nominated output below 97/97, even when all proposed bars pass. Report all fifty positional-match counts and the 80/90/95/97 endpoints. Retain R105-style score separation as a descriptive comparison, not as a substitute for direct false-nomination counts.

The proposed exact bar demonstrates some complete recovery; it is not an asserted expected success rate. A zero-of-100 decoy count is finite evidence under those samplers, not a universal false-solution guarantee. GO needs every fixed requirement; an ordinary miss is retained in the declared recovery count, while an unmet bar gives NO_POWER rather than an adjusted threshold.

## 7. Proposed resource and attempt limits

Every job uses `audit/run_bounded_agg.py`, one worker, numerical-library thread counts of one, **2,048 MiB aggregate memory**, and zero retries/resumes after termination.

| Phase | Maximum jobs | Wall / aggregate CPU cap per job |
|---|---:|---:|
| Feasibility/profile | 1 | 600 / 600 seconds |
| Development measurement | 2, one per declared version | 1,800 / 1,800 seconds |
| Held-out validation, only after DEV_PASS and freeze | 1 | 10,800 / 10,800 seconds |
| Evaluation and independent recount | 1 each | 300 / 300 seconds |

Proposed recovery-case ceiling: **four starts, 100,000 total proposals across those starts, sixty seconds**, including all inner searches. The first applicable limit ends the case; a time-limit interruption is explicitly INCOMPLETE. The maximum 150-case validation cost is therefore bounded before the run; all fixed case limits and stop semantics must be implemented and checked during development. No automatic budget expansion, unbounded outer loop or free “polishing” step is allowed.

## 8. Stop conditions, ownership and next handoff

Stop for review on a mandatory planted algebra/reference-control failure, checker disagreement, invalid witness, contamination, unverified dependency, threshold change, budget overrun or evidence of a wrong prior claim, following the [rolling procedure](../OPERATING_PROCEDURE_ROLLING.md). Keep ordinary heuristic recovery failures in the predeclared power calculation; do not hide them or treat them as implementation passes. Any possible K4 plaintext encountered outside this synthetic scope invokes the existing project stop rule.

Claude can implement the reviewed development registration while ChatGPT audits equations, custody, counters and the reference checker. After the bounded development report, either freeze one qualifying implementation for the fresh panel or close this attempt as NO_POWER. The next concrete action is **the registration and implementation of the six-hundred-second feasibility probe**, not a large nested S105 campaign. No K4 input, candidate claim or promise of K4 success follows from this draft.
