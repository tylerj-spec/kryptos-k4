# R106 phase 2 V1: registered synthetic random-start recovery development

Date: 19 December 2026. **Adopted for one synthetic development version before implementation. Execution still requires the separately reviewed source/input freeze and readiness receipt below.**

Affected ledger IDs: none at registration. Validation: the phase-1 result and separate transcript recount are complete and published; the recount reports PASS / FEASIBLE_FOR_DEVELOPMENT with all 10,000 proposed scores and 740 retained/final witnesses verified. Root reviewed this fixed development design before implementation. Independent review: NONE at the different-model/person level; this is same-model synthetic development under the adopted rolling procedure. No target is admitted.

## 1. The next question and entry condition

**Immediate target: determine whether the inexpensive joint-state moves can actually find plaintext from random starts when both alphabets are hidden.** A fast correct move is not evidence of a useful search landscape.

The [R105 disposition](../../audit/reviews/R105_SCOPED_DISPOSITION_20261219.md) verifies the conditional supplied-B prerequisite. The [original R106 work-order draft](../../audit/reviews/R106_SYNTHETIC_WORK_ORDER_DRAFT_20261219.md) proposes ten positive plants, ten operational decoys, at most two development versions, and a later fresh concealed panel. This registration fixes **one first development version**. It adds five related-cipher controls while keeping the proposed 1,800-second job ceiling.

Entry requires a passing post-freeze phase-1 recount and a reviewed, separately committed development registration, source/inputs/model freeze, QA manifest and readiness receipt. The phase-1 output freeze is `8d94eae67c695c0d2bccacce7db17d24fa1622d5`. The separately reviewed recount source is `b7cd2b79794f48ce9722a6c84d789a40b67b3eb0`; its passing report is retained by `2bfbd28830c2c79464e39681556f47e712fce1fa`, with the additive ledger review at `b7ae9b584155d45d29b2d93ee727a66016e7b83a`. Its cost result does not establish recovery power.

The existing public oracle diagnostics motivate testing a range of starting temperatures: one prescribed B swap retained only 12–69 of 97 plaintext letters across the ten fixtures. These are ten exposed, fixed perturbations, not a random basin-volume estimate or a recovery experiment. No extra diagnostic search was run for this plan. The unchanged whole-message standard remains essential.

## 2. Model and exact first solver version

Use only the phase-1 cipher and exact update kernel, F=A, supplied L in 1–5 and supplied signs. The unknowns remain arbitrary A, B, c and all chain starts. Derive every additive primer from each output state. No alphabet tier, dictionary seed, true-key warm start, gauge reduction or historical input is admitted.

Reuse the pinned quadgram bytes and integer score conversion from phase 1. Their SHA-256 is `d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43`; full training provenance remains unresolved.

Each input receives **four independent starts, exactly 25,000 proposals each**, hence 100,000 total. For starts s=0,1,2,3 set starting temperatures `T0=[3.5,10,30,100]`. At local proposal t=0,...,24999:

    T(s,t) = 0.05 + (T0[s]-0.05)*(1-t/24999).

Accept improving/equal scores; otherwise compare `log(U)` with `delta_integer_score/(10000*T)`. Draw one acceptance word on every proposal, including improvements. Keep the first state on score ties and the lower-numbered start on a cross-start tie. Output the highest integer-scoring whole plaintext across all four starts. No early stop on apparent English, no polishing and no extra restarts.

The move schedule repeats a twenty-proposal cycle:

| Cycle slots | Move | Per start | Per complete case |
|---|---|---:|---:|
| 0–15 | A-entry swap | 20,000 | 80,000 |
| 16–17 | Inverse-B entry swap | 2,500 | 10,000 |
| 18 | Constant change | 1,250 | 5,000 |
| 19 | One chain-start change | 1,250 | 5,000 |

For a swap, draw u uniformly from 26 entries and v uniformly from the other 25 (`w=randbelow(25); v=w if w<u else w+1`). For a constant change draw d=1+randbelow(25). For a chain-start change draw its chain with randbelow(L), then d=1+randbelow(25). Apply the exact phase-1 modulo-26 updates. The heavier A allocation gives the substitution labeling time to settle between disruptive B changes. This is an explicit design proposal, not an assertion that the schedule will work.

Use the registered SHA-256 counter-stream algorithm with new ASCII seed prefix `R106-P2-DEV-v1`. After opaque case IDs are assigned, initialize each start from domain `solve/DNNN/start/S`: independently shuffle A then B, draw c and L chain starts. Proposal and acceptance domains are `solve/DNNN/proposals/S` and `solve/DNNN/accept/S`; no stream depends on truth or observed scores. U is `(word+0.5)/2^32`. All source bytes and the runtime must be pinned before measurement.

## 3. Fixed exposed development set

All data here are **public development data**, not an independent acceptance test. The runner receives only opaque ID, ciphertext, L, signs and solver-seed domains. Keep builder truth outside its input directory and do not let diagnostics or baseline outputs initialize it. State this as procedural separation unless an actual OS boundary is built.

