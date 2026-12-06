# Construction-first strategy reset after R135 — 6 December 2026

Affected ledger IDs: none. This is a strategy and dependency review, not a ledger promotion, cryptanalytic experiment, or K4 plaintext submission.

Validation:
- Reconciled the merged R130–R135 experiment reports, R72's worksheet-based reconstruction of K3, F1/F4/F5 catalogues, the rolling queue, and the live plaintext scorecard. R135 was merged in PR #158 before this review.
- Reviewed the historical distinction between Ed Scheidt's reported statistics-masking description and Sanborn's descriptions of adapting techniques and conducting physical/visual coding work. Neither establishes a specific K4 mechanism.
- Separately labeled K4 plaintext recovery, synthetic solver capability, exact finite-family exclusions, construction evidence, and independent-audit status. The quoted counts below come from the builder's committed reports and are **not** independent substantive audits of the new equations.
- The proposed experiments have not been run. All numeric thresholds below are **proposed preregistration targets**, to be frozen before synthetic evaluation. No known K4 plaintext letter, position or post-freeze candidate outcome may influence the creation, selection or tuning of future blind generators. This review must not enter a blind-solver input bundle.

Independent review: PARTIAL (ChatGPT reviewed source scope, dependency status and experimental design. No independent exact replay or scientific promotion of R130–R135 is claimed).

## 1. Strategic verdict: coverage increased, method identification did not

**Latest K4 recovery:** R127's fixed winner agreed with 5/24 published positions. R129's 300 matched shuffle nulls yielded 5 at or above that agreement; registered p = 6/301 = 0.020, **INCONCLUSIVE**. Its language score was unremarkable and best-over-20 comparison p ≈ 0.27. There is no verified plaintext and no credible increase in recovered K4 content.

**Recent exact rounds (R130–R132, R134–R135):** They eliminate narrowly defined constructions under fixed choices of disks, alphabets, text windows, error rules and layer orders. R131 covered 3,272,896 AMSCO settings with fixed alphabet periodic substitutions; R132 and R134 eliminated windows from 690 named documents in fixed tableaux; R135 added one unknown alphabet on those documents. These are meaningful *scoped exclusions*, not positive evidence that the actual method is an arbitrary pad, an unlisted running text or a two-layer visual chart. The size of the enumerated space is not the fraction of all historically plausible constructions excluded.

**Recent capability advance:** R133 developed and gated a shared-keystream, two-ciphertext difference attack: 38/40 synthetic pairs detected; 34/40 reached its ≥10/24 protocol-letter diagnostic with 0/40 nulls. It depends on K5 being released and sharing a position-aligned key and compatible tableau, neither of which is established. P27 found K5 not released on Paradigm's official pages as of 6 December 2026. Do not treat R133's synthetic pass as evidence that K4 and K5 actually share a key. P28's sealed method verifier is infrastructure, not an identified construction.

**Historical construction evidence:** R72 independently reconstructed K3 exactly from documented 42×8 and 14×24 worksheet rotations and distinguished K3's 336+separator+K4 97 = 434 letters on the 14×31 sheet as a plausible transcription/output layout. These are grounded examples of *how Sanborn actually worked*. That is more construction-specific information than an arbitrary expansion of the family-search catalogue. It does **not** establish any K4 rotation. K4's 97 letters cannot form a nontrivial complete rectangle without padding; speculative 98-cell grilles are not documented K4 operations.

**Masking:** Scheidt's statement about hiding English statistics does not prove phonetic Dutch/German respelling; a pre-encoding layer, output masking, a customized tableau or a physical arrangement may all suppress simple language statistics. F1/R118/R120–R124 establish weaknesses and some robustness in particular decoders, not that K4 used a spelling mask.

**No inference from exclusion volume:** F5's odds estimates, including "≈1% or less per next family" and a hand-chart/unknown-pad prior, are explicitly subjective. Do not convert them into posterior probabilities or declare an information-theoretic impossibility without first establishing a genuinely arbitrary key.

## 2. Recommended change in allocation

For the next capped batch, allocate research effort *by decision value*, not number of settings enumerated:

- **50%: independently grounded construction discovery.** Reconstruct human workflows, documentation, constraints, reversible operations, and which mechanism predictions differ.
- **30%: synthetic unknown-method identification and blind recovery.** Prove the proposed pipeline can identify *which method* generated fresh ciphertext, not merely recover when its family/key schedule is supplied.
- **20%: independent audit and source/runner integrity.** Start with R102–R105 and the complete S123 chain; maintain existing review dependencies. The backlog must not grow without closeout.

