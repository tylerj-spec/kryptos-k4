# P34 design: discriminating predictions for the one K4-relevant P33 family, O3 (Claude Code, 7 Dec 2026)

**Status:** P34-A complete (synthetic). P34-B is registered in §4, and its build, run and scorer are fixed here before
any P34-B data exists.
**Scope:** synthetic only. No K4 ciphertext, published letter, published position or K4 result file was read for
this note.
**Affected ledger IDs:** none.
**Validation:** P34-A is deterministic from the development seed and the pinned development pool (rerun byte for
byte). P34-B's scorer reproduces development set 4's O3 numbers and `evaluate.py`'s Clopper-Pearson bounds.
**Independent review:** NONE (one model). ChatGPT's review of P33 (DESIGN §9.6) should cover this note too.

## 1. Question (strategy review, P34)
Given a nominated construction, what does it do to the ciphertext that the plausible alternatives do not predict?
Can that difference be measured on unseen synthetic ciphertexts at a false-positive rate fixed in advance?

## 2. Why O3 alone
P33's pre-registration (§2) gives the only route from the laboratory to K4: **O3 certified** in the acceptance run.
The other families are ruled out as P35 candidates:
- The documented families D1–D4 are already decided on K4 (P33 DESIGN §2: L03–L05, L166, L01, L47/L48, R76).
- O1 and O2 cannot be recovered exactly at 97 letters and are confusers (P33 DESIGN §9.7).

So P34 nominates O3 and no other family. O3's construction:
- the K1/K2 tableau (alphabet AZ or KRYPTOS);
- a plaintext autokey at lag L, 24–33, with an L-letter primer;
- mode VIG, VARB or BEAU.

That gives 60 cells (10 lags × 2 alphabets × 3 modes).

**Ledger deduplication (from ledger text and committed result summaries only):**

| Row | What it covers for O3 | Status of O3's cells |
|---|---|---|
| L157 (R68) | AZ/KRYPTOS plaintext autokey with no constant, lags ≤ 96, exact crib check on the carved order | Weak: each survivor has only 1–2 checks (K4 38 survivors, shuffle median 46). Not decided |
| L180 (R91) | The archived R68 optimiser at long lags | SOLVER_NO_POWER (fresh recovery 32/240 at lags 13–24). Family OPEN |
| L188 (R99) | One tier alphabet for every rank, any constant, chain criterion | EXCL at lags 1–23 and 34–47. Lags 24–26 and 30–33 have 1–5 links and are feasible at chance level; lags 27–29 have no link |
| L27, L58, L52 | Free cipher alphabet with AZ/KRYPTOS ranks | Feasible settings have only gibberish witnesses. Not identifiable by English at lags ≥ about 25, because the cipher alphabet is free. O3 fixes it |

So O3's 60 cells are open on K4, and P33's solver v2 is the first solver with measured power there. With the true
settings given, the P33 pilot recovered 74/80 exactly at lags 24–33 (PILOT.md §2).

The per-cell survivor lists of earlier K4 rounds were **not** opened for this note. A P35 scope would be all 60
registered cells. It would never be narrowed by published letters or by earlier crib-check survivors, because
published clues may not select blind candidates.

## 3. P34-A: ciphertext-only lag invariants (complete; NO POWER)

**Derivation.** In the tableau's rank space, for every i with i + L < 97:

| Mode | Relation | Prediction at the autokey lag |
|---|---|---|
| VIG | C[i+L] − C[i] = P[i+L] − P[i−L] | Extra coincidences C[i] = C[i+L], whatever the alphabet |
| VARB | C[i] + C[i+L] = P[i+L] − P[i−L] | Extra rank sums C[i] + C[i+L] ≡ 0 (mod 26) in the tableau alphabet |
| BEAU | C[i] + C[i+L] = P[i−L] − P[i+L] | Extra rank sums C[i] + C[i+L] ≡ 0 (mod 26) in the tableau alphabet |

When i < L, a primer letter takes the place of P[i−L]. P[i+L] and P[i−L] are English letters 2L apart, so they are
equal at about English's repeat rate (≈ 0.066, against 1/26 ≈ 0.038). A running key (O1), a random pad (N1) and
random letters (N2) predict no such lag.

**Measurement** (`lagstat_power.py`, result `lagstat_result.json`):
- Build: `builder.py --dev-seed P33_DEV_SEED_P34LAG`, menu 2, development pool (P33 PILOT.md §10).
  - Counts: O3 600, N2 600, N1 200, O1 200, O2 200.
  - challenges.json sha256 `8b73913f…5d0efd8`.
- 30 statistics per ciphertext: lags 24–33 × {coincidence, rank-sum-zero in AZ, rank-sum-zero in KA}.
- z-scores are taken against the 600 N2 ciphertexts.

**Results:**

| O3 subset | n | z at the true cell (median) | Detected with lag, mode and alphabet KNOWN (null 95%) | Scan over 30 cells at null 95% | Scan at null 99% | Largest cell is the true one |
|---|---|---|---|---|---|---|
| all | 600 | 0.82 | 34% | 11% | 3% | 18% |
| VIG/AZ | 100 | 0.82 | 36% | 12% | 4% | 21% |
| VIG/KA | 99 | 0.92 | 38% | 6% | 1% | 21% |
| VARB/AZ | 103 | 0.84 | 31% | 14% | 4% | 17% |
| VARB/KA | 91 | 0.77 | 30% | 10% | 2% | 15% |
| BEAU/AZ | 110 | 0.90 | 36% | 15% | 3% | 16% |
| BEAU/KA | 97 | 0.77 | 33% | 10% | 2% | 18% |

