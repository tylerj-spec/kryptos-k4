# P35 exploratory O3 test — DRAFT work order, 19 December 2026

**DRAFT ONLY. Not frozen, not a QA manifest, not an execution authorization, and not a completed independent review.**

**Draft custody revision — 2026-12-19:** pre-adoption review found that the original public seed also made the target's opaque placement predictable, and a public raw map would reveal identity before readability review. No target run occurred. The public null seed and its 200 nulls remain unchanged; placement now uses a distinct custodian-generated secret seed, committed before solver execution and revealed with the map only after both readability phases freeze. The custody and reviewer-access provisions below replace the earlier placement/map procedure. Budgets, primary selection, reporting bars and frozen P33 are unchanged.

Affected ledger IDs: none. No K4 computation was performed in preparing this draft.
Validation: checked the frozen P33 entry point, classifier, O3 candidate selection, saved primer fields, model/protocol hashes and aggregate resource wrapper. A synthetic-only draft implementation now exists under `audit/p35/draft_implementation/`, with 25 bounded golden/corruption tests passing after the custody revision. These engineering tests do not validate a deployment, recompute the real model scores, or supply the required independent sign-off.
Independent review: REQUIRED. ChatGPT authored this draft; Claude or a different person must substantively review the adopted registration and new implementation before target access. More ChatGPT agents do not supply that different-model sign-off.

## 0. Purpose, ownership and entry conditions

**Question:** Does the unchanged P33 v2 search yield one fully specified, coherent O3 reading of the original 97-letter ciphertext that is unusual under the identical search of 200 frequency-preserving shuffles, and subsequently satisfies the independent complete-witness and published-letter checks?

This is a finite exploratory experiment, not an open-ended optimization campaign or a claim that O3 is the historical method. Tyler's standing D-8 authorization removes another owner-permission step **only after** the existing validity gates hold. It does not waive any entry condition below.

Proposed division: ChatGPT has prepared the draft adapters and scalar verifier; Claude independently reviews them and this work order, completes/adopts the actual launcher and runtime, and conducts execution only after the final gates. ChatGPT reviews any Claude-authored deployment changes and the unchanged-solver boundary. Claude must record his independent scientific review of the ChatGPT-authored equations, selection rule, null, resources and failure conditions. A separate evaluator controls the known-letter material. Fix the actual global reviewer roster and identities in the adopted pre-run docket; current draft code enforces roster consistency from the output freeze onward, not identity authentication or the actual pre-start event. If roles change, record their independence before adoption.

All of the following must have committed evidence before any target preparation, including creating its shuffles:

1. P33 a1 answers are merged before seed reveal, original reveal/order checks pass, the original pooled and O3 family gates pass, and the prescribed contamination check is complete. Publish literal 97/97 separately from the scheduled-key spelling criterion and report masks/omissions. Do not silently discard contaminated cases to rescue acceptance. An unresolved freshness or chronology problem blocks this experiment.
2. P38 x2 truth matches its prior commitment and its independent result has a substantive risk review. Its external test has no registered numerical pass/fail threshold. Do not invent one from its outcome. The reviewer must explicitly assess whether the whole-text standard below addresses the observed wrong-family readings; uncertainty may leave P35 blocked.
3. The required P33/P34 scientific source/math review has a signed, scoped conclusion, including full O3 witness capability and the reasons that any remaining audit item does or does not block this run. An acceptance recount alone is not that review.
4. The final registration, executable adapters, QA manifest, sandbox/image and manifests are independently reviewed and merged on main. This draft alone satisfies none of those requirements. Assign the next unused round number for the actual experiment; retain P35 as its work-package identifier.
5. No contradictory active work or target run exists. Claim the work item and publish a run receipt before starting. If Claude has already registered or run the same scope, reconcile that record instead of duplicating it.

