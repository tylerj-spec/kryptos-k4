# Independent acceptance, audit and next work — 19 December 2026

Affected ledger IDs: L194 narrow review status independently verified; L192 scope qualified. R102–R105 limitations are documented separately; no new K4 search or plaintext claim is made here.
Validation: exact public input/answer/protocol digests and unique IDs; original frozen a1 reveal checker and evaluator; independent scalar verification of 177 retained witnesses; independent acceptance recount and reset-feedback derivation; pinned training/development reconstruction and original overlap check. See the artifacts linked below.
Independent review: PARTIAL, ChatGPT reviewing Claude-authored algorithms. Same-model subsidiary agents are one review. No independent implementation of the entire P33 optimizer, no complete historical audit-batch promotion and no P35 execution approval are claimed.

## Outcome

The original P33 a1 acceptance gates are met. This establishes useful recovery capability on its stated synthetic distribution. P38 x2 also establishes a concrete failure mode: a wrong feedback schedule can produce an excellent English prefix, a high classifier score and a valid encryption witness, followed by an incorrect ending. The next admissible target work is one separately reviewed, bounded P35 exploratory registration with the existing whole-message standard. No credible K4 plaintext was produced during this review.

The latest actual K4 primary remains R127's 5/24, with R129 inconclusive and that lead closed by the owner on 5 December. These benchmark results do not add known K4 letters, reopen that lead or establish a rising recovery trend.

## 1. Freeze and reveal custody

| Event | Immutable record |
| --- | --- |
| Original P33 protocol | manifest SHA-256 `800da4887114ec2e2b0cbaf694d8dd04d62f5acd5c5bf16bc56bde4ae05b6c50`; all 21 file hashes verified |
| a1 build | `b4a371e71b61efd97597709c7e6c8dfd3c0de7a3`; two build files in one commit; PR #172 |
| a1 answers | `fd2fa7d46fd163e20d47b92ffc9c8be67afaaf58`; only answers/log; PR #174 merged as `44e353865f0c16532891b7893115fdbdaa942313` before seed access/reveal in this continuation |
| x2 answers | `24dcbceb5aa6cad401a67b968ab3bb1e5e21d0f6`; only answers/log; PR #175 merged as `f061088a9d33f63fbe71d010b124ca02aa5db2b4` |
| x2 truth reveal | `56436d6a638afda3eb40e2419a007068e2e25beb`; exact precommitted truth SHA-256 `2649b9133e9f6b23a1d2024fe23dbe7fdbd904f29b6e184a0ace954c4efe3924` |
| a1 seed reveal | `b66ca34200ebb78a551449ce282fa76ef68115e2`; seed commitment verified; commit adds only the seed file |
| Public reveals | PR #177, three successful checks, merged as `18263512f0e9581c3738bffd554d6e610dc9016e` |

Both answer files matched their original declared hashes, input hashes, calibration and protocol hashes, c*=0.50, and unique exact input-ID sets. The answer commits contain no extra files. The original manifest freeze identity and build/answer/reveal ancestry were checked separately from the reveal program's narrower assertions.

The unattended solver runs were operated by ChatGPT after independently built controls, with exact source/model checks and an explicit input allowlist. They did not provide private truth to the fixed Claude-authored solver. This is a trusted procedural execution boundary, not a claim that the custodian could not access secrets or that two interactive operators/OS isolation were demonstrated. The initial Ubuntu 26.04 model-hash failure stopped before decoding; the successful Ubuntu 22.04 executions reproduced the exact registered model digest. See the unchanged 16 December execution note and the source review.

Automatic approval review initially blocked public disclosure of the synthetic truth. Local evaluation then occurred only after verified merged answer freezes, with local separate reveal commits and no public disclosure. The owner explicitly approved the registered P33/P38 reveals on 19 December, including that the P33 seed makes the already encrypted 40-book benchmark pool recoverable. The subsequent public commits above contain the registered reveals, not the private PEM recovery key or a newly uploaded raw corpus. The public reveal CI also passed the original chronological checks. The private recovery key remains outside GitHub.

## 2. Acceptance: family identification and exact plaintext are different

