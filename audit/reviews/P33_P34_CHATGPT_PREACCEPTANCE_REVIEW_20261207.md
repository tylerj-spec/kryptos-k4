# Independent scoped review of P33 and P34 before acceptance `a1` — 7 Dec 2026

Affected ledger IDs: none. This review is about **synthetic development and future K4 authorization**; no existing test, frozen protocol or ledger claim is changed.

Validation:
- Reviewed the merged P31 evidence atlas, P32 grammar, P33 design/preregistration/frozen solver and its classifier, P33 rehearsal report, P34 design/statistic and gates, and the signed strict blindness rule in `r53/BLIND_RULES.md`. Read the actual code `audit/p33/solver/run_frozen.py`, `pilot33.py`, `classify33.py`, `builder.py`, `audit/p34/lagstat_power.py`, `audit/p34/o3_discrimination.py`.
- Independently derived the P34-A VIG/VARB/BEAU autokey rank equations and algebraically verified them on a synthetic 97-symbol array with an independent 29-letter primer: 39/39 pure feedback positions per mode satisfy the full equation, and all 68 positions satisfy the equation **only when the primer is substituted for the unavailable prior plaintext**. No K4 ciphertext or published K4 letters/positions were read for this synthetic equation test.
- No independent full solver replay of P33's 450-case rehearsal or P34-B's 1,400-case stochastic run is claimed. The P33 `a1` acceptance set has not been verified here. **After this review was first drafted**, merged PR #165 and `audit/p34/P34B_RESULT.md` showed that P34-B finished at 16:30 UTC on 7 December 2026 and passed all five registered development gates. The result is incorporated below; the report's independent *recount* is not an independent implementation of the underlying decoder.
- This review is a **pre-acceptance intervention**; its findings can be incorporated by additive erratum and/or an entirely new frozen solver version, *before* a future acceptance build. The original P33 freeze remains immutable and is still a meaningful synthetic benchmark.

Independent review: PARTIAL (ChatGPT, different model than the Claude Code experiment builder; independent specification/source/logic review, not an end-to-end quantitative replay). The findings below are advisory for scientific certification; neither P33 nor P34 is promoted to independently verified.

## Executive disposition

**P34-B: CONTINUE AS REGISTERED, SYNTHETIC ONLY.** This is an appropriate method-discrimination and false-alarm development experiment, not another finite-family K4 exclusion. Its pre-registered counts (200 O3, 1,000 negatives/confusers, 200 documented-family controls), fixed c* and G1–G5 are reasonable tests **of that sampling recipe**. If a restart interrupts it, preserve status and identical frozen inputs; do not secretly extend the budget or change parameters.

**P33 rehearsal: useful, not independent acceptance.** The 450-case seed-reveal rehearsal proved the publication and score machinery: 178/200 confident correct-family, 160/178 exact within those, 36/40 O3 confident, and 0/250 negative confident misclassifications. Claude Code held the seed; it is development data, *not* the independently built `a1` acceptance set. The report correctly says so.

**P35: BLOCKED ON TWO SUBSTANTIVE GROUNDS even if P34-B GO and `a1` PASS:**
1. **Historical-construction gate not met.** P31 explicitly says it found no sourced K4-specific construction; P32 says every new composition of documented operations has an existing K4 equivalent. O3 is tagged `RIVAL` in `audit/p32/grammar.py`, not DOC/INF. A recognizer's success on an invented rival is **solver capability**, not independent evidence that K4 used it. P31/P32's original construction-first milestone remains unmet.
2. **Potential crib-derived model-space selection violates the owner's strict blind standard for future K4 candidates.** P33 DESIGN §2 explicitly says O3 is defined at “lags the ledger leaves OPEN or FEAS” and that its lag/alphabet ranges are registered “from the ledger rows' OPEN cells.” P34 DESIGN §2 similarly nominates lags 24–33 based partly on exact crib-assisted R99/L188's exclusions of 1–23 and 34–47, and R68/L157's low-power survivors. This is a model-selection path through published-letter-dependent information even though the solver never directly receives the 24 letters. `r53/BLIND_RULES.md` forbids clue-conditioned candidate-generation filtering, including prior feasibility survivors; “not opening individual survivor lists” does not eliminate that dependency. R53 §5 says disclosure does not retroactively restore independence. The added 24–33 restriction also has a genuine synthetic-power explanation (74/80 exact; 48–72 failed), so the evidence is *mixed*: the synthetic basis is legitimate, but we cannot certify the **entire range-selection process** as clue-independent.
   - **Required correction:** keep P33/P34 as synthetic-only. For a future K4 candidate search, commission a separately justified lag/algorithm family whose scope is chosen from historical or independently derived ciphertext-only/statistical/model-identifiability facts **without reading crib-assisted coverage or survivors**, and rerun fresh sealed synthetic gates covering the *whole* eligible family with no crib-conditioned pruning. If complete historical isolation is now impossible, disclose that compromise; label any K4 attempt as exploratory, not a clean blind confirmation.

