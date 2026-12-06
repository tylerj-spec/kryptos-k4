# R133 pre-registration (Claude Code, 6 Dec 2026): the K5 depth attack — an exact check of the reduction, a sealed gate on six never-used books, and a joint K4 + K5 test registered before K5 is available (P26)

**Mode: BLIND.** The solver sees only difference streams computed from two ciphertexts. Published K4 letters are read
only by the target evaluation, after the freeze, as in R59. **Nothing in this round reads K4 until K5 has been
released and authenticated (§6).** The gate is synthetic.

**Approval.**
- **Tyler, 6 Dec 2026:** standing authorization for routine Kryptos research, testing, code changes, pull requests and
  merges, under the established safeguards; "The priority remains finding a reproducible K4 plaintext".
- **F5 (`audit/reviews/F5_SOLVABILITY_REVIEW_20261206.md`), rank 1:** prepare the K5 depth attack (P26).
- **The charter's K5 rule (§12):** "Authenticate its provenance, length and any stated relationship to K4 … Never
  transfer K4 published-letter constraints or clue-conditioned survivors into a K5 blind run; register justified
  joint tests separately". This file is that separate registration. The target (§6) also needs an additive K5
  provenance addendum, and Claude Code tells Tyler before it runs.
- **The 5 Dec 2026 workflow:** no K4 search may depend on S105, S123, R102–R105 or any other unverified solver claim.
  This round depends on none of them.

**Independent review: NONE** (one model). Audit group C7.

**Dependencies.** No earlier result is used as evidence. The round reuses, unchanged:
- R59's solver source `r59/blind/rk_solve.cpp` (sha256 `738a9d55…35edc`) and its registered parameters;
- R59's language model (sha256 pinned in `r59/blind/LM_SHA256`) and word model (`k4kit/data/word_model_orth.tsv`);
- R59's Gutenberg body rule (`r59/corpus/build_corpus.py`, `body_letters`);
- for the target only: the K4 ciphertext (`r39/ic_gate/k4_ciphertext.txt`), the published-letter literal
  (`r73/sealed/reveal_k4.py`, `CLUES`, read by the evaluation only) and `audit/run_bounded_agg.py`.

## Plaintext scorecard
1. **K4 agreement:** nothing is generated until K5 exists. The confirmed position is unchanged: 5/24 known-letter
   agreement, inconclusive significance, and no verified K4 plaintext.
2. **Capability:** measures, on never-used books, whether two 97-letter English texts enciphered with the same key can
   be detected and read without knowing the key.
3. **Coverage:** none now. With K5, H-DEPTH (§1) under 24 tableau conventions for any shared key.

## 1. The hypothesis H-DEPTH and the reduction
**Hypothesis.** K5 (97 letters) was enciphered with the same key letter as K4 at every position, under the same tableau
convention, in place. Both plaintexts are ordinary English. **The key itself is arbitrary:** a hand-made chart, a
one-time key, a running key or a periodic key all qualify, provided it is shared position by position. F5 §2 showed
that K4 alone cannot be read if its key is not derivable. This is the case a second text in depth can still decide.

**Equations.** For plaintext letter p, key letter k, plain alphabet P, cipher alphabet C and key numbering K (each AZ
or KRY = `KRYPTOSABCDEFGHIJLMNQUVWXZ`, ranks taken in them):
- **VIG:** c = C[(P(p) + K(k)) mod 26];
- **VARB:** c = C[(P(p) − K(k)) mod 26];
- **BEAU:** c = C[(K(k) − P(p)) mod 26].

These are R132's **24 conventions**. With d_i = C⁻¹(c4_i) − C⁻¹(c5_i) mod 26:
- **VIG and VARB:** d_i = P(p4_i) − P(p5_i);
- **BEAU:** d_i = P(p5_i) − P(p4_i).

**The key letter and the key numbering K cancel.** Write d as letters X[d_i] with X = P. The pair then becomes one
running-key problem under R59's convention X_VARB (c = X[x(a) − x(b)]). The solver's "plaintext" A and "key" B
satisfy A − B = d, with (A, B) = (p4, p5) under VIG or VARB and (p5, p4) under BEAU. Each pair gives **four solver
inputs**: C ∈ {AZ, KRY} × X ∈ {AZ, KRY}.

**Worked example** (VIG, all alphabets AZ). p4 = T (19), p5 = H (7), key K (10) give c4 = D (3) and c5 = R (17).
Then d = 3 − 17 ≡ 12 = M, and P(T) − P(H) = 19 − 7 = 12. Under BEAU the same letters give c4 = R and c5 = D, so
d = 14 = O = P(H) − P(T).

## 2. Relation to earlier work (equivalence search)
- **L34** (the K5 diagnostic kit) has the depth equations and algebra controls, but no two-text recovery. R133 adds
  recovery, a detection rule, measured power and a registered joint test.
