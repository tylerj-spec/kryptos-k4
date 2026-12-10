# Claude Code execution handoff — construction-first K4 program (9 December 2026)

Affected ledger IDs: none. **This is an execution order, not a new experimental registration, K4 result or ledger promotion.**

Validation:
- Reconciled live merged PRs #159–#168, including the R53 strict blind rule, construction-first strategy review, the independent P33/P34 review (#166), P34-B results (#165), P37 source/scope work, P38-dev near-O3 findings (#167), and the owner's D-8 standing authorization (#168).
- This document specifies **owners, deliverables, constraints, order and decision gates**. It does not run a cipher, change any frozen synthetic files, certify the incomplete audit backlog, approve external submission, or claim progress beyond the last independently reported K4 result.
- Where it proposes novel work or bounds, the builder must preregister separately *before* generating acceptance controls or touching K4. Existing P33 and P38 registrations govern their current acceptance sets without alteration.

Independent review: PARTIAL (ChatGPT different-model process/scope review of P33/P34; this handoff is coordination, not a new independent reproduction of R99, R102–R105, S123, P37 or the complete P33 solver).

## 0. Mission and exact status at handoff

**Strategic objective:** discover a genuinely reproducible, reversible, period-plausible **construction** for K4, not accumulate more exclusions. The 25-meter milestone remains: one independently justified candidate construction, a unique ciphertext-only or blind-solvability prediction, and demonstrated identification/recovery on fresh concealed 97-letter examples. The ultimate bar is a coherent 97-character K4 plaintext, complete derived key and independently replicated forward encipherment, then a *single post-freeze* check of the 24 published positions.

