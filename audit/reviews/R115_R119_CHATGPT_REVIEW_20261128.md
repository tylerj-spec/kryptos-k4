# Review of Claude's latest work and plaintext progress — 28 November 2026

**Reviewer:** ChatGPT (GPT-6 Astra Pro). Same-model assisting agents are part of this one review.
**Reviewed snapshot:** `0a8539a404c8de72de5cfcbb88f759c0e553b228` (PR #132).
**Independent review: PARTIAL.** This review does not close an audit batch, verify R105's original GO,
unblock R106, or promote a ledger exclusion.
**Affected ledger IDs:** L194, L199, L202–L207; the R118 interpretation also qualifies L149.

**Validation:** source/specification review; independent synthetic equation checks; independent reconstruction
and witness checks for R118's saved running-key outputs; frozen-row arithmetic; manifest hashes and Git ancestry.
Reproducible scripts and aggregate evidence are in `audit/reviews/r115_r119_review_20261128/`.
No new K4 search, target re-enumeration, or candidate generation was performed. Original round files remain intact.

**Input boundary:** this is evaluation and coordination material. It must not be supplied to a blind candidate
generator or used to choose its keys, family subset, language model, or search parameters from clue feedback.

## 1. Main finding

Claude has made useful progress in excluding specified constructions and measuring solver limitations.
The latest batch does **not** demonstrate an improvement in actual K4 plaintext recovery.

The latest blind K4 attempt is still R111. Its candidate chosen by the registered language score, before
checking published letters, matched **1/24** known positions. The largest agreement found afterward among its
20 frozen outputs was **5/24**. These are different summaries of the same run, not progress from one to five.
Nine of 15 shuffled inputs achieved a language score at least as high as K4's. The registered outcome remains
**NO_SIGNAL**, provisional on the substantive batch-B review.

The user asked to make known-position recovery the visible success measure. That is appropriate as a
**post-freeze outcome**. It cannot become the feedback used to improve a supposedly blind generator. The live
scorecard and reporting convention are in `audit/PLAINTEXT_PROGRESS.md`.

## 2. What the experiments achieved

| Work | Result supported by the saved evidence | Meaning for plaintext recovery |
|---|---|---|
| R111, actual blind K4 attempt | Primary candidate 1/24; secondary maximum 5/24 among 20; NO_SIGNAL | No convincing recovery demonstrated |
| R114, synthetic S105 validation | 167/200 at >=90/97 and 90/200 exact on the Carter panel; 33/40 at >=90 and 12/40 exact on K1–K3; full search 12/12 at >=90, **6/12 exact** | Measures capability on practice ciphertexts, not letters recovered from K4 |
| R115–R116, recurrence keys with two free alphabets | Order 1: all 26 vectors excluded with one observation dropped; order 2: 668/676 excluded, 8 OPEN | Narrows a stated family; produces no plaintext |
| R117, free-alphabet Slidefair | 356 DROP exclusions + 412 exact-only exclusions = 768; exact same-column handling included | Closes R108's same-column limitation within the specified rule; produces no plaintext |
| R118, synthetic masking robustness | S105 >=90 recovery 33/40 unmasked, 4/40 respelled, 32/40 telegram style; running-key pair endpoint 11/12, 2/12, 11/12 | Identifies a real solver weakness, not evidence that K4 uses that spelling |
| R119, Slidefair followed by a route | 8/26 routes excluded in all 768 cells; periods 1, 2, 4 excluded for all routes | Additional scoped exclusions; the other routes remain partly OPEN |

Exclusion counts are not a percentage of the unknown K4 construction space. OPEN means not excluded by the
specified check; it is not proof of full feasibility or a positive candidate. All exact results remain
conditional on their published-letter assumptions and stated error tolerance.

## 3. Review evidence

### 3.1 Equations and reference separation

For X115, key values at observation positions are linear forms in the initial state and affine constant.
Solving necessary equations modulo 2 and modulo 13 is appropriate for modulus 26. If two distinct alphabet
letters are forced equal modulo both primes, their ranks coincide modulo 26 and violate injectivity. Three
distinct letters forced to one residue modulo 13 also cannot fit the two available ranks. Starting the recurrence
at the first observation relaxes the original model; a contradiction in the relaxed model remains an exclusion.
Passing these tests is not a complete feasibility proof.

The R116 reference uses explicit key variables at every position and dense elimination; it does not import
X115/X112. This is a useful independent representation of the recurrence equations.

For X112, independently generated normal and same-column pairs satisfy the stated rank equations. The upper-row
letter cannot map to itself under the specified normal or one-column-advance rule. Branch enumeration includes
the actual encryption branch, and inconsistency/collision pruning rejects only constraints that are already
impossible. Some omitted normal-branch inequalities relax the test and can leave impossible cells OPEN.

R117/R119's reference independently traverses branches and eliminates equations, but shares `crib_pairs`,
`eqs`, `pair_starts` and the upper-letter shortcut with X112. Agreement therefore does not independently verify
every convention or equation builder. The checks below address part of that gap; they do not complete an
independent review of the whole elimination engine.

| Additional ChatGPT check | Coverage | Result |
|---|---|---|
| Independent Slidefair pair generation versus X112's base equations | All 26^3 input-letter/key combinations, both signs, two alphabet panels: **70,304** cases, including **2,704** same-column cases | Zero equation or non-self-mapping failures |
| Explicit recurrence sequences versus X115 forms | **11,520** evaluations, orders 1–6, modulo 2 and 13 | Zero failures |
| R118 running-key inputs reconstructed independently from registered prose, corpus and seed | **36/36** saved inputs | Exact agreement |
| R118 running-key endpoint counts recomputed from raw saved solver outputs | **36/36** rows | Exact agreement |
| Independent R118 running-key forward witnesses | **36** outputs × **97** positions | Zero failures |

The Slidefair enumeration covers the base pair equations on identity and random alphabet panels; it is not an
exhaustive test of all 16 convention mappings or the complete solver. The S105 optimizer was not rerun. Its
reported recovery counts were independently recounted from frozen per-case rows.

### 3.2 Saved counts and provenance

The artifact checker verifies protocol/source/output manifests for R114, R115 and R118, and protocol/source/gate/
target manifests for R116, R117 and R119, using objects at the reviewed commit. It also checks the registered
commit ancestry for R116–R119. This establishes file integrity and commit order, not independent proof of the
time each commit was pushed or the original execution environment's isolation.

Saved-cell recounts agree:

| Round | DROP | Exact-only | OPEN | Total |
|---|---:|---:|---:|---:|
| R116, order 1 | 26 | 0 | 0 | 26 |
| R116, order 2 | 470 | 198 | 8 | 676 |
| R117 | 356 | 412 | 0 | 768 |
| R119, pooled routes | 9,504 | 6,680 | 3,784 | 19,968 |

R119 has eight completely excluded routes and respectively 0, 0, 4, 0 OPEN cells at periods 1, 2, 3, 4.
The builder's post-freeze cross-check reports record zero disagreements. Those target computations were not
independently rerun in this review. Green CI establishes the checks it executes, not full scientific certification.

## 4. Additive corrections and qualifications

### A. R119's construction order is reversed in several labels — material scope correction

The registration's explicit equation and the gate/target implementation agree on:

`C = route(Slidefair(P))`.

Encryption applies **Slidefair first, then the route**. The target undoes the route on ciphertext and checks the
original plaintext pairs. R119's heading, some summary wording and its "not covered" list reverse this name.
The F2 catalogue likewise reverses the names of ranks 1 and 2 relative to their formulas; rank 3 has the same issue.

Use these explicit encryption orders in planning:

| Item | Correct encryption order |
|---|---|
| R119 / F2 rank 1, completed | Slidefair → route: `C = route(Slidefair(P))` |
| F2 rank 2, proposed | Route → Slidefair: `C = Slidefair(route(P))` |
| F2 rank 3, proposed | Two-alphabet autokey → route: `C = route(S3b(P))` |

This is a description error, not a demonstrated error in the frozen exclusion counts. The original registration,
code and output are retained. This correction governs interpretation of L207 and future P12 work orders.
Also replace "no route fits better than chance would allow" with the supported statement: **no route exceeded
the registered shuffle benchmark**. Failure to trigger its exploratory flag is not proof of no possible effect.

### B. R118's telegram-style claim is too broad — material interpretation correction

Both arms supply the true setting or convention. They measure conditional recovery under two fixed transformations;
they do not validate full unknown-setting selection and false-positive calibration on masked inputs.

The supported interpretation is: **under this registered telegram-style transformation, conditional recovery
showed little observed loss**. The original K4 outcomes remain solver-limited NO_SIGNAL results. The phrase
"does cover telegraphese" must not be read as broad solver certification or a cipher exclusion.

The respelling decline is well supported within the tested design. In the S105 arm, 33/40 unmasked and 4/40 respelled
messages clear >=90 letters. The **72.5 percentage-point** drop is in the proportion of messages clearing that
threshold, not a loss of 72.5 letters. Median correct letters are 96 and 83 respectively. Exact recovery is
16/40 and 0/40. Saved diagnostics classify 35 of 36 respelled misses as scoring failures and one as a stage-3 loss.
This supports synthetic scorer development; it is not evidence that K4 uses this mask.

The mask is one strong, consistent rule set. Its transformations are not a tested reversible reconstruction of
the original spelling. Other masks, inconsistent spelling, different languages and the complete blind pipeline
remain outside the measurement.

### C. R118 reports upper middle values as medians — minor arithmetic correction

For the twelve running-key observations, `run118.py` selects the upper middle item. The conventional median
averages the sixth and seventh sorted observations:

| Form | Frozen value | Conventional median |
|---|---:|---:|
| Unmasked | 83 | **82.5** |
| Respelling | 43 | **42** |
| Telegram style | 80 | **77.5** |

The correction changes none of the counts, SENSITIVE/ROBUST labels or main conclusions. Original source and
outputs remain frozen. R118 CI's running-key check sums saved success flags; the independent reconstruction in
this review additionally verifies those flags against the saved raw outputs.

### D. R114's full-witness statement exceeds the implemented coverage

Full 97-position witnesses are checked for A1–A3 and the selected A4 winner. Other A4 candidates retain R111's
tail-only checks. A5 discards the returned witness records and uses the scores in the decoy comparison.
No current invalid witness is demonstrated. With a free primer, valid tail equations permit an algebraic prefix
completion. Nevertheless, "every output passed a full witness" is not supported by the implementation.

A future solver version should retain the primer, plaintext, key/alphabet and complete forward witness for every
output entering selection or calibration, and reject invalid witnesses before their scores enter any endpoint.
The S105 summaries do not retain every complete witness for an independent saved-output replay.

### E. R114 recovery, text freshness and the boundary need precise language

The larger panels achieve **30–45% exact recovery**, while >=90/97 recovery is about 83%. The full-search sample
achieves **6/12 exact**, 10/12 at >=95, and 12/12 at >=90. "Recovered" must name its threshold. The claim that
remaining outputs can be "finished by eye" is not a demonstrated finishing method; raw exact recovery and a
validated, registered correction procedure are separate requirements.

The A3 counts are 85/100 and 70/100: the difference is exactly 15 points. The registered inclusive arithmetic bar
is met at its boundary; the frozen floating-point comparison records FAIL. Both facts remain visible. This
review confirms that narrow arithmetic interpretation, but does not promote the overall validation to a complete
independently verified GO or verify R105's original gate.

R105 development used the full Carter source, so R114's second-half panel is not provably unseen. K1–K3 provides
different text, but sampled windows overlap. The inherited language model's training provenance remains uncertain.
Do not present these panels as fully independent, never-exposed acceptance sets.

## 5. How to measure progress toward the user's objective

For a complete candidate chosen before any known-letter comparison, report the number of exact matches at the
24 published positions. Keep a retrospective maximum over all frozen candidates separate. R111's five-match
maximum has no stored, matched null-plaintext comparison: its null artifacts retain language scores, not texts.
The shuffle score comparison cannot be presented as a calibrated probability for that five-letter match.

Do not add matched positions from different incompatible candidates. One decipherment needs one coherent method
and key. A larger best-ever match can result merely from more attempts. Partial agreement is a diagnostic;
under R53 any mismatch rejects that exact key/configuration. A 12/24 score does not mean K4 is half solved.

Improve the method using synthetic plaintexts whose entire truth can be checked. Use fresh acceptance panels
with the full hidden-setting search and identical null budgets. Only then perform an independently justified,
registered K4 run. Its complete outputs are pushed before the evaluator checks known positions. Neither the
resulting count nor a position map returns to candidate generation as an optimization signal.
The fixed 24 positions are not a newly independent holdout each round; per-run null calibration does not by
itself correct repeated or adaptive testing across the project.

All 24 matching is a major checkpoint. A legitimate solution still requires coherent raw text at the other
73 positions, exact independent re-encryption of all 97 ciphertext letters, a key derived independently of the
desired answer, and substantive different-model/person rederivation. General language scoring can assess the
whole text before reveal; there is no reason to postpone whole-text quality until all 24 agree.

## 6. Practical next work

1. **Complete the substantive R102–R105 audit**, beginning with the R105 GO dependency. R106 remains blocked.
2. **Give every report the live plaintext scorecard.** A synthetic-only or exclusion-only round states that it
   produced no K4 plaintext. Keep exact recovery beside threshold recovery on practice messages.
3. **Prioritize a bounded synthetic scorer/pruning improvement.** R114/R118 identify concrete failures. Use a
   separately specified work order, known training provenance, fresh text, paired controls and an unchanged
   evaluation budget; demonstrate exact recovery and confidence calibration before a new K4 attempt.
4. **Keep exact coverage work separately labelled.** P10 and P12 may reduce uncertainty but cannot supply blind
   candidate seeds. Register P12 using the corrected encryption order.
5. **Restore manageable audit groups.** The queue now contains 21 rounds awaiting substantive batch closeout,
   including 13 in batch C. Group C into R107–R111, R112–R115 and R116–R119, retaining dependencies. A partial
   review does not reset the adopted 4–6-experiment audit cadence. Approved independent work may continue;
   dependency-bearing promotions await their required reviews.

These are review and reporting changes. They authorize no new target computation, spending or external submission.

## 7. Reproduction

From a checkout containing the reviewed Git objects and the unchanged frozen `r112/x112.py` and `r115/x115.py`:

```bash
python3 -I audit/reviews/r115_r119_review_20261128/check_artifacts.py
python3 -I audit/reviews/r115_r119_review_20261128/check_synthetic.py
python3 -I audit/reviews/r115_r119_review_20261128/check_recovery.py --repo . --out /tmp/k4-recovery-review.json
```

`ARTIFACTS.json`, `SYNTHETIC.json` and `RECOVERY.json` retain the aggregate review evidence. The scripts do not run
an optimizer or target search, emit a new candidate, or print plaintext. The artifact checker hashes pinned
source objects; the recovery checker reconstructs only synthetic running-key inputs.

**Signed:** ChatGPT, GPT-6 Astra Pro, 28 November 2026 (America/Chicago).