At draft preparation, the custodian reports that a1's original gates passed, with O3 33/40 confidently identified and 24/33 exact under the registered criterion; the registered contamination check found zero flagged cases and the independent P38 risk review rejected both broken-ending false positives under the existing whole-text standard. These are provisional handoff facts, not this author's independent scoring or a waiver of the conditions above. The same applies to x2's two confident false O3 labels. Link the final public reports and their exact commits when this draft is adopted.

## 1. Scope and its historical limitations

Mode: **ciphertext-only candidate generation, explicitly EXPLORATORY in method/scope selection.** The choice of plaintext autokey and the frozen 24–33 lag range have crib-conditioned historical provenance, documented in P37 and the 9 December handoff. The fixed alphabet choices, sign modes and primer generation do not erase that provenance. This is not a de novo confirmation of an independently sourced K4 construction.

No L188 survivor/exclusion list, published-letter position, earlier target candidate, clue-match count, target-selected dictionary, mask or keyword enters the candidate process. Do not widen/narrow the frozen lag range after consulting an exclusion. P39's chart and Cyrillic Projector observations do not establish an O3 historical mechanism.

O3's exact search space is the unchanged v2 scope:

- Alphabet A is either `ABCDEFGHIJKLMNOPQRSTUVWXYZ` (AZ) or `KRYPTOSABCDEFGHIJLMNQUVWXZ` (KA), used in all three alphabet roles.
- Lag L is one of 24, 25, ..., 33. There are 2 x 3 x 10 = 60 labelled settings.
- Primer is L letters, selected by the existing joint plaintext/primer objective; it is not supplied from a clue or subsequently adjusted.
- Encryption key at position i (zero based) is primer[i] for i < L and plaintext[i-L] thereafter.
- In alphabet ranks, VIG: c = p + k; VARB: c = p - k; BEAU: c = k - p, all modulo 26. Inverses are respectively p = c - k, p = c + k, and p = k - c.
- No resets, independent alphabets, key shifts, insertions, omissions, corrections, new masks, new language model or alternative stage order are introduced.

A negative result does not exclude O3, all its keys, long lags, other alphabets, other feedback laws or error-bearing mechanisms. The cyclic quadgram DP is exact conditional on the initial three chain symbols, but only three initial triples are tried. Later setting selection, finite beam and polishing are also heuristic. The complete search is not an exhaustive proof over primers under either the full cyclic or final objective.

## 2. Frozen algorithm and one primary candidate

Use `audit/p33/solver/run_frozen.py` **unchanged**, with its normal full feature runner and original classifier. Do not invoke `--only O3`, suppress competing families, change restart counts, or substitute a new confidence rule. Other families remain part of the frozen classification context, not new target hypotheses licensed by this work order.

For every input, the **single primary** is exactly its `features.jsonl` record's `cands.O3` object. The solver itself fixes the winner: all 60 settings receive the registered first-stage work; the first three by its existing stage-one ordering receive order-six beam/polish work; the largest final `lm6` value wins, preserving the existing stable iteration/tie behavior. Do not re-rank by plaintext appearance, block scores, the external reviewer, or known-letter agreement.

The untouched `answers.json` classification is separately retained. An O3 signal requires the classifier to name O3 at its original c* = 0.50. If it names another family or abstains, the O3 primary is still frozen and evaluated as a diagnostic; another family's reading cannot replace it. No retrospective best-of-family or best-of-60 clue count is a primary statistic.

Retain all raw feature candidates with their complete claim fields and any omission/full-length records. Preserve every artifact produced by the frozen runner: features, feature log, answers and solver log. Nothing is discarded because it looks bad. The single O3 primary per input is the only candidate eligible for this experiment's positive outcome.

## 3. Exact pins and the solver input boundary

The following pins are checked from current public source; they are not new freezes:

| Artifact | SHA-256 |
| --- | --- |
| P33 `PROTOCOL.sha256` file | `800da4887114ec2e2b0cbaf694d8dd04d62f5acd5c5bf16bc56bde4ae05b6c50` |
| `run_frozen.py` | `dedb8ae7e81c89068c05b7a144b1a51c07f5912c52cf7a246fe3f7614763b74f` |
| `solve33.py` | `838e98cfa7159ec0bfb60b545b5c572f0d89c6a9eb10b4c86fd62060333122a6` |
| `CAL.json` | `bb1a21d713659fe0d4d00e06d077974f53f88fa769e0cca27591cb9ec431d69b` |
| R59 order-six binary | `b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a` |
| Quadgram binary | `d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43` |
| `word_model_orth.tsv` | `12392e2d463631bbcaafd7aa56eb2bc391325d8964e6f5c19b13786a48676877` |
| `audit/run_bounded_agg.py` | `95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7` |
| Canonical ciphertext source file `r39/ic_gate/k4_ciphertext.txt` | `2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3` |

The ciphertext pin was read from the existing method-verifier source, not recomputed by opening the ciphertext for this draft. It is the **source-file bytes** hash. The future input preparer verifies that exact byte hash, then accepts only a stripped 97-character A–Z string. It must separately record the normalized-string hash; do not confuse these two digests. Source-identity provenance belongs in the private custody record until the later reveal, not in the reviewers' packet or a public per-ID identity field.

**Source allowlist:** exactly the 21 paths named in the pinned P33 protocol, plus that protocol file itself. The SHA-256 of their sorted repository-relative path list (ASCII, one path per LF-terminated line including final LF) is `be2e9613c1fc702f1db6da9f90b0e50ff6f66fd0ef0b2b7d1849ebe41f93f9d8`. Verify every content hash as well: a list-of-paths hash is not a content check. Some files are needed only because the unchanged runner verifies the full protocol; they do not license loading builder data or truths.

The candidate process may additionally read only the pinned R59 model, the prepared 201-input ciphertext JSON, a budget-only resource JSON, the pinned resource wrapper, and a fixed Python/runtime image. Its only writable location is the fresh output directory (plus bounded temporary storage). No repository checkout, `.git`, historical outputs, status/ledger files, seed reveals, corpus text, evaluation code, private keys, browser/network, or known-letter material is mounted.

Use the previously successful Ubuntu 22.04 / Python 3.11 / NumPy 2.2.6 numerical environment as the starting point. Before adoption, pin the actual container image digest, Python/NumPy versions, runtime build, and all new transport/verifier/evaluator source hashes. **They are intentionally not invented here.** Model construction, if required, happens before target admission and must reproduce the exact binary digest. No alternate model or approximate numerical match is accepted.

An isolated container is the preferred boundary: network disabled, non-root, read-only source/model/root filesystem, empty output mount. Run the aggregate monitor **inside** the same container/process namespace as the solver so it actually accounts for the worker processes. A host wrapper monitoring only a Docker client would not measure the daemon's container workers. If the required isolation/accounting is unavailable, stop; do not quietly call a procedural allowlist an OS sandbox.

## 4. Fixed 200-null comparison and target preparation

Exactly **201 inputs**: the original ciphertext plus **200 independent Fisher–Yates shuffles** of its letters. Do not reduce the count after seeing a runtime or result. A lower-cost alternative would need review and adoption before any target preparation; it is not an authorized fallback during this run.

Public null seed (32 raw bytes, hex):

`11031d06cf6082883401056745b2bce75e4bf28e886955407a9320160bbf9d59`

Its raw-byte SHA-256 is `b7fa08e834ed79649bfc81623579743f9333d9d06d363c7f2fe3169c62c7b96d`. It was chosen here as SHA-256 of the ASCII label `Kryptos-P35-exploratory-v1-20261219-null-shuffle`, without reading a target or null output.