| Measurement | Result |
| --- | ---: |
| Confident correct family, recoverable sample | 174/200 |
| Literal original plaintext recovered exactly | **150/200** |
| Registered exact reading, including scheduled-key alternative | 158/200 |
| Registered exact within correct-family identifications | **157/174** |
| Confident false in-menu labels on registered negatives | 0/250 |
| Original family certifications | D1, D2, D3, D4 and O3 all meet their observed-count gates |
| Retained a1 forward witnesses | 175/175 independently reproduce all 97 ciphertext characters |

One true D4 case was labeled D1 while producing the registered alternative reading exactly; it explains why overall exact 158 is not the within-correct-family numerator 157. The registered alternative is an explicit pre-existing rule, not literal recovery of the original text. The eight scheduled-only exact cases must not be silently counted as literal correct plaintext.

For O3, **33/40** are identified with confidence, **23/40** recover the literal original text exactly, and **24/33** correctly identified cases meet the registered exact-reading rule. The last count is 23 literal plus one scheduled-key reading. O3 clears the unchanged 32/40 and 50% bars and has zero N1/N2 false O3 labels.

Coverage remains conditional: O3 primers are language-like, alphabets AZ/KA, and lags 24–33. O3 exact recovery is 18/21 for plain English, 5/6 for the telegram mask, **0/5 for the stronger Germanic mask** and **0/4 for omissions**. Small condition counts are diagnostic, not precise population estimates. The complete family/condition tables and confidence intervals remain in the original evaluator and independent recount.

Sources and reproducible artifacts:
- [Initial source/math/public-witness review](p33_chatgpt_20261219/REVIEW.md)
- [Independent post-reveal aggregate review](p33_chatgpt_20261219/post_reveal/AGGREGATE_REVIEW.md)
- [Original frozen a1 evaluation](p33_chatgpt_20261219/post_reveal/frozen_a1_evaluation.json)
- [Independent aggregate checks](p33_chatgpt_20261219/post_reveal/aggregate_checks.json)

## 3. Contamination check completed

Reconstructed R59's exact declared training text from the 20 pinned book downloads, Carter source and five individually hash-verified NLTK archives; the training stream contains 23,373,368 letters. Reconstructed the six pinned P33 development-pool books separately. No solver was retrained or retuned.

The unchanged `audit/p33/overlap_check.py` compared the a1 plaintext/key streams with the training stream and six development books. There are 58 shared-20-gram streams in 58 challenges, with the longest run **38**, below the predeclared **40**-letter contamination flag. **Zero challenges are flagged**, so the requested headline analysis with flagged cases removed is identical to the full analysis. This is the registered overlap test, not proof of all possible corpus independence or complete documentation of the inherited quadgram model's training data.

The source manifest and complete overlap report contain hashes, counts and IDs, not raw books or plaintext excerpts. `prepare_overlap_sources.py` reconstructs the public pinned sources in an external data directory. The frozen overlap checker is unchanged.

## 4. Adversarial specificity: two convincing prefixes are still wrong

P38 x2 has **2/50 confidently false O3 labels**, **0 equivalent readings** at the original 95/97 criterion, and 48 abstentions. Both false labels are among 10 reset-feedback controls. The frozen scorer's one-sided 95% upper bound is approximately 12.1% for this specific 50-case panel; this is not a population-wide false-solution probability.

| Public answer | Setting | Original label score | True matches | Matches in successive lag blocks |
| --- | --- | ---: | ---: | --- |
| X009 | AZ / VIG / lag 32 | 0.9766 | 65/97 | 32/32, 32/32, 1/32, 0/1 |
| X019 | KA / BEAU / lag 33 | 0.8143 | 68/97 | 33/33, 33/33, 2/31 |

Both readings recover the real primer, alphabet, mode and lag, but use continuous plaintext feedback when the true construction resets to the primer in the third block. Independent equations reproduce all ten reset controls and the exact error propagation. Both claimed ordinary-autokey witnesses also re-encrypt exactly. Re-encryption establishes internal consistency, not historical correctness. The classifier's confidence is a score, not a posterior probability that its text is true.

