# P33 frozen-solver source, mathematics and public-witness review — 19 December 2026

Affected ledger IDs: none. Synthetic P33/P38 validation only; no K4 computation or ledger promotion.

Validation:
- Read the frozen P33 preregistration, FROZEN.json, evaluator, reveal checker, solver, classifier, overlap checker and builder; reconciled the 9 December handoff, charter D-8 and 16 December execution note.
- Inspected hosted execution source at b70a38115f0c909f5b2edbaba7cf7a4e8200e574 (a1) and 0860c2281fc0e96de3c26f966e234ede092e1905 (x2).
- Compared 96 exact conditional dynamic-programming optima with separately enumerated binary cyclic-factor optima, with no disagreements. Demonstrated a bounded-start counterexample to a *global* exactness claim.
- Independently re-encrypted all 177 retained public synthetic answer witnesses using new standard-library code. All reproduce their respective 97-character ciphertexts. Checked exact unique ID coverage, challenge hashes, and all five omission full/aligned-text relations.
- No acceptance truth, seed, K4 ciphertext or published K4 plaintext was read for this review. This report does not determine acceptance accuracy or certify O3.

Independent review: PARTIAL. ChatGPT source/math/witness review of a Claude-authored pipeline; no independent full solver rerun, no independent implementation of the complete search, and no acceptance-truth evaluation. Same-model subsidiary reviews form one ChatGPT review.

## Disposition

The published answer files contain complete, mechanically valid retained witnesses. The source checks support reporting the frozen solver as a **bounded heuristic recovery procedure with some exact conditional subproblems**. They do not establish global optimization, correct plaintext, unique method identification or a K4 exclusion.

Finish the original acceptance evaluation without changing any frozen file or threshold. A green reveal workflow means the integrity/scoring program completed: inspect the scientific gate fields separately. If the registered gates pass, this review contributes source/math/witness evidence toward a separately reviewed P35-exploratory registration; it does not itself authorize that run.

## 1. Public retained-witness verification

The independent checker does not import the builder, grammar, evaluator or solver cipher implementation. It constructs rectangular reading orders by explicit row/column traversal and implements tableau arithmetic directly. It reads only public challenge and answer files.

| Set | All answers | Abstentions | Retained, all confident | Exact forward witnesses | Missing/invalid retained claims |
|---|---:|---:|---:|---:|---:|
| P33 a1 | 450 | 275 | 175 | 175/175 | 0/0 |
| P38 x2 | 50 | 48 | 2 | 2/2 | 0/0 |

The a1 retained family labels are D1 35, D2 40, D3 34, D4 33, O3 33. Both retained x2 labels are O3. These are **labels, not true-family accuracy counts**. Five a1 D1 answers use an omission: their saved 98-character full plaintext re-encrypts before deletion, and deleting the claimed position produces their reported 97-character plaintext.

Verified answer SHA-256:
- a1: 927c3abb038c62257ad6f1ffff68f24d9dfd2a1680cf1f81e8ca61cce8bcba6a
- x2: 39b98942581f1a5aa21441ac0b4fe001aa953603d1f28a611cc9d61b4e0a0670

Artifacts: check_public_witnesses.py and public_witness_checks.json in this directory. The latter includes per-ID witness status without repeating plaintexts. Compatibility with a cipher/key is necessary but cannot establish that either describes the true construction; P38-dev already demonstrates that distinction.

## 2. Findings and their implications

### F1 — Correct the scope of “exact DP” (medium; reporting, not an observed acceptance failure)

audit/p33/solver/solve33.py:
- chain_dp_from fixes the initial three chain values and computes the full cyclic quadgram objective exactly for that condition.
- chain_dp starts from only the three initial triples with the highest *non-wrap* objective, out of 26^3 possibilities.
- solve_O3 keeps only the top three alphabet/mode/lag configurations for the order-6 stage; lm_beam retains 20,000 partial states and lm_polish is coordinate ascent.

Thus the full free-primer search is not globally exact. DESIGN §9.7's unqualified statement that the cyclic objective is maximized exactly and solve_O3's “DP optimum” wording are too broad. Preserve frozen source; add this scope qualification to result prose.

The additive check_scope.py extracts the unchanged conditional DP functions. All 96 conditional comparisons agree with independent exhaustive enumeration. An artificial six-variable binary-domain cyclic objective gives the top-three-start procedure score 18 while the true global optimum is 23. The full factors and seed are retained in scope_checks.json. This is an algorithm-scope counterexample, **not** a claim of failure on an actual language-model ciphertext.

### F2 — CI success, gate success and witness validity are distinct (high for claim interpretation)

audit/p33/evaluate.py:
- family_certification and pooled_standards.all_met use identification/exact-text/null count thresholds, but do not require witness_valid.
- main returns failure only for a builder-audit re-encryption failure; scientific NO-GO may still produce process exit code zero.
- witnesses are reported independently.

check_scope.py confirms this semantic distinction on artificial records: nominal family/pooled gates can pass with zero claimed witnesses. The actual public retained answers passed the independent witness check in §1, so this is **not** a defect found in those answer files.

The final acceptance report must explicitly state:
- O3: at least 32/40 confident correct labels, at least 50% registered exact among those correct labels, and zero N1/N2 confident O3 labels.
- Pooled: at least 160/200 confident correct labels, at least 50% registered exact among them, and no more than one confident in-menu classification among all 250 negatives.
- Actual witness validity and literal versus scheduled-key exact recovery separately.
- Per-condition and per-source behavior; contamination flags and both requested headline analyses.