The adopted preparer must specify and test an exact portable stream. Proposed definition: for null index i = 1..200, concatenate SHA-256 blocks of `seed || ASCII("/null/") || uint32_be(i) || uint64_be(counter)`, counter beginning at zero. Consume each block in four consecutive unsigned 64-bit big-endian words. At Fisher–Yates step j = 96 down to 1, reject x >= floor(2^64/(j+1))*(j+1), then swap j with x mod (j+1). This avoids modulo bias and implementation-dependent shuffle algorithms. Keep coincident duplicate strings and report them; never redraw based on an output or its appearance.

For placement, the custodian generates **one fresh 32-byte secret seed** from the operating system's cryptographic random source, distinct from the public null seed, before solver execution or output inspection. Do not derive it from the public seed or redraw it after seeing a placement or result. Concatenate SHA-256 blocks of `private_placement_seed || ASCII("/placement/") || uint64_be(counter)`, counter beginning at zero, consume unsigned 64-bit big-endian words, and apply the same rejection-sampled Fisher–Yates algorithm to the 201 indices. This changes only the opaque placement of the already fixed source/control ciphertexts; it does not redraw any null. Assign IDs X000..X200 from that placement.

Before solver execution, merge a **hash-only custody commitment** containing SHA-256 of the raw private placement seed, the complete prepared input JSON, and a canonical private custody record. The private record contains the seed, complete target/null map and permutation vectors, original-file and normalized-source hashes and source provenance. Its canonical encoding is sorted-key UTF-8 JSON with two-space indentation, finite JSON values only, and one final LF, as implemented in the reviewed preparer. Keep that record outside the Git checkout and outside solver/reviewer access. The public commitment must not contain raw seed/map bytes, a target ID, or a per-ID source-identity digest. The preparer confirms all lengths/multisets and emits `menu: p33-dev-menu-2` for the unchanged runner; this tag does not claim these inputs are the synthetic acceptance distribution.

The adopted launcher must verify the exact merged commitment and input hash **before starting** the solver, recording its main commit and check receipt. An ancestry check performed only after a run cannot prove this sequence; the current draft's read-only check does not launch a solver or certify an execution time. The public output freeze retains the original hash-only commitment and receipt, not the private map. Withhold the seed and map through both the initial whole-text and subsequent lag-block review freezes. Only in a later merged reveal may the custodian publish them. The evaluator must verify commit order, that the declared reveal path was not already published earlier, every seed/custody/input commitment, and the complete reconstructed mapping before identifying the source or loading known-letter data. A reveal mismatch or premature disclosure is invalid. Registered-path history checks cannot prove that no copy leaked elsewhere; custody and reviewer-access records remain necessary.

Each input receives exactly the same settings, competing solvers, budgets, seeds, objective and candidate-retention rule. Internal solver seeds remain the frozen ones. The null comparison therefore includes the O3 setting/primer selection performed by the search. It calibrates positional structure conditional on this ciphertext's letter counts; it cannot identify the unique intended method, calibrate all project history, or substitute for the near-family risk assessment.

## 5. Resource contract and liveness

Proposed limits, to appear exactly in the adopted QA/resource files:

| Phase | Hard wall limit | Hard aggregate CPU limit | Aggregate RAM | Workers / retries |
| --- | ---: | ---: | ---: | --- |
| Optional exact-model preparation, no target input | 3,600 s | 7,200 s | 8,192 MiB | at most 4 / 0 |
| One 201-input frozen solve | 7,200 s | 21,600 s | 12,288 MiB | 4 / 0 |
| Input preparation, witness verification and evaluation combined | 1,800 s | 1,800 s | 2,048 MiB | at most 2 / 0 |

Set OMP, OpenBLAS and MKL thread counts to one. Budget accounting includes worker children, not just the controller. The expected solve time is approximately one hour at the recent 50–85 CPU-seconds per input on four workers, plus overhead; this is an estimate, not a guarantee. The hard aggregate limit intentionally need not fund 201 inputs each at their separate maximum.