The existing all-97-letter, every-lag-block, no-repair standard rejects these two broken endings. This is sufficient to draft a controlled exploratory test without inventing a retrospective numeric P38 threshold or modifying the frozen solver. A new automatic whole-text filter would require new development and fresh concealed validation. P38 does not establish a unique cipher family.

## 5. Source and mathematical corrections

The P33 algorithm is a bounded heuristic with exact conditional subproblems. Its cyclic DP is exact only after conditioning on initial chain letters; only three starting triples are tried, and later settings/states are pruned. An independent conditional oracle agreed in 96 comparisons and supplied a small counterexample to a global-exactness interpretation. No frozen source is changed.

The separate [R102–R105 mathematical review](batch_b_chatgpt_20261219/MATHEMATICS_REVIEW.md) re-derives the congruence/CRT and gauge/histogram arguments. It also gives complete English counterexamples to an unrestricted uniqueness interpretation of R103. Zero fits in unrelated sampled passages does not prove unique English decryption. The original measured counts remain distinct from that incorrect broader inference.

The [P39 chart review](../p39/CHART_REVIEW_20261219.md) improves the historical error-channel record but finds no new cipher construction. Public K1/K2 worksheet reproductions show ordinary repeated-key operations; their attribution to the inaccessible NYT original remains qualified. The K2 worksheet supports distinguishing a later ciphertext-copy error from a pre-encryption plaintext misspelling. Do not turn a page width or an error-channel observation into a new unsupported K4 search.

## 6. Concrete next work and division with Claude

1. **ChatGPT: S105 validation completed.** The original replay reproduced every non-timing field: 42/50 at >= 90 letters, 17/50 exact. The fresh 80-case panel passed unchanged bars: 44/50 at >= 90, 21/50 exact, all 80 full witnesses. All 44 recoveries and five of six misses beat every decoy, so high score still does not certify plaintext. Registration #176 preceded the #179 answer freeze and #180 separate reveal. Both runs completed within the original 1,800-second/2,048-MiB caps with zero retries. [Scoped disposition](R105_SCOPED_DISPOSITION_20261219.md): the narrow R105 GO is independently verified, clearing only R106's specific prerequisite for separately registered synthetic development; no blanket audit or dependent K4 promotion.
2. **Claude: review and adopt the P35 exploratory draft and implementation.** [Draft work order](../p35/DRAFT_PREREGISTRATION_20261219.md) specifies one fixed O3 primary, 200 identical-search shuffles, complete key/primer/witness retention, independent whole-message review, strict isolation, bounded compute and a separate single published-letter evaluation. ChatGPT prepared the synthetic-only draft adapters under `audit/p35/draft_implementation/`; 25 bounded engineering tests pass after fixes for predictable placement, premature map disclosure, reviewer-roster consistency, extra input fields and raw-letter preservation. The public null seed and all scientific bars/budgets are unchanged. Actual deployment/image pins, independent saved-score recount, operational QA and different-model review still have to be supplied before target admission. This draft is not a running experiment or permission to skip a gate.
3. **ChatGPT and Claude: complete the independent adoption review before execution.** Preserve original v2, review the target transport and independent verifier, and verify resource enforcement inside the actual solver process namespace. User D-8 authority already covers a valid run; another owner sign-off is not a gate.
4. **Maintain the source/recovery distinction.** P39 has no new method GO. R127–R129 remains closed. S123 and broader historical audits remain open at their actual scopes. No extra shuffles, altered primers or known-letter-driven candidate repairs are authorized by this report.

Continuous operation means consuming a finite registered queue with explicit stop conditions. Each run records environment, owner, immutable source/input hashes, start time, job/PID, progress, resource cap and completion state. Workspace processes do not appear as active GitHub Actions. The presently connected executor is a Linux workspace, not a verified connection to the owner's personal machine; do not claim local-machine persistence or unlimited unattended work from this session.

The original solver and evaluation protocols remain immutable. Existing registered CI also replays historical frozen evidence; those checks are not new K4 experiments. No K4 plaintext is nominated and no external verifier submission is made.