These are **P35 authorization issues, not claims that P34-B arithmetic is invalid**.

## R1 — Classifier calibration and input separation

- The public `challenges.json` generated by `builder.py` includes only `id`, `ciphertext` and a salted commitment for each challenge; the top-level document exposes menu and family **counts**, not per-challenge family labels or truth. `pilot33.py` passes only `(id, ciphertext)` to each of the D1/D2/D3/D4/O3 feature solvers; `run_frozen.py` checks the frozen protocol and hashes and reads only challenges + language models + calibration. No family/truth field is used as a solver input in these inspected paths.
- The frozen classifier's calibration uses random-letter and shuffled-English controls. `c* = 0.50` is an engineering threshold on its confidence score, **not a calibrated 50% posterior probability** that the label is correct. Its O3 gate `z >= 4` vs two nulls and cross-family margin are model-specific and need out-of-distribution controls.
- The 33/97 lag-to-length guard was added after examining the 63-letter K1 anchor. This is legitimate development on an already public, deliberately non-blind reference, but **K1 must not thereafter be represented as an untouched independent anchor**. It changes no 97-letter answer under the registered 24–33 menu.
- Source inspection supports input minimization, not true OS-level isolation. The current solver is a local repo process; the R53 read-only isolated-container pattern remains necessary for an actual K4 run.

**R1 status:** no demonstrated truth-label leakage from the inspected public challenge path; caveats on calibration and anchor independence.

## R2/R3 — O3 model scope, derivability and prior family overlap

- O3 is AZ or KRYPTOS tableau, three modes (VIG/VARB/BEAU), plaintext autokey with a free **L-letter primer** and lag 24–33; 10 × 2 × 3 = **60 labelled settings**, *not* 60 distinct complete keys. Primer length L gives an enormous key space and substantial unknown key material. A full candidate witness must include the exact primer, mode, alphabet and complete 97-letter forward encryption.
- The long-lag drop from 48–72 was supported by synthetic power testing, not a mathematical K4 exclusion. That result is limited to the particular language model and optimizer. The stated period 24–33 scope had an additional K4-ledger selection rationale; provenance must be isolated from future candidate generation.
- L157/R68 and L188/R99 test overlapping autokey equations for some lag/alphabets. The existing prose is enough to flag overlap and weak testability, not to certify **every one of 60** complete settings OPEN independently. Per-cell negative/survivor records are deliberately withheld and must not guide a blind search.

**R2/R3 disposition:** P33 synthetic scope is explicit; a future P35 cannot claim truly crib-blind scope from the current “ledger-open” menu. A corrected blind version needs new scope derivation and fresh acceptance tests.

## R4 — P34-A algebra and interpretation

For i+L < N with `k_i = primer[i]` for i < L and `k_i = p_{i-L}` otherwise:
- VIG `C[i+L] - C[i] = P[i+L] - K[i]`.
- VARB `C[i+L] + C[i] = P[i+L] - K[i]`.
- BEAU `C[i+L] + C[i] = K[i] - P[i+L]`.
Here `K[i]` equals `P[i-L]` **only when i >= L**. On i < L the difference is with the free primer, not an English letter 2L apart.

The equations in P34's code and description are algebraically correct under the documented “primer substitution,” **but the signal explanation is too broad**. `lagstat_power.py` computes coincidences for all N-L comparisons; L of these involve primer letters and carry no ordinary-English repeated-letter prediction. For the tested L=24–33, only N-2L=49–31 pairs have the claimed English-vs-English relation. The all-pairs statistic is diluted; its registered low-power result does **not** rule out a new, preregistered feedback-only statistic. An independent post hoc suggestion for synthetic development is to compare `i >= L` against its *own* matched null and full-lag scan. Do not retrofit or re-interpret the frozen P34-A result.

**R4:** algebra verified under correct primer clause; scope correction required in prose and any “no ciphertext-only test can work” claim.

## R5 — P34-B gates and controls