These are planning allocations, not compute-budget authority. Broad new negative-only K4 sweeps should stop **unless** tied to a newly sourced, historically defensible mechanism or a specific, independently derived prediction that resolves a live construction dispute.

## 3. Construction program: six tasks with bounded deliverables

### P31 — Sanborn/Scheidt construction evidence atlas (desk research, no K4 solver)
- **Question:** What sequence of human operations is actually documented, and what operations are only analogies?
- **Inputs:** verified pre- and post-1990 public interviews and non-secret sculpture/worksheet photos; R72's K1–K3 evidence, handwriting/layout notes and historical cipher sources. No archive material containing the unreleased K4 answer or key. Quarantine disputed sources; log exact access and disclosure risks.
- **Output:** evidence table with citation, date, direct quote/page, operation, mechanical constraints, whether it occurred on K1/K2/K3, and confidence tier **DIRECT / INFERRED / SPECULATIVE**. A flow diagram from writing text → preprocessing → key or chart creation → symbolic encryption → arrangement/transcription → carving.
- **Adversarial review:** have a second reviewer attempt to falsify every claimed K4 implication. Do not infer K4 operations simply because they appear in K3.
- **GO criterion:** at least two genuinely sourced construction families with fully specified reversible procedure and distinct, testable predictions. If none, report that absence rather than inventing a K4 source.

### P32 — Reversible hand-workflow grammar and novelty/equivalence audit (synthetic only)
- **Question:** Can a period-plausible finite grammar express interesting *new* layered constructions without arbitrary 97-character secret material?
- **Operations:** handwritten chart/tableau (with explicit key derivation), transposition on a documented or explicitly hypothetical sheet (with padding/blank position recorded), reversing orientation, periodic/nonperiodic *deterministically derived* shifts, optional reversible length-preserving input normalization, and text extraction/copying. Every stage has its inverse and source/period plausibility tag.
- **Controls:** exhaustive toy cases, manual 20–30-character worked examples, complete 97-character round trips, per-stage fingerprints and independent implementation. Require a grammar-description-length limit so the method cannot merely memorize each ciphertext.
- **Deduplicate** by executable mapping against L01–L223, especially R72/L161, route+Slidefair (R119/R128), existing clock/rotor work, P24's grille, and R130/R131.
- **GO criterion:** a shortlist of ≤3 distinct families with a real source or strong construction rationale, nontrivial synthetic distinguishability, and no previously tested equivalent. No K4 key guesses.

### P33 — UNKNOWN-method laboratory (synthetic, blinded)
- **Question:** Can a solver determine which hand-workflow family generated a 97-letter ciphertext *without being told the family*?
- **Challenge design:** independent BUILDER produces ≥200 fresh 97-letter examples across multiple construction families, plain English, two orthography masks, negative/confuser families, decoys, and arbitrary-key ABSTAIN controls. Preserve hidden truth and fresh-source provenance, with no text overlap with development/training. Separate creation from solver and evaluator.
- **Metrics:** family top-1 and top-k identification, calibration/abstention, key/parameter identification, ≥90/97, ≥95/97 and exact 97/97 recovery, and independently recomputed full encryption witnesses. Measure per family and style, not only pooled totals.
- **Proposed high bar for full K4 search:** ≥80% top-1 *correct family* on unseen recoverable constructions, ≥50% exact 97/97 within correctly identified families, and ≤1 confidently false family classification among ≥200 negative/confuser examples. These are **proposed** thresholds, not past results; an alternative can be registered only before any acceptance cases run.
- **Otherwise:** return SOLVER_NO_POWER or NOT_IDENTIFIABLE; no inference about K4.

### P34 — Discriminating predictions from source-backed families (ciphertext-only)
- **Question:** Given a nominated source-backed construction, what happens to ciphertext statistics that *other plausible methods do not predict*?
- **Approach:** derive exact invariants where possible and a fixed feature vector otherwise; measure over ≥200 unseen synthetic ciphertexts per family and negative family under matched output length and alphabet distribution. Control selection across **the entire proposed set of features and families**.
- **K4 contact only after** syntax, thresholds, family menu, null distributions, attempt budget and analysis code are frozen; use the original ciphertext only; use no published K4 plaintext words, positions, masks, or post-freeze match counts. Report competing class likelihoods and calibrated false-positive rates, with explicit historical K4 feature-selection history. A K4-only statistical anomaly is exploratory, not proof.
- **GO:** one mechanism materially discriminates from relevant alternatives at a prespecified false discovery/false positive standard and yields a separately testable prediction. A p-value from fresh shuffles of the *same historically selected feature* is not independent confirmation.