**False positives of the scan:**

| Family | n | Scan at null 95% | Scan at null 99% |
|---|---|---|---|
| N1 | 200 | 6.5% | 2.5% |
| O1 | 200 | 6.5% | 1.0% |
| O2 | 200 | 6.0% | 0.5% |

**Index of coincidence:** median O3 0.0395, O1 0.0397. AUC for O3 against O1 is 0.49. O3's letters are sums of two
English letters, as a running key's are, so first-order statistics cannot separate them.

**Conclusion:** at 97 letters no ciphertext-only lag or frequency statistic separates O3 from the alternatives. The
best case knows the true cell and reaches 34% detection at a 5% false-positive rate. A scan over the cells barely
beats its own false-positive rate.

**Registered consequences:**
1. These statistics will **not** be computed on K4. They have no power, and a K4-only anomaly would be exploratory.
2. For O3, the only discriminating evidence from the ciphertext alone is the frozen P33 solver's decode-and-score
   classifier. P34-B measures it.

## 4. P34-B: solver-based discrimination for O3 (registered here; runs after the P33 rehearsal)
**Feature:** the frozen P33 classifier as it stands:
- solver `p33-solver-v2`, `CAL.json`, c* = 0.50;
- run by `audit/p33/solver/run_frozen.py`, which refuses to run if any protocol file differs.

Nothing in P33 is changed for P34-B, and no P34-B result can change P33's frozen files.

**Text: unseen books.** The three R124 acceptance books, committed in `r124/data/` and pinned by sha256 in R124's
pre-registration §2:

| Book | sha256 |
|---|---|
| *The Scarlet Letter* | 2341afca…ab8e81a14 |
| *The Red Badge of Courage* | aadac535…bf226ed0 |
| *The Wonderful Wizard of Oz* | 18274f31…c2d77af6 |

- Their authors are not among R59's training books, so the order-6 model has not seen them.
- They are not in the P33 development pool used for calibration.
- Their ebook numbers (33, 73, 55) are outside the acceptance pool's range (1000–74999), so P34-B cannot overlap the
  P33 acceptance texts.

**Build:**
- Command: `builder.py --dev-seed P33_DEV_SEED_P34B --menu p33-dev-menu-2`, with the pool a directory holding
  exactly those three files.
- Counts: O3 200; N1, N2, N3, O1, O2 200 each; D1, D2, D3, D4 50 each. Total 1,400.
- The build is deterministic from the seed name and the pool.

**Run:**
1. `run_frozen.py` with `--procs 4`.
2. `evaluate.py --truth`.
3. `o3_discrimination.py --truth`, which gives pooled and per-book rates.
4. `overlap_check.py` against R59's training letters and the P33 development pool. This is the contamination check
   P33 DESIGN §3 requires. Headline rates are reported with and without flagged challenges.

Expected time is about 6.5 hours of wall-clock time on 4 cores at the development median of 67 CPU-s per challenge.
The pool directory was dry-built once under a different seed name (`P33_DEV_SEED_P34B_DRY`, 38 challenges) to check
that the files load. No solver ran on it.

**GO criteria** (fixed in `o3_discrimination.py` before the build). Here, "O3 named" means the solver names O3 with
confidence ≥ c*.

| Gate | Requirement |
|---|---|
| G1 | O3 named on at most 2 of the 1,000 negatives (N1, N2, N3, O1, O2) |
| G2 | At most 1 of those on the 400 English-key confusers (O1, O2) |
| G3 | O3 named on at most 1 of the 200 documented-family ciphertexts (D1–D4) |
| G4 | O3 named on at least 80% of the 200 O3 ciphertexts |
| G5 | Exact recovery (true plaintext or the accepted scheduled spelling) in at least 50% of the G4 identifications |

- One-sided Clopper-Pearson 95% upper bounds are reported for every false-label rate. Two in 1,000 gives 0.63%.
- G1–G5 all holding is **P34 GO for O3**. Any gate failing is **P34 NO GO**: the failure is reported, and P35 is
  not drafted on this solver.

**Interpretation limits:**
- P34-B is development data: a public seed and committed books. It does not replace P33's sealed acceptance run.
  It adds the larger per-family sizes the strategy review asks of P34. Those are 200 per negative family, against
  50 in the acceptance.
- The "separately testable prediction" P34 must supply for K4 is the published 24 letters. They are used only
  after a P35 candidate and its complete key are frozen, as one comparison (strategy review, P35).
- Each of the three books is used for many windows, so challenges are correlated within a book. The rates are
  reported per book as well as pooled.

## 5. Order of work and dependencies
1. P33 rehearsal (step R) finishes and is scored in CI.
2. P34-B runs on the committed design above. The result is added to this directory without editing this file.
3. Tyler builds the P33 acceptance set `a1` on his own computer (BUILDER_STEPS.md). The frozen solver answers it,
   and Tyler reveals the seed.
4. Only when both P33 certifies O3 **and** P34 is GO for O3 may a P35 pre-registration for O3 on K4 be drafted.
   The strategy review's audit sign-off and Tyler's authorisation are still required before any K4 run.