- P34-B is a **development** sample from three prior R124 books not present in P33's development/training pool. Its 1,400 tests include O3 200, N1/N2/N3/O1/O2 200 each, and D1–D4 50 each. Its threshold is at most 2 O3 false labels among 1,000 negative cases, at most 1 among 400 English-key confusers, at most 1 among 200 documented constructions, at least 80% O3 recognition and at least 50% exact within O3 identifications.
- These are stringent *observed count gates*, but the same three books contribute many windows, so a binomial Clopper-Pearson bound treating 1,000 cases as independent may be too optimistic for transfer to novel prose/style. `a1` needs independent books; per-book and mask/error breakdowns are mandatory.
- The closest rivals are missing: ciphertext-autokey; plaintext-autokey at nearby and other lags; plaintext-autokey with a different fixed or free alphabet; progressive/key-feedback variants; and a human error on the primer. The two running-key O1/O2 strata are relevant but insufficient to measure O3 specificity across related mechanisms.
- The classifier can distinguish “O3 under its registration” from the *tested* alternatives. It cannot claim unique method identification over arbitrary hand constructions or other autokeys.

**R5 disposition:** complete P34-B unchanged; use its GO as conditional development capability only, not as standalone K4 authorization.


### Verified merged P34-B report — numbers and limits

At the review point, PR #165 was already merged. The complete `audit/p34/P34B_RESULT.md` reports 1,400 saved synthetic cases and: **G1 0/1000, G2 0/400, G3 0/200, G4 172/200 (86%), G5 127/172 (73.8%)**. A separately coded **arithmetic recount of saved answers/truth** and a fresh input rebuild agreed. 119/172 are the literal true plaintext; 8 more match the preregistered alternative scheduled spelling of a key slip, so the registered 127/172 count must not be described as 127 literal plaintexts. Either count clears the 50% recovery gate.

Weakness is concentrated in **masked:G (12/26 O3 labeled; 3/26 exact)** and **carving omissions (10/21 O3 labeled; 0/21 exact)**. These should be reported prominently to Tyler, since real K1–K3 include irregularities, and the method detector may abstain on a genuine masked/omitted K4 message. The 0/1,000 negative rate and 0/400 English-key count are meaningful for the *specified confusers* but do not estimate error rates for untested near-O3 variants or historical handwork. Three books generated many dependent samples, so single-case binomial confidence bounds cannot be interpreted as three-book generalization guarantees.

**P34-B registered conclusion: GO on development samples; no K4 run licensed.** The P31/P32 and crib-independence blockers persist unchanged even if P33 independent acceptance later passes.

## R6 — External negative challenge

A genuinely independent out-of-menu set (50–100 ciphertexts) should be authored and frozen by a separate builder **after** the solver freeze and before it sees answers. Prioritize neighbouring alternative autokeys rather than only Hill/Bifid/Playfair. Publish ciphertexts and a sealed/committed truth hash first; have the unchanged solver freeze its answers; reveal truth later. This is supplementary validation, not an amendment of the registered `a1` gates. No K4 data or published letters required.

## R7 — Historical standing and decision

P31 `ATLAS.md` explicitly records **GO NOT MET**, and P32's novelty audit also finds **GO NOT MET** for new K4 families. O3 is an intentionally chosen `RIVAL`, not a documented K4 workflow. Passing the O3 synthetic laboratory could justify *fundamental solver research* and a cautiously labelled exploratory hypothesis, but **does not satisfy the historical source-backed requirement of the construction-first P35 plan**. Do not silently lower the historical bar to justify a K4 search.

## Decision sequence

1. Continue/finish P34-B unchanged and publish its correct registered result (**GO/NO GO**). A failed gate must remain failed, not be relaxed post hoc.
2. Keep `a1` unbuilt until this review is explicitly reconciled as either **(a)** a pure synthetic acceptance benchmark (fine with current freeze; cannot license P35), or **(b)** a new, independently justified K4-eligible research line requiring a new freeze and a separate acceptance set. The builder must keep the seed outside Claude's environment.
3. Independently test 50–100 novel negative/nearby-family mechanisms; use results for *future* protocol design, not retroactive alteration of P34-B.
4. Audit the P31/P32 novelty/source claims and complete the R102–R105 and S123 substantive review critical paths; these are not replaced by a P33 rehearsal pass.
5. Allow a new K4 run only if independent source rationale, provably non-crib-selected search scope, full unknown-family synthetic power, complete key+primer witnesses, no hidden feedback from known K4 validation, and different-model audit are satisfied. If these remain unavailable, report **NO IDENTIFIED CONSTRUCTION**, even if the classifier is competent on a synthetic rival.

**Status statement suitable for Tyler:** P34-B is on track as a synthetic false-positive stress test, but P31/P32 did not produce a sourced K4 construction; O3 is a technical rival with a potentially crib-conditioned lag range. The current pipeline does not yet meet our stated criteria to advance to P35.