- **L149 (R59)** used the same solver on K4 alone as a running key from an unknown English text: STAT, no signal,
  power about 80%. The depth problem is that problem with p5 in the role of the key. The solver, its model and its
  parameters are reused unchanged; only the inputs differ.
- **L150 (R61)** covers transposition after a running key. Here a shared transposition is not covered (§7).
- **No earlier round** tested a second ciphertext. K5 is not in the repository and is not assumed to be released.
  Its release status was deliberately not searched (research charter).

## 3. Development record (development texts only, before this file; no tuning)
All of this used R59's development texts (*Tom Sawyer* and *The Picture of Dorian Gray*). None of the six gate books
(§5) was read beyond its hash and letter count.
1. **Prototype, 4 pairs, oracle convention** (AZ_VARB on VIG AZ pairs, one-time keys). Pair-correct 59, 81, 81 and
   18 of 97. Solver time was about 35 s per input.
2. **Unigram detection, 1,000 dev pairs.** The difference-distribution log-likelihood and the coincidence count
   (kappa) are too weak at 97 letters:
   - the KL divergence from uniform is 0.02 bits per letter;
   - power is 18% at a 1% false-alarm rate;
   - mean kappa is 6.3 in depth against 3.7 otherwise.
   Detection therefore uses the solver score, as R59 did.
3. **Dry run of the full pipeline: 8 plants, 8 nulls, R59 parameters** (a draft of `r133/sim133.py` that took each
   text source as one string; seed 1339001; wall 695 s).
   - **Plants:** 7/8 scored above every null (null maximum −317.3; plants −254 to −303, one at −310).
   - **Convention (C, X):** identified in 7/8.
   - **Pair-correct:** 96, 89, 86, 76, 69, 66, 49 and 1 of 97.
   - **Agreement** with the plant's p4 at the 24 protocol positions: ≥ 12 in 7/8 plants, at most 3 in the nulls.
   - **Witnesses:** all 64 valid.

## 4. Implementation (source commit, after this file)
- `r133/depth133.py`: primary. Contains the 24 conventions, encipherment, the d stream, the four solver inputs, the
  orientation map and the witness.
- `r133/ref133.py`: reference. Brute force over the 26 key letters per position from the tableau definition,
  independent of depth133's algebra.
- `r133/books133.py`: fetches the six books (`r133/data/BOOKS.json`, pinned here) and checks the raw and letter hashes.
- `r133/run133.py`: runs R59's solver binary, built from the unchanged source with `g++ -O2`. Each input is solved
  under X_VARB alone. Parameters: BEAM 100000, TOPN 2000, LAMBDA 1, POLISH_M 3, POLISH_WORDS 20000. Four processes.
- `r133/sim133.py`: plants, nulls and scoring. `r133/gate133.py`: the gate. `r133/run_target133.py` and
  `r133/evaluate133.py`: the target (§6).

## 5. Gate (sealed, synthetic, never-used books; seed 1330901)
**Books** (`r133/data/BOOKS.json`; none appears anywhere else in the repository; all outside R59's language-model
training text):
- **A** (first text, the K4 role): *The Prisoner of Zenda*; *King Solomon's Mines*;
- **B** (second text, the K5 role): *Ethan Frome*; *Kidnapped*;
- **KEY** (running keys only): *Around the World in 80 Days*; *Up From Slavery*.

**Items: 80 in random order, ids I000–I079.**
- **40 plants.** p4 is a 97-letter window from A and p5 from B, each in one book chosen uniformly. The convention is
  uniform over the 24. The key is one-time uniform, an English window from KEY, or a periodic keyword of 5–12
  random letters, cycling. Both texts are enciphered with the same key.
- **20 permutation nulls**, made like plants, then c5's letters randomly permuted. This is the target's null.
- **20 independent-key nulls**, with the same convention but independent keys, cycling through:
  - two uniform keys;
  - two KEY windows;
  - one KEY window and the same text shifted 1–200 letters;
  - two periodic keywords.

**Runs.** Four inputs per item, 320 solver runs. The item score is the best total over its four inputs, and the top
input is the arg-max. Pair-correct counts positions where {A_i, B_i} = {p4_i, p5_i}. Agreement is the larger of
A's and B's matches with the item's true p4 at the 24 protocol positions: 0-based 21–33 and 63–73, positions only.

**Pass bars, fixed now. GO needs all of them.**

| Bar | Requirement |
|---|---|
| G0 books | all six raw files and letter streams match `r133/data/BOOKS.json` |
| G1 algebra | 24 conventions × 676 ciphertext-letter pairs: depth133's predicted consistent (p4, p5) set equals ref133's brute-force set (0 disagreements); and 24 × 10 random encipherments (seed 1330101): the true pair passes the witness on its true (C, X) input and maps back to (p4, p5) |
| G2 detection | plant score > the maximum over all 40 nulls in ≥ 28/40 plants |
| G3 convention | top input = true (C, P) in ≥ 28/40 plants |
| G4 recovery | pair-correct ≥ 60/97 in ≥ 20/40 plants |
| G5 agreement | ≥ 10/24 in ≥ 24/40 plants, and in ≤ 1/40 nulls |
| G6 witnesses | all 320 outputs re-encrypt to their inputs, and every run used its registered convention |
| G7 null calibration | at most 4 of the 20 independent-key nulls score above the maximum of the 20 permutation nulls (P ≈ 0.024 of failing if the two kinds are exchangeable) |

