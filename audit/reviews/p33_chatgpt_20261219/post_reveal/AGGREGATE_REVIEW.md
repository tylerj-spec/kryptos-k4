# Additive post-freeze aggregate review of P33 a1 and P38 x2 — 19 December 2026

Affected ledger IDs: none. Synthetic acceptance and adversarial validation only; no K4 computation or ledger promotion.

Validation:
- Work began only after the a1 and x2 answer freezes were merged. The initial REVIEW.md and its artifact manifest remain unchanged.
- Independently authenticated/unsealed a1 in memory using the published cryptographic format and checked all 450 public record commitments; no project evaluator was imported.
- Independently recounted family identification, literal and scheduled-key exact plaintext, per-condition results, negative labels and original acceptance gates. Compared each recoverable row's registered letter count and correct-family flag against the frozen evaluator: zero discrepancies.
- Verified x2's original public truth digest, exact unique input/output IDs and all 10 reset-feedback ciphertexts with new equations. Independently derived and verified the false no-reset reading and its error recurrence for all 10.
- Outputs contain aggregate metrics and the identifiers of already public answer cases. No seed, private key, raw truth, raw corpus or private plaintext is reproduced. No K4 data was read.

Independent review: PARTIAL. One ChatGPT-model aggregate/source/math review, not another complete independent solver replay. Local reveal validation does not imply that the seed/truth publication has completed; that is tracked separately by the main audit.

## 1. Independent a1 acceptance recount

The original pooled and family gates pass on the complete registered sample. This is a frozen-algorithm synthetic acceptance result, subject to the separately required contamination report and execution/custody qualifications in the initial review.

| Measurement | Independent count |
|---|---:|
| Confident correct family, recoverable sample | 174/200 (87%) |
| Registered exact plaintext, all recoverable cases | 158/200 (79%) |
| Literal exact plaintext, all recoverable cases | 150/200 (75%) |
| Registered exact within confident correct-family cases | **157/174** (90.2%) |
| Literal exact within confident correct-family cases | 150/174 (86.2%) |
| Confident false in-menu labels on negatives | 0/250 |
| Recoverable-case abstentions | 25/200 |
| Families satisfying original certification gates | D1, D2, D3, D4, O3 |

**Denominator distinction:** 158/200 overall registered exact is not 158/174 within correctly identified families. One true D4 case is labeled D1 while recovering its registered scheduled-key reading exactly. Under the unchanged registration it contributes to overall exact recovery, but not to correct-family identification or exact-within-correct-family. There are eight scheduled-only exact cases overall; seven occur within the correctly identified set. Do not call all 158 literal recovered plaintexts.

| True family | Correct confident label | Literal exact, all 40 | Registered exact, all 40 | Registered exact within correct labels |
|---|---:|---:|---:|---:|
| D1 | 34/40 | 28/40 | 30/40 | 30/34 |
| D2 | 40/40 | 40/40 | 40/40 | 40/40 |
| D3 | 34/40 | 30/40 | 33/40 | 33/34 |
| D4 | 33/40 | 29/40 | 31/40 | 30/33 |
| O3 | **33/40** | **23/40** | **24/40** | **24/33** |

O3 meets the original 32/40 correct-identification bar and 50% exact-within-correct bar. No N1/N2 challenge is confidently named O3. These are unchanged observed-count gates, not a proof of 80% success for every English style or key distribution.

### O3 condition breakdown

| Registered condition | n | Confident correct O3 | Literal exact | Registered exact | Abstain |
|---|---:|---:|---:|---:|---:|
| Plain | 21 | 21 | 18 | 18 | 0 |
| Telegram mask T | 6 | 5 | 5 | 5 | 1 |
| Germanic mask G | 5 | 2 | **0** | **0** | 3 |
| Ciphertext omission | 4 | 2 | **0** | **0** | 2 |
| Key slip | 3 | 2 | 0 | 1 | 1 |
| Plaintext misspelling | 1 | 1 | 0 | 0 | 0 |
| **Total** | **40** | **33** | **23** | **24** | **7** |

Identification and exact plaintext are different achievements. The two named omission cases and two named Germanic-mask cases do not establish successful plaintext recovery. The small condition counts are diagnostic observations, not reliable population-rate estimates. The misspelling row contains only one challenge.

## 2. Independent x2 recount

The solver gives two confident O3 labels in 50 independently constructed near-family cases, with no other confident family labels. Neither reading reaches the preregistered 95/97 true-equivalence criterion. Both are reset-feedback cases; the remaining 48 answers abstain.

| Construction | n | Confident O3 | Confident any in-menu | True-equivalent readings |
|---|---:|---:|---:|---:|
| Reverse feedback order | 10 | 0 | 0 | 0 |
| Alternating cipher/plain feedback | 10 | 0 | 0 | 0 |
| Affine progressive feedback | 10 | 0 | 0 | 0 |
| Reset feedback | 10 | **2** | **2** | 0 |
| Post-route autokey | 10 | 0 | 0 | 0 |
| **Total** | **50** | **2** | **2** | **0** |