These are fixed observed-count gates. “Certified” does not mean the true population recovery probability has been proved to exceed 80%; retain the registered Wilson intervals and limited sampling scope.

### F3 — The primer language prior limits transfer claims (medium; scope)

builder.py's O3 cases use an L-letter primer made from concatenated dictionary words. solve33.py scores **both the 97-letter plaintext and the primer as language**, at the quadgram and order-6 stages. The primer is free to vary as a key, but the recovery criterion strongly favors language-like primers.

Success on a1 therefore tests the specified keyword-phrase-primer distribution. It must not be advertised as validated recovery of arbitrary uniformly random primers, arbitrary alphabets, off-range lags, or arbitrary hand-copy/masking errors. A failed decode would not exclude those possibilities.

classify33.py's “confidence” is a function of null-normalized score and between-family margin, not a calibrated posterior probability that the plaintext or family is true. Avoid wording such as “98% probability this is correct.”

### F4 — Record the actual operator/custody boundary accurately (medium; procedural qualification)

The original documents assign build/reveal to an independent builder and execution to Claude. The actual December execution used a **ChatGPT-operated, unattended frozen-solver workflow** after a separately held seed/build, rather than an interactive Claude execution.

The inspected workflows pin the input commit, verify all 21 frozen source/model-data hashes, require the exact R59 model digest, copy an explicit file allowlist plus ciphertexts, run unchanged run_frozen.py and publish only the answer/log files. No private seed, recovery key or plaintext enters that allowlist. Selecting a compiler configuration by exact model digest is an environment reproduction step, not a search-quality tuning step. The initial model-hash abort must remain disclosed as a pre-decode abort.

This supports an independently built test of the **fixed Claude-authored algorithm** under trusted execution, subject to custody/provenance verification by the main audit. It is not evidence that the human/agent custodian could not access private material, that a different actor separately reproduced the entire solver, or that an OS sandbox enforced isolation. Keep the operator substitution and procedural boundary in the final result; do not retrospectively describe it as strict two-operator technical isolation. This source review found no demonstrated truth input in the inspected executor path.

### F5 — The history checker needs external provenance checks (medium; tool scope)

reveal_check.py checks ancestry, single path-introduction history, changed-file scope and current hashes. It does not by itself establish every prose assertion:
- the two build paths are not required by its code to originate in the same commit;
- ordinary ancestry is not proof that the answer commit had already been merged to main before the reveal was made;
- it identifies the latest manifest-touching commit as its freeze anchor rather than comparing to a separately supplied original freeze identity;
- evaluate.py makes an ID dictionary, so an independent exact unique-ID-set check is useful.

These are reasons to preserve/check the original pinned freeze, the two-file build commit, merge receipts/times, exact artifact hashes and unique IDs. They do not show that the actual a1 sequence violated the protocol. The hosted publication wrapper and §1 check do enforce current exact answer/input ID coverage. No retrospective checker edits are needed to publish an honest result.

## 3. A prospective whole-message standard for P35

The original a1 gates must stay unchanged. A new K4 registration should operationalize its separate whole-message evidence standard **before any K4 output exists**:

1. Fix one primary output by the frozen ciphertext-only ranking rule, and retain all permitted supplemental outputs with fixed labels. Never choose the primary using published-letter agreement, human thematic fit or retrospective best-of-many.
2. Save the 97-character text, full alphabet/mode/lag/primer, source/model/input hashes and complete 97-position forward witness. Require an independent implementation to reproduce every position and check that no unregistered correction or omission is used.
3. Judge the entire 97-character output as written. Require a readable segmentation using exactly those letters, with no repairs invented after seeing it. Examine each consecutive autokey lag block, including the final short block, and the transitions between blocks. A plausible prefix or alternate English blocks with a gibberish middle/suffix do not qualify.
4. Treat this as a **necessary evidentiary review**, not a statistical probability derived from a language model or from a single reviewer. Have the independent reviewer record whether all letters have a coherent reading and which parts, if any, remain unexplained. Report disagreement as unresolved. Same-model agents do not count as multiple independent judges.
5. Use the preregistered same-search nulls and report the primary's ranks/scores against them. Do not create a new numerical “whole-text” threshold from a1/x2 outcomes and call it independently validated; a newly trained or tuned automatic filter needs its own fresh concealed evaluation.
6. Freeze candidates before the separate published-letter evaluator runs once. Report only the primary's X/24 as primary; retain supplemental diagnostics explicitly. A high X/24 is not a percentage of K4 solved and does not replace full-text/key evidence.
7. If the primary fails these conditions, report NO_SIGNAL or INCONCLUSIVE at the registered decision boundary. Preserve it; do not start another search based on its known-letter score.

This permits a bounded exploratory test if all charter/handoff prerequisites genuinely pass, without redefining a partial English reading as a solution. It also avoids inventing a post-result pass threshold for P38-ext, whose independent protocol specifies reporting and risk review rather than a new numeric acceptance gate.

## 4. Remaining work outside this scoped review

- Actual a1 seed/truth reveal, original-gate evaluation, contamination analysis and literal/scheduled exact counts.
- Independent P38 x2 truth-based false-label/equivalence evaluation and explanation of any structured false readings.
- Independent review of the final P35 target registration and its isolation/null-control implementation.
- Original batch B/S123 audits remain separate dependencies; this review does not close them.