The frozen P33 budget is **300 reported solver CPU-seconds per challenge**. Its runner records that measure after completing features; it does not enforce a per-task watchdog. Preserve that truth in this registration. If any challenge exceeds 300 seconds, label P35 **INCOMPLETE/OVER_BUDGET**, retain all outputs, and make no positive or negative target inference. Hard aggregate/wall limits are enforced while the job runs. If a hard per-case watchdog is required by the reviewer, it must be an external, separately tested/hashed execution adapter with demonstrated byte-equivalent candidates on synthetic data; never patch frozen P33. That choice must be resolved before adoption, not during the target run.

The original runner captures feature-process stdout until that subprocess exits. Therefore a quiet log is not evidence of a stopped or hung solver. Publish an out-of-process receipt/heartbeat at least every five minutes containing job ID, host/environment, start time, elapsed time, aggregate CPU/RAM and alive/completed state. Do not claim per-case checkpoints exist unless the adopted adapter actually writes them. The receipt monitor never reads candidate text and does not restart work automatically.

An interruption, timeout, nonzero exit, exceeded budget, missing output or container loss ends this one run as INCOMPLETE. Preserve partial evidence. No silent restart, budget extension, changed environment, reduced null set or second primer search is allowed under this registration.

## 6. Pre-target implementation checks

These are transport/reference-code checks, not a new acceptance set and not a replacement for a1:

- Independently implement the three scalar encrypt/decrypt equations; exhaustively check all 26 plaintext and key ranks for each mode. Exercise all 60 O3 settings on ordinary synthetic 97-letter strings, including the first feedback transition and last partial lag block. Reconstruct all 97 ciphertext positions from the saved primer without calling P33's solver or grammar.
- Verify that the candidate extractor selects exactly `cands.O3`, preserves raw plaintext and primer bytes and never consults a target map, confidence threshold, readability result or known-letter data to choose an alternative.
- Test the shuffled-input preparer and mapping on synthetic stand-ins only: exact 201 IDs, length/multiset preservation, deterministic permutations, explicit duplicate policy and hash validation.
- Replay at least one already-public synthetic fixture through the isolated unchanged runner to check packaging/model reproducibility. Label this an engineering replay, not fresh blinded power. Test the wrapper on intentional CPU/wall/memory failures and prove it accounts for and terminates child workers.
- Test the evaluator on synthetic stand-ins with exact, mismatching, missing, duplicated and tampered outputs. A witness or hash failure must stop scoring. Test that the clue evaluator cannot start before the output-freeze commit is merged, and cannot write into solver inputs.

Merge the final source and scientific review, then the QA/gate docket, before admitting the target. Record a1 as the actual prior independently sealed capability evidence; do not fabricate a new gate chronology by renaming a development replay or recount.

## 7. Required output freeze, before evaluation

Freeze all 201 cases in one complete retained record, with no target-specific omissions:

- Original runner artifacts and exact filenames, all candidate texts/claims, unrounded objective values as saved, classifier rankings/z values/confidence, timing records, stderr and resource log.
- For the O3 primary: all 97 raw letters; literal alphabet string, mode, lag, all primer letters, equation/version; plaintext/primer hashes; its input ciphertext hash; normalized source/model/calibration/adapter/image hashes; and deterministic selection record.
- A 97-row forward-encryption witness for every primary, including the primer region, feedback source index/letter, numerical ranks, predicted ciphertext and equality bit. Re-encrypt independently; a self-consistent guessed plaintext/key can still be wrong, so this is a correctness requirement, not proof of truth.
- Complete keys/witness information for all retained auxiliary family candidates. Verify their stated transforms before treating them as interpretable outputs. A failure anywhere is preserved and investigated, never used to substitute another candidate for the registered primary.
- The complete attempt ledger, input/permutation/map commitments, and a manifest covering every output and resource log.