### P35 — One fully blind K4 attempt, conditional on P31–P34
- **Entry:** a historically grounded construction; identifiability and end-to-end solver gate passed on unseen truth; independent breaker and auditor signed off; all key/witness fields retained.
- **Execution:** new preregistration, fixed model and search, complete same-search matched controls, freeze/push all outputs and complete keys first, then independent post-freeze comparison of the **one chosen** K4 candidate with the 24 published positions. No adaptive changes or cherry-picking after viewing matches.
- **Success reporting:** full re-encryption, all 97 raw characters and coherence, primary X/24, matched nulls, number of attempts/previous exposure, and independent replication. A retrospective best-X/24 does not substitute for the primary. **Never** feed post-freeze clue results into next hypothesis choice.

### P36 — Preserve independent contingent routes (low active spend)
- **K5:** retain R133's registered hypothesis and P27 official-release provenance procedure; do not claim shared key before seeing evidence. K5 may never be released or may use a different key. The synthetic gate's 22/40 at ≥60/97 pair-correct means partial recovery, not a 97/97 decoder.
- **External method verification:** P28 is ready to distinguish a reproducible key/method from a plaintext-only lookup. A method derived from leaked solution material is a different achievement and must be labeled separately; original independent cryptanalysis remains the goal.
- **Arbitrary pad/secret chart:** no justified blind uniqueness claim from 97 letters alone. The practical response is independent period documentation, a source-derived rule, or another ciphertext—**not** larger blind brute force.
- **P24 turning grille:** remain parked unless a source-backed construction rationale and a measured faster synthetic enumerator make it tractable. Historical plausibility alone is insufficient.

## 4. Audit and decision controls

1. **Batch-B audit is critical path:** independently review R102–R105 at mathematical/specification level, not just reread output counts. R106 remains blocked.
2. **C4–C6 substantive audit:** replay the S123 chain, registration changes after R125/R126 failures, witness retention, corpus independence, true 97/97 and wrong-family abstention. Scoped arithmetic recount is not enough to certify the family.
3. **C7 current builder-only exclusions:** independently audit one representative exact kernel in detail (R131 or R135), including direction convention, off-by-one, cipher alphabet definition, expected chance model, edge cases, and mixed or free alphabet limitations. The next negative family should not pile up before one substantive kernel review.
4. **No unbounded chained work:** a batch of 4–6 *independent* jobs may proceed between audits; any downstream dependent K4 test waits for its parent to be independently accepted. The 5 Dec stop on dependent S105/S123 K4 searches still binds.
5. **Construction evidence metric:** add four distinct columns to future status summaries: (a) documented physical/hand operation on K1–K3, (b) uniquely predicted ciphertext behaviour, (c) blind synthetic method identification and exact recovery, (d) actual K4 preselected X/24. An exclusion may improve coverage without increasing (a)–(d).
6. **Stop rule:** if no family from P31–P34 passes a discriminating synthetic test, do *not* invent a new 97-position chart just to force compatibility. Return a scientific NO_POWER / NO_IDENTIFIABLE result and concentrate on independent evidence or new ciphertexts.

## 5. Priority 25-meter milestone and next handoff

**Immediate milestone:** identify **one concrete, reversible, historically defensible K4-construction candidate with a preregistered *ciphertext-only* prediction distinguishing it from specified rival methods**, and show on fresh synthetic ciphertexts that we can identify that method without being told it. This is *not* yet a K4 plaintext, but it is measurable construction progress.

**Assignments:** Claude Code may begin P31, P32 and the independent challenge-generation design of P33 under standing research authorization. ChatGPT focuses on reviewing the historical inferences and the missing R102–R105 dependency. No dependent K4 search until the synthetic laboratory and scientific audit standards are met. Deduplicate new work against the full ledger first.

**Standing safety:** original K4 ciphertext only into blind searches; published K4 plaintext/positions only after completely frozen candidate generation; type B crib-assisted exact exclusions do not create candidates; do not read unreleased archive answer; no external submissions without Tyler; no claimed background work unless an actual scheduler is running.