The observed false-label rate is 2/50 for this particular panel. P38-ext did not preregister a numeric pass/fail gate; do not invent one after seeing this outcome, import the development panel's threshold, or interpret these five constructions as a representative sample of every possible alternative.

### Exact structure of the two false readings

| Public answer ID | Claimed setting | Label score | Literal matches | Match counts by lag block |
|---|---|---:|---:|---|
| X009 | AZ, VIG, L=32 | 0.9766 | 65/97 | 32/32, 32/32, 1/32, 0/1 |
| X019 | KA, BEAU, L=33 | 0.8143 | 68/97 | 33/33, 33/33, 2/31 |

Both answers recover the **true primer** and the true alphabet, lag and tableau mode. The mistake is the feedback schedule: the solver assumes uninterrupted plaintext autokey, while the true mechanism resets to the primer on every block whose zero-based index is 2 modulo 3.

The independently reconstructed ordinary-autokey reading is byte-for-byte identical to the corresponding public solver plaintext in both cases. These are structured errors from a wrong mechanism, not random unrelated strings or a failed forward-witness check. Every retained public witness still re-encrypts exactly under its claimed ordinary O3 model.

## 3. Why the reset yields a convincing prefix

Work in ranks modulo 26. Write the tableau equation as

    c_i = a p_i + b q_i

with (a,b) = (1,1) for VIG, (1,-1) for VARB and (-1,1) for BEAU. Let k_r be primer rank r and L the lag. Ordinary O3 uses q_i = p_(i-L) after its primer. The rival instead uses k_(i mod L) whenever floor(i/L) is 2 modulo 3.

If the ordinary-O3 decoder recovers the correct primer, its first two lag blocks agree exactly with the real text. Define e_i = decoded_p_i - true_p_i. In the first reset block,

    e_i = a b (k_(i mod L) - p_(i-L)) mod 26.

More generally after the primer,

    e_i = a b (delta_i - e_(i-L)) mod 26,

where delta_i is k_(i mod L) - p_(i-L) at a reset and zero elsewhere. Consequently, isolated correct letters in the wrong third block occur where the primer and previous plaintext happen to agree. In the next non-reset block, the existing error propagates with the factor -ab.

The independent script verifies this recurrence at every eligible position in all 10 reset controls, and re-encrypts all 10 true ciphertexts with no discrepancy. This explains the exact first 64 or 66 correct letters and the incorrect final block in the two named cases.

The public predicted final blocks are not coherent English. Their high *combined plaintext-plus-primer* language score and valid witness therefore cannot replace whole-message inspection.

## 4. Does the prospective whole-text standard address this risk?

**It addresses both observed failure cases sufficiently to draft a bounded P35-exploratory protocol. It does not certify O3 as a uniquely identifiable historical mechanism.**

The existing requirement to read every one of the 97 characters, every lag block and every block transition rejects both observed x2 outputs: a coherent first two blocks cannot excuse a nonsensical final block. No new numerical threshold is needed to make that distinction, and no threshold should be tuned on these revealed cases and presented as independent validation.

For the P35 registration:
- Preserve the original frozen decoder and preselection rule. Do not “repair” its output by adding the reset mechanism after seeing K4.
- Require the exact no-repair, all-letter reading and an independently implemented full witness before any positive solve interpretation.
- Report the whole-message judgment separately from classifier score, because the latter demonstrably gives high scores to these wrong mechanisms.
- Freeze the primary candidate and all permitted supplemental evidence before the single known-letter comparison. Do not let a favorable published-letter count overrule an incoherent block.
- Keep same-search nulls, fixed compute limits and the exploratory scope/provenance label. The original family and lag selection were historically crib-conditioned; the synthetic result does not erase that history.
- State that an abstention or an incoherent result is not an exclusion of arbitrary autokey, resets, masking or errors. It is a negative result for the registered attempt.
- Keep the final target-registration review and input-isolation checks as real gates. This aggregate review is not their substitute.

A more demanding **automatic** whole-text detector would be new solver development and would need a fresh concealed test. It is unnecessary to pretend such a detector has already been certified in order to register a bounded exploratory test with a strict positive-evidence standard.

## 5. Reproduction and boundaries

recount_aggregate.py accepts the local evaluation checkout and original a1 evaluation path as explicit arguments. It opens the a1 seed/truth only in memory, checks commitments, independently counts the registered rules and writes aggregate_checks.json. It never writes the seed, private plaintexts or raw truth to its report.

The script's a1 metric rows match the frozen evaluator with zero discrepancies. Its x2 claim/alphabet/primer comparisons and independent reset equations agree with all 10 reset records and both retained wrong readings.

The original no-truth REVIEW.md remains a chronological record of the earlier source/witness review. This additive report must not be used to relabel that earlier work as truth-blind after the fact. Contamination analysis, public reveal status and any external-publication approval remain tracked by the parent audit.