Generate cases in the following order, then shuffle all 25 with domain `case-order` using descending Fisher–Yates, and assign IDs D000–D024. Pin the exact public input and truth bytes before running the solver. Case names below remain in the evaluator's mapping, not its input schema.

**Ten positives P00–P09.** Reuse the ten already exposed phase-1 prose messages, from the pinned phase-1 input at source commit `ca848a6e534e90730969c255bc26fe3c1d8c0759`. Generate new keys with domain `positive/JJ/key`, drawing A, B, c and L primer ranks in that order. For j=0,...,9 use L=floor(j/2)+1 and signs cycling `[(+1,-1),(+1,+1),(-1,+1),(-1,-1)]` by j mod 4. Each lag has two texts and both sigma classes. This reuse is disclosed; none of these texts may enter later concealed validation.

**Ten operational decoys.** For each L=1,...,5 create one uniform U_L and one shuffled S_L. U_L has 97 independent uniform letters from domain `uniform/L/text`, with signs (+1,-1) for odd L and (-1,+1) for even L. S_L uses paragraph L-1 of [PUBLIC_TEXTS.md](PUBLIC_TEXTS.md), normalized exactly as phase 1. Encrypt it with fresh A/B/c/primer from `shuffle/L/key`, signs (+1,+1) for odd L and (-1,-1) for even L, then shuffle its 97 ciphertext positions using `shuffle/L/route`. These texts and keys are separate from the positives. Do not reuse wrong-B decoys: B is now a search variable.

**Five reset-feedback rivals R_L.** Use paragraph L+4 of PUBLIC_TEXTS.md, one per L. Signs follow `[(+1,-1),(+1,+1),(-1,+1),(-1,-1),(+1,-1)]`. Draw fresh A/B/c/initial primer from `reset/L/key`. Encrypt normally until position 47. At positions 48 through 48+L-1 use new additive primer ranks; afterward resume plaintext feedback within the new segment. For reset position i, draw d=1+randbelow(25) from the same key stream and set its additive primer rank to `(s2*a(P_(i-L))+c+d) mod26`. This forces a real reset discrepancy under the planted key without a resampling loop. The construction is reversible with its two recorded primers and cut=48.

The rivals deliberately test the correct-prefix/broken-ending failure mode. They are not proved outside the unrestricted ordinary family: a correct alternative representation is possible. Report exact equivalent recoveries separately, and never convert them into a false-plaintext count merely because their generating construction differs.

All stream names use decimal L without padding and two-digit JJ for positives. Shuffle domains use the same rejection sampler as phase 1, with the appropriate current array length. The generator normalizes PUBLIC_TEXTS.md paragraphs by ASCII uppercasing, keeping A–Z and taking the first 97 letters. No word-based rejection, filtering or replacement is allowed.

## 4. Two separate supplied-B positive baselines

After the complete joint-search answer bundle is frozen, run unchanged S105 once on P00 and once on P09, with their true B, supplied lag and signs. These are endpoint selections made before outcomes, not selected successes. Use `r105/solve105.py` pinned by the original source manifest (SHA-256 `ba31ac473b072280c198b326690fb242591aed25681a673f676dad77a13368c0`) and the same quadgram bytes. Do not import the original experiment driver or pass its truth trace.

Seed Python Random for each baseline with the unsigned big-endian integer of `SHA256(ASCII("R106-P2-DEV-v1/baseline/P00"))` or the corresponding P09 string. Pin Python/NumPy versions; all original S105 stages/settings remain unchanged. Call `solve(..., trace=None)` once per case. Derive its full primer from its returned A/c/offsets and supplied B, then independently verify all 97 positions.

These paired controls ask whether the same messages are recoverable when the hard B search is removed. Their recovery counts are descriptive, not a new S105 acceptance test and not a requirement that a heuristic must solve both. Mechanical disagreement or an invalid witness is a stop; an ordinary heuristic miss remains reported. Never feed either baseline key or plaintext into the joint search or use it to select a restart.

## 5. Frozen nomination and development decision

For version 1, nominate the case's top plaintext for further review only if both conditions hold:

1. Its integer score is at least **-4,300,000** (quadgram score -430.0).
2. The best plaintext from at least one other independently initialized start agrees at **90 or more** of the 97 positions.

This is the fixed conservative development rule informed by already exposed language-score experience. It is not a confidence probability, an exact-text certificate or a guarantee that repeated runs avoid the same wrong optimum. Fix it before this development run; do not select a cutoff from these decoys afterward.

After answer freezes, independently recount literal matches on every positive; report 80/90/95/97 endpoints, all four starts, nominations and failures. Recompute every retained score and complete witness. For rivals, report the same agreement counts and distinguish exact equivalent plaintext from partial or wrong text. Operational decoys have no nominated true plaintext.

The recovery bar retains the original work-order proposal: **at least 6/10 positives reach 90/97, at least 1/2 at each lag, and at least 2/10 reach 97/97**. All required controls/witnesses and resource caps must also pass. A missing candidate counts as a recovery miss; a resource interruption is INCOMPLETE.