**NO-GO.** The target may not run under this registration, and nothing is excluded. Record the gate as negative
evidence for the method at 97 letters; any change needs a new registration.

**Freeze.** `GATE.json`, `ITEMS.json` (synthetic truth), the merged solver results, the console and the resource log,
in `holdout/GATE_FROZEN.sha256`. CI recomputes G1 and the whole gate evaluation from the frozen items and results.

## 6. Target: the joint K4 + K5 test (runs only once K5 is released and authenticated)
**Preconditions** (`run_target133.py` refuses otherwise):
- the gate is GO and frozen;
- `r133/k5/K5_PROVENANCE.md` was committed in an earlier commit than any target output. It is an additive addendum
  with:
  - the source and release record;
  - who released it, and when;
  - the sha256 of the release as obtained;
  - any relationship to K4 stated by the releaser;
  - the normalisation used;
- `r133/k5/k5_ciphertext.txt` holds exactly 97 letters A–Z and matches the addendum's hash.

A K5 of any other length or alphabet does not run here; it needs a new registration.

**Input.** c4 is K4 (`r39/ic_gate/k4_ciphertext.txt`, sha256 `2797de14…0f0a5a3`) and c5 is K5. There are **100
nulls**, each pairing K4 with a distinct random permutation of K5's letters (seed 1330070). That gives 101 items and
404 solver runs. No published letter, position or mask reaches the solver.

**Freeze, before evaluation.**
- `k4/AGGREGATES.json` holds, per item, the best total, the top input and the four totals (no texts). It also holds
  the sha256 of the merged solver results.
- `k4/FROZEN.sha256` covers it, the console and the resource log. It is pushed before `evaluate133.py` runs.
- **The solver results themselves (which may contain plaintext) are pushed only if the outcome is NO DEPTH SIGNAL.**
  Otherwise only their hash is public until Tyler decides (stop condition 3).

**Evaluation** (`evaluate133.py`, deterministic):
- s is K4 + K5's best total, and r is the number of nulls with a total ≥ s;
- the agreement of the top output's A or B with the 24 published letters (the larger), counts only;
- descriptive: kappa (the number of positions with c4 = c5) and its permutation p-value from 100,000 permutations
  (seed 1330071). A shared transposition would preserve kappa while defeating the solver.

**Decision (fixed now).**

| Outcome | Condition | Meaning |
|---|---|---|
| **DEPTH SIGNAL** | r = 0 (p ≤ 1/101) **and** agreement ≥ 10/24 | stop condition 3: a possible K4 plaintext. Tyler decides; nothing is published or sent anywhere first |
| **Score anomaly, no letter support** | r = 0, agreement < 10 | STAT; not a candidate; report |
| **NO DEPTH SIGNAL** | r ≥ 1 | evidence against H-DEPTH as tested, with power equal to the gate's detection rate |

In the dry run, plants that were read gave 12–24 of 24, and nulls at most 3.

**A DEPTH SIGNAL is still not a solution.** It also needs:
- coherent English in both raw texts, reported unedited;
- exact re-encryption of K4 and K5 with a recovered key;
- the charter's different-model review;
- Tyler's decision before anything is sent anywhere. No external checker is used.

## 7. What a NO DEPTH SIGNAL would not exclude (QA `not_excluded`)
- a key shared with an offset or a different starting point;
- a transposition applied to either text, unless undone first;
- different conventions for K4 and K5, or alphabets outside AZ and KRY;
- non-English or masked plaintext (R118: Germanic respelling defeats this solver);
- nulls or a length other than 97;
- a key shared only in part.

## 8. Budgets (`audit/run_bounded_agg.py`; one process tree each; zero retries)
| Job | Wall s | CPU s | RAM MB (aggregate; four processes share the memory-mapped model) |
|---|---|---|---|
| Gate | 5,400 | 21,600 | 8,192 |
| Target (only once K5 exists) | 7,200 | 28,800 | 8,192 |
| Evaluation | 300 | 600 | 2,048 |

## 9. Stop conditions
1. G1 disagreements, invalid witnesses, or a gate scorer that CI cannot reproduce.
2. Any change to a bar, seed, book, parameter or the solver after this file is pushed.
3. A DEPTH SIGNAL.
4. Contamination: any published letter, position or mask reaching a solver input, or a K5 of doubtful provenance.
5. Use of any unverified solver result.
6. A budget overrun: the job is INCOMPLETE, never a result.
7. A wrong ledger entry.