The public freeze carries only the private map/placement commitments described in §4. The actual placement seed, map and source-identity provenance stay in custodian storage until both readability phases are frozen; the later reveal must reproduce the earlier commitments. Publishing a raw map alongside these outputs would defeat the intended review sequence.

The independent witness generator uses no known letters and performs no search or key repair. Freeze its output alongside the candidate artifact. Push/merge the freeze and verify the exact main commit before starting any separate known-letter evaluation. A code or witness defect requires an additive erratum and stops interpretation; never overwrite the freeze.

## 8. Prespecified evaluation

### 8.1 Search statistic and unchanged classifier

Let S be the O3 primary's saved `lm6`: the existing order-six score per letter of plaintext plus primer. Compute

`p_score = (1 + count(null S >= target S)) / 201`.

Use >= for ties and compare all 200 nulls, whether the classifier called them O3, another family or ABSTAIN. Do not filter weak nulls. Report the rank, raw S, confidence, label and null count. A potential O3 signal requires the original classifier to name O3 with confidence >= 0.50 and **p_score <= 0.01**. This 0.01 is a proposed prospective P35 reporting bar, not a modified P33/P38 gate or a probability that K4 was solved. It does not correct the project's historical/adaptive testing.

Missing/nonfinite scores or any unavailable null make the calibration incomplete. No extrapolation from a partial denominator is allowed.

### 8.2 Whole-text review, with every lag block accounted for

The existing whole-97-letter standard is operationalized without training a new scorer on x2:

1. Before revealing target identity, scores, keys or clue matches to readability reviewers, present the **raw primary strings from all 201 cases** under a fixed opaque permutation. Include no explanatory prompt about Kryptos's subject matter. One review must be by a different model/person from the builder. Record reviewer identity/version, exact fixed instructions and any prior exposure.
2. Reviewers may insert spaces and punctuation for explanation. They may not substitute, insert, delete, reorder or reinterpret letters as a second cipher; invent a list of names/acronyms to absorb gibberish; or propose a new mask/key. Record the raw string unchanged alongside any segmentation.
3. A PASS requires one coherent reading accounting for **all 97 letters**, with no unexplained span, discarded prefix/suffix, selective extraction or English fragment presented as the whole message. A reasonable reader should not need a bespoke story to explain the text. Ambiguity or disagreement is NOT ESTABLISHED, not a majority-vote pass.
4. After the initial whole-text judgments are frozen, expose each candidate's own lag and inspect the spans `[jL, min((j+1)L,97))`, including the primer-length first block, all feedback blocks and the short final block. Map the already-recorded segmentation onto every block. Words may cross boundaries, so blocks need not be standalone sentences; every character in every block must belong to the same coherent whole-text reading. A strong prefix followed by unexplained suffix fails. Also report the number of unexplained characters per block; the allowed total is zero.
5. Both designated reviewers must uphold PASS after the block coverage check. This is a conservative evidence condition, not a calibrated probability model. Publish every verdict, reasons for failure and disagreements. A reviewer recognizing the target must disclose it. No rereading instructions or threshold may be changed after target or clue identity is revealed.

**Reviewer-access custody:** the secret placement seed prevents the public null seed alone from calculating the source ID, but it does not make public ciphertext/feature artifacts anonymous. Anyone with the source ciphertext and public input list may recognize the original directly. The custodian therefore uses fresh reviewer contexts that receive only the fixed instructions, roster and opaque-ID raw primary strings, then only the additional lag-block packet after the first judgments freeze. Those contexts must have no repository, browser/network, ciphertext, feature/score/key, identity-map, seed or known-letter access until both reviews are frozen. Record the actual tool/access restrictions and prior exposure; a plain assertion that a packet omits a map is insufficient. This is **procedural blinding, not cryptographic anonymity**. Disclose recognition or an access breach under the existing contamination/isolation rules instead of treating the review as clean.