**What is and is not demonstrated:**
- Real K4: **R127's primary 5/24, R129 INCONCLUSIVE (p ≈ 0.020); no verified plaintext.** This is not an improving time series and must not drive candidate tuning.
- P31 evidence atlas and P32 hand-operation grammar: complete and useful, but their source-backed K4-construction and new-family **GO criteria were not met**. No documented K4 encryption operation has been established.
- P33 frozen v2: unknown-family synthetic classifier; rehearsal **36/40 O3 identified**, 0/250 confident false on that development draw. Formal acceptance `a1` is not on main in the checked record.
- P34-B (PR #165): **GO on development**: 172/200 O3 recognized, 127/172 according to registered exact/scheduled-spelling convention (119 literal exact); 0/1,000 tested negative/confuser cases and 0/200 documented-family cases falsely named O3. Not K4 evidence.
- P37 (PR #167): generated **clue-free synthetic lag scope 1–34**, but original family choice and v2's lags 24–33 have crib-assisted historical provenance. A v3 scope extension would not retroactively make the O3 family independent, and should not be undertaken just to recreate excluded-key counts. P37's later ledger comparison is not authorized as a blind search-space filter.
- P38-dev (PR #167): **one confident wrong O3 label out of 240 near-O3 controls**: constant-shift autokey, confidence 0.9783, only **52/97 true letters**. 239 abstentions. A valid cipher witness and high label confidence **do not** demonstrate true plaintext or unique construction.
- D-8 (PR #168): Tyler **already grants standing authorization** for a K4 run **once** all valid-experiment gates hold. Do not ask for per-run sign-off or treat a lack of a reply as another prerequisite. This authorization does **not** relax blind input separation, fresh sealed controls, freeze chronology, independent preregistration review, complete witnesses, independent reproduction or external-submission restrictions.

## 1. Ordered work packages and responsibility

### A — READY NOW: stage the independent P33 `a1` acceptance (P33; critical prerequisite)

**Claude responsibility, now:** Inspect main for any existing `audit/p33/acceptance/a1/` build/reveal. Confirm the 21-file `audit/p33/PROTOCOL.sha256` freeze, the current `BUILDER_STEPS.md`, the rehearsal's chronological CI check and the latest independent-review errata. Publish a short *readiness report* with commands, required files, source restrictions, error handling and acceptance thresholds. Do not edit pinned v2 code or choose a seed.

**Independent BUILDER responsibility:** A person/environment inaccessible to Claude Code (e.g. Tyler's separate computer or a genuinely separated ChatGPT workspace) draws the random seed and fresh 40-book pool. They create `a1/challenges.json` and `a1/truth.sealed` under the already-frozen menu/counts and commit **both together** before solver exposure. They never disclose seed, truth, selected books, construction choices or complete plaintexts to Claude. The source `audit/p33/BUILDER_STEPS.md` is canonical. If this builder cannot be isolated, report **BLOCKED ON INDEPENDENT BUILDER**; do **not** fake independence by running Claude's own seeded copy.

**Claude responsibility once `a1` is merged:** Run `p33-solver-v2` **unchanged** on ciphertexts only; freeze/push `answers.json` and `solver_log.txt` in a separate commit. Verify hashes, one output per input, the exact pinned solver and no truth reads. Only then does the independent BUILDER reveal the seed in a later commit; CI verifies freeze < build < answers < reveal, re-encrypts truth and scores.

**Decision:** The frozen standards are binding, especially **O3 32/40 confidently correct family**, **≥50% exact among correctly identified O3**, zero N1/N2 confident O3 classifications, and pooled/overall negative gates from the original preregistration. Count accepted scheduled spelling separately from literal 97/97; report per-mask and omission results. If a gate fails, record **NO-GO**. Never reuse `a1` to tune or rerun a changed solver. A new version needs a new registration and independently sealed `a2`.

**Dependency:** `a1` depends on the independent builder, **not** on P37/P38. While awaiting it, continue tasks B, C and D; no background work is presumed unless an actual tool/scheduler runs.

### B — READY NOW: independent P38-ext near-family adversarial test

**Independent builder (ChatGPT or Tyler):** Create 50–100 fresh, 97-character English-based ciphertexts from unannounced out-of-menu constructions. Prioritize alternative autokey sources, shifted/progressive feedback, off-range/near-range lags, mixed or free alphabets, nested/autokey-with-omission, and plausible hand-copy errors; ensure they are not all code clones of Claude's known P38-dev list. Use a *separate* generation and re-encryption path. Commit only the challenge set and committed SHA-256 of private truth, exactly in `audit/p38/PREREGISTRATION.md §5`. Keep the complete truth off the solver environment until answers merge.

**Claude:** Never inspect the independent construction source or truth until after answers freeze. Run only the 21-hash-frozen v2 solver. Push complete answers and log. Independent builder then reveals truth; scorer checks the original committed hash, independent encryption, correct text and the P38 notion of **true-equivalent reading ≥95/97** (which is a near-rival metric, *not* a K4 solution bar). Report every confident wrong O3 case including plaintext block alignment, confidence, full 97-letter discrepancy, and whether the claim's forward witness only tautologically verifies itself.

**Decision:** Publish false O3 and any-family-label counts with exact denominators. The independent P38-ext procedure has no specified numerical pass gate beyond the published scoring; **do not invent or retrofit one after viewing outcomes**. Treat a reproducible structured false classification that could mislead a K4 reading as a P35 threat requiring independent risk review.

### C — CRITICAL PARALLEL: substantive scientific audit rather than more numerical recounts

**Prepare audit-ready packages** (original frozen hashes/branches, simplified equations and independently reconstructible toy examples) for:
1. **Batch B: R102–R105 / S105** (R106 remains blocked until actually independently reviewed).
2. **S123 / R120–R129 full chain** (wrong spelling, solver choice, calibration, registration changes after R125/R126, complete key/witness retention, corpus independence).
3. **P33/P34/P37/P38** (the published frozen chain, language-model inputs, classifier rules and actual K4-ready witness capability). **Different model/person must do an independent source/math replay**; an independent *recount* of builder-generated JSON is only partial.
4. **R99/L188 exact overlap**, limited to independently validating its claims and assumptions; never feed its known-letter survivors or excluded lags into a blind candidate generator.

**Claude:** Surface reproducible source, tests, controls and integrity hashes; seek a genuinely different-model review. Do not audit your own code and label it different-model independent. Report unresolved discrepancies as **PARTIAL/NOT VERIFIED**, not as passes. No broad new family-search rounds until critical dependencies have an owner and a written closeout path.

### D — PRIMARY DISCOVERY TRACK: find a sourced construction, not another convenient cipher family

**Start now even if `a1` is blocked.** Revisit P31's evidence gaps using *legitimate public* period documentation of Sanborn's handwork and Scheidt's teaching, especially historical **K1/K2 coding chart** images, K3 worksheet/layout geometry (R72), contemporary interviews and non-answer-bearing sculpture or installation images. Never open or ingest unreleased K4 answer/key materials, 2025 archive-sale answer documents or a purported leaked solution to train the solver.

**Source-to-mechanism cards:** Make at most **two** shortlists per batch. Each must contain:
1. **Evidence:** primary source image/page/quote and acquisition/provenance hash; DIRECT versus INFERRED versus SPECULATIVE distinctly labelled. The same author quoting another source is not a second independent attestation.
2. **Human workflow:** exact order of text preparation, key/tableau construction, handwritten grid/turn, copying/omission, masking and carving; how 97 output letters arise; each stage reversible with a worked 20–30-character example and complete 97-symbol round trips.
3. **Novelty/equivalence:** comparison to ledger, P31/P32 grammar, R72/R76/R119/R128, exact exclusions and previously tried error mechanisms; whether it is genuinely novel rather than a relabelled old route.
4. **Discriminating prediction:** a concrete *ciphertext-only* invariant or a preregistered blind-classifier decision that separates it from closest constructions, before looking at K4 outputs. Predeclare synthetic power, near-family nulls and false-positive adjustment across tried variants.
5. **Falsifier and bounded cost:** specify what would disconfirm it, the one experiment that would do so, resource budget, and stop rule.

**GO for construction progress:** at least one **independently justified, distinct, reversible mechanism with a discriminator that works on fresh concealed examples**. If none, record **NO SOURCE-BACKED CONSTRUCTION**, do not award O3 historical credit merely for classifier success. German/Dutch-like English respelling may be a separately registered mask alternative, **not** an established account of Scheidt's “masking.” Test omissions explicitly; current P34-B O3 recovered **0/21 exact** under carving omissions and **3/26 exact** with its Germanic mask.

### E — CONDITIONAL ONLY: prepare one P35-exploratory K4 run

**DO NOT RUN yet.** D-8 makes Tyler's authorization standing, but the following *preconditions* remain:
- G0 independent scope review clearly labels **exploratory** and discloses O3's clue-conditioned *family and lag-selection history* under `r53/BLIND_RULES.md`; a v2 24–33 search cannot honestly be called a de novo crib-independent method-selection confirmation. Do not use the L188 survivor/excluded-lag lists to seed, filter or rank candidate generation. A clean, separately sourced mechanism can qualify for a different preregistration, but does not retroactively make O3 clean.
- G1 new K4-target preregistration, QA manifest and full input isolation reviewed by another model/person and **merged on main before K4 computation**. Fix exactly one primary chosen candidate (plus any preregistered supplemental candidates), full 97-character outputs, complete alphabet/mode/lag, primer/key, original ciphertext hash, source/model hashes, language score, 97-position forward-encryption witnesses and all search/null controls. Fixed resource budget, attempt count, stop rules and same-search nulls.
- G2 the independently built `a1` certifies O3 under its original bars, plus explicit evaluation of the P38-ext risk. A P38-ext concern can hold the candidate evidence claim even when nominal P33 passes.
- G3 isolated K4 candidate process sees **only original K4 ciphertext**, pre-reviewed code/models and general-language priors; no known published-letter clues, offsets, crib-derived survivors, candidate-selection feedback, prior target-dependent masks, hidden answer archive or validation output. Freeze/commit **every** full candidate/key/witness *before* the separate known-letter evaluator is allowed to run.
- G4 independent replay of all 97 cipher characters and a stringent all-**97-letter** English-readability check, including **every autokey lag block**. A 52/97 high-confidence false O3 reading is specifically disallowed as a solve signal. After freeze, compare the **one primary preselected** output against the published 24 positions and matched nulls; report the number of historical K4 attempts and selection caveats. A genuinely persuasive result needs coherent whole-text plaintext, reproducible key, and independent full re-encryption and postfreeze clue agreement. Even 24/24 alone is insufficient without the witness/novel plaintext.

**D-8 applies automatically** to a valid preregistered and independently reviewed run: do not seek another owner sign-off. Stop and notify Tyler if a plausible full-text plaintext emerges; **do not submit externally** without the separately required approval. If `a1` fails or preregistration review identifies an unresolved blocker, **NO K4 run**. Do not restart/tune based on a postfreeze 24-position score.

**Do not open P37 solver-v3 / a2 / expanded-lag project merely because lags 1–34 are synthetically learnable.** Such a project requires a separate preregistered decision value/cost comparison and fresh acceptance; the original family remains exploratory. Keep the v2 reference immutable.

## 2. Milestones and completion rubric

| Checkpoint | Owner | Concrete artifact | GO | NO-GO / hold |
|---|---|---|---|---|
| Independent P33 `a1` | Separate builder generates; Claude solves | `audit/p33/acceptance/a1/` commits + CI evaluation | Frozen family and null thresholds pass | STOP P35 O3; report failure; never retune on a1 |
| Independent P38-ext | Separate builder generates; Claude solves | `audit/p38/external/<label>/`, scored report | No unaddressed misleading structured O3 labels | Risk review before any P35 interpretation |
| Critical audit | Different model/person | Reproducible audit closeout of B and relevant pipeline | Assumptions + witnesses independently reproduced | Mark NOT VERIFIED; dependent R106 remains blocked |
| Construction evidence | Claude + independent reviewer | Up to two source→workflow→prediction cards | ≥1 justified distinct construction; blinded discriminating test | NO SOURCE-BACKED CONSTRUCTION; no arbitrary extra families |
| P35 exploratory | Claude, with separate reviewer | Frozen target outputs, primary match, same-search nulls and independent re-encryption | Only after G0–G3 and D-8; report honestly | NO K4 contact until gates; no external submission |

## 3. Practical execution queue (without waiting for another owner prompt)

1. Update `main`, check for new `a1`/P38-ext material, and make a short dependency report; **do not modify freeze hashes or original registrations**.
2. Produce the `a1` readiness checklist and the independent-builder handoff. This is the only step requiring a physically separate seed/data source.
3. Prepare P38-ext scorer/handoff and independent reviewer input. **Do not generate or pre-open its secret truths as Claude**.
4. Independently source-check P31's unresolved chart and worksheet record and prepare ≤2 credible workflow cards; keep the separate historical discovery track active.
5. Prepare distinct-model audit bundles for batch B and P33/P34/P37, without self-promoting them. Track unresolved issues.
6. When `a1` appears, solve it once using exactly frozen code and save answers before reveal; follow the original branch/CI order. When independent P38-ext appears, solve it similarly.
7. If the gates genuinely pass, prepare **one** P35-exploratory preregistration and submit it for different-model review. Under D-8, execute it without requesting new user permission **only after** all current mandatory gates have evidence; otherwise report the precise blocker.
8. After any run, update a **four-column scorecard**: sourced construction evidence; synthetic method identification; false-positive risk and independent review; actual frozen K4 primary X/24. “No K4 data used” must never be equated with a K4 discovery.

## 4. Standard operating constraints

- No clue-derived candidate generator, plaintext injection, crib-based ranking, retrospective best-of-N passing as primary, hidden truth contamination, leaked archive material, changes to frozen evidence, unregistered widening, or K4 retuning after failure.
- Keep computational budgets, per-run retries and CI checks as registered; do not exceed or silently restart. Container reclamation does not authorize changed inputs or extended resources. Partial/incomplete is a legitimate outcome.
- Use existing 4–6-experiment audit cadence and task-focused independent negative tests. Avoid more thousand-family sweeps unless a separately sourced and falsifiable construction hypothesis earns one.
- Push/merge your own completed, validated work under Tyler's standing Git permission; check CI and branch head before merge. Preserve original result files and provenance. Label partial auditor work PARTIAL, not VERIFIED.
- If no independent builder is available, do **not** sit idle or promise a background run; continue the source/grammar/independent-audit work that is immediately executable.

**End state sought:** not a pile of NO HITS, but either (1) a reproduced, genuinely new, historically grounded construction with a validated blind decoder, leading to an admissible K4 test, or (2) a clearly evidenced failure of the nominated mechanism while the construction-discovery program remains open. A convincing full 97-character original ciphertext/key solution always takes priority over secondary negative-coverage statistics.