Admission to a separately registered concealed validation additionally requires at least **4/10 positives nominated and at least 90/97 correct**, **zero nominated positives below 90/97**, and **zero nominations among the ten operational decoys**. Every nominated rival requires a written scope/risk disposition before validation. A rival recovered exactly is not a false plaintext; it demonstrates that the rival is not an adequate out-of-family discriminator for that reading. No retrospective numeric rival cutoff may be invented.

Failure of the recovery bars is `DEV_NO_POWER_V1`, not exclusion of the family. Passing recovery but failing nomination/rival readiness is `RECOVERY_PASS_VALIDATION_BLOCKED`. Neither consumes a concealed panel. A second development version may be proposed after review, within the original maximum of two versions, but requires its own fixed registration and source freeze. This registration does not authorize an automatic second attempt.

## 6. Limits, evidence and ordering

One version-1 joint-search job, one worker, numerical threads=1, **1,800 seconds wall and aggregate CPU, 2,048 MiB, zero retries**. Each of the 25 cases has a hard sixty-second ceiling and four starts/100,000 proposals, including all inner work; total maximum is 2,500,000 proposals. Unfinished registered work at a time cap is INCOMPLETE. Existing phase-1 speed makes this budget plausible, not certified for the new schedule.

The two later S105 baseline calls have sixty-second per-call ceilings and a separate **180-second wall/CPU, 2,048-MiB job**, zero retries. This explicit additive diagnostic allocation avoids pretending it is part of the earlier frozen answer job. No nested S105 calls are allowed in the joint search. Evaluation and independent recount each have a separately fixed 300-second/2,048-MiB cap. All jobs use the aggregate wrapper; no unbounded recovery worker is implied.

Before the measured job, preserve the phase-1 kernel/reference bytes, repeat required engineering controls for the new schedule/temperature/adapter, and check all four sign pairs and lags. Frozen controls must compare exact ranks/scores, boundaries, primer derivation, acceptance and work counters. A failed mandatory control stops the job; a regular recovery failure remains in the denominator.

Keep all 25 top outputs, every start's best and final state, every strict-improvement state, complete keys/primers, scores, source/model/input hashes, stream domains/counters, candidate counts, per-case resources and termination statuses. Use fixed-interval progress snapshots; no selected-restart reporting or text repair. The evaluator must independently verify every retained full witness and literal score. For this development experiment, deterministic seeds/counters plus all retained states are the audit contract; it is not a claim to save every one of 2.5 million transient plaintext states.

Order: adopt/commit/push this development registration and fixed text data **before implementation**; implement and review; freeze/push exact source, inputs and QA; run once; freeze/push the complete joint answers; run/freeze the two isolated baselines; then publish evaluation and recount. Public development truth is already exposed, so chronology prevents silent outcome-driven edits rather than creating a concealed-test claim.

## 7. Interpretation and the later boundary

Do not require literal equality of planted alphabets: unused letters and gauges make keys nonunique. For any unit u modulo 26 and shifts t,v, the transformation `a'=u*a+t`, `b'=u*b+v`, `c'=u*c+v-(s1+s2)*t`, `k'=u*k+v-s1*t` preserves the same plaintext/ciphertext mapping. Version 1 does not exploit this gauge. The earlier complete-English counterexamples also prevent claiming unique plaintext merely from membership in the unrestricted family.

A development pass licenses preparation of the previously proposed fresh concealed panel, not a historical search. Its texts must exclude all phase-1, phase-2, Carter and public audit messages; use at least two declared new sources, separate custody, fresh keys/labels, fixed source and a fully specified nomination rule. Its positive, null and related-cipher counts, outcome bars and freeze/reveal order must be committed before generation/execution. No concealed validation is generated by this registration, and no target experiment or submission follows from it.

## 8. Pre-implementation execution clarifications

The source/input freeze must pin the same observed development environment as phase 1: Python 3.12.16, NumPy 2.3.5, Linux x86_64, little-endian, and one numerical-library thread. No model substitution or tuning after source freeze is allowed. The phase-1 kernel and literal reference are reused at their exact source-commit bytes, not patched in place. New temperature/schedule and process adapters are separate source files.

The sixty-second case ceiling covers worker startup, model initialization, all 100,000 proposals and complete output retention. Use a watchdog outside the case worker and terminate a timed-out worker; incomplete cases stop the one registered job. All descendants must remain in the aggregate wrapper's accounted process group. Do not put a nested aggregate wrapper around each case if it starts a new unaccounted process group. Per-case CPU may also be capped with the worker's operating-system limit; the enclosing aggregate wrapper remains authoritative for the entire job. The later S105 baseline jobs follow the same accounting requirement.

Before source readiness, use bounded artificial-only adapter checks, including deliberate timeout/cleanup and changed-input rejection, without executing any registered development case or revealing any concealed material. The full registered controls and search run only once after the exact source/input/QA/review readiness commit is pushed. Evidence is additive: retain failures, never replace the source, seed, input, answer or resource freezes.

The production search reads only the pinned opaque challenge fields, fixed source/model and resource manifest. Builder truth and the two later supplied-B baselines are not search inputs. This is exposed synthetic development with procedural truth separation, not a concealed acceptance claim. The separate evaluator may access the fixed public truth only after the complete joint answers and then the separate baseline outputs have been frozen.