The block audit does not select a new candidate, choose a lag, alter confidence or improve a plaintext. It documents whether the original raw output meets the previously required whole-text standard. The P38 false readings motivate skepticism; their observed prefixes/suffixes must not be used to fit a new statistical acceptance rule.

### 8.3 One separate known-letter evaluation

Only after the full output freeze, initial whole-text judgments, later lag-block judgments and still-later matching custody reveal are separately merged in that order does the isolated evaluator load the existing canonical published-letter reference. It checks the one fixed O3 primary and the same fixed-primary outputs of all 200 nulls. Report primary X/24 and the diagnostic matched-null add-one tail probability `(1 + count(null X >= target X))/201`. This is a secondary diagnostic; it cannot rescue a failed language, classifier, whole-text or witness criterion, and it is not an independent fresh holdout after the project's many target attempts.

Any disagreement with a confirmed position rejects this exact method/key configuration under R53. Even 24/24 is insufficient without the raw coherent text, complete reproducible key and independent 97-position re-encryption. No revised text, alternate candidate, retrospective maximum or sum of matches across outputs is admitted. The evaluator writes only to a separate output location and never sends a success/failure signal back to a running search.

## 9. Outcomes and stopping rules

| Outcome | Meaning / action |
| --- | --- |
| INCOMPLETE / INVALID | Integrity, chronology, isolation, implementation, input, output or budget problem. Preserve evidence, stop; no cipher exclusion or target inference |
| NO SIGNAL WITH THIS SEARCH | Required classifier/statistical/whole-text conditions fail. Report the fixed result and close this one run; O3 and neighboring mechanisms are not generally excluded |
| REJECTED CONFIGURATION | Independent full witness or any confirmed-position check fails; retain exact failing details without fitting a repair |
| CANDIDATE FOR INDEPENDENT VERIFICATION | Original O3 classification and score bar pass, both whole-text/block reviews pass, all 97 ciphertext positions independently reproduce, and the frozen primary agrees at every published position. Stop related search and send Tyler a concise candidate report |
| VERIFIED SOLUTION | Not awarded by this run alone. Requires substantive independent re-derivation, reproducible key provenance and the charter's full promotion procedure; outside submissions still require the owner's separate authorization |

Stop immediately for suspected clue contamination, a missed required synthetic/implementation check, checker disagreement, changed frozen hash, an unexplained fresh-control problem, a possible plaintext, or a proposal to widen/restart. Publish an additive note. A disappointing clue count must not shape the next generator or its prompts.

## 10. Claude's adoption checklist

1. Review this draft and resolve scientific objections in writing, including whether a1 freshness, P38 risk and the broader required P33 audit actually permit proceeding.
2. Review the existing synthetic-only transport/extraction/witness/evaluation draft; complete the actual launcher and information boundaries while keeping every P33 file pinned. Resolve resource accounting and per-case-cap semantics explicitly. Add a bounded independent recount of the saved plaintext-plus-primer LM6 values using the exact pinned model, with its numerical comparison rule fixed and checked on synthetic data before adoption. The current draft reports `model_scores_recomputed: false` and does not satisfy that recount requirement.
3. Fill the actual image, new-source, budget-file, review, a1/P38-result and registration commit hashes; no placeholder may survive into the adopted manifest. Retain the exact existing pins above.
4. Run the synthetic implementation checks, obtain the required different-model implementation review, reserve the next unused round directory and merge its final registration/QA/gate record in the correct order.
5. Only after every entry condition is satisfied, execute one bounded job under D-8, freeze everything, and carry out the separate evaluations. Update CURRENT_STATUS, ROLLING_QUEUE and PLAINTEXT_PROGRESS with actual states and run links. If a prerequisite fails, report the specific blocker and continue only independent, already-valid work.

**This work order and the tested synthetic-only implementation are reviewable. The actual launcher, deployment evidence, independent score recount and different-model adoption review remain open. P35 is not running and no K4 plaintext has been obtained.**
