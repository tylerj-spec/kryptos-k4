# R124 pre-registration (Claude Code, 29 Nov 2026): validation of the portfolio solver S123 on three never-used books, with four masks and a calibrated blind 20-cell arm (P16; synthetic)

**Type: synthetic validation. No K4 input of any kind,** and no published letter, position or clue word.

**Approval.**
- R123 (L211) passed development and registered this round as its next step (R123 §4: "the validation round R124 is
  registered separately").
- Tyler's standing instruction: "Please always go with recommended so you are not waiting on me".

**Independent review: NONE** (one model). R124 joins audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no K4 plaintext is generated. The figure is still R111's 1/24.
2. **Capability:** this round's purpose. It is measured on unseen books, with masks the solvers were not tuned on.
3. **Coverage:** none. Coverage of K4 would need a separate K4 round after a pass.

## 1. What is tested
**S123, frozen in R123** (`r123/RESULT.md`). On each ciphertext and cell it runs two searches:
- **A:** S105 as frozen (`r105/solve105.py`);
- **B:** S120 under QV (`r120/solve120.py`, K3 × R4 = 10 × 6, no polish, `r122/data/QV.npy`).

Each output must reproduce all 97 ciphertext letters by forward encryption (R114's witness). A failed output is never
picked. The pick is the witnessed output with the higher score under R122's D4 table (sha256 a109fdb6…), with ties to
A.

**The comparison is S105 against S123.** S105's result is S123's component A, from the same run, so the comparison is
exactly paired.

## 2. Texts
**Acceptance books.** None of their titles appears anywhere in the repository at registration (R122 Erratum 1), and
their authors are not among R59's 14 training books. Each is pinned by the sha256 of the downloaded GITenberg file:

| Book | GITenberg repo / file | sha256 |
|---|---|---|
| *The Scarlet Letter* (Hawthorne) | `The-Scarlet-Letter_33` / `33.txt` | 2341afcae7b06db1c80549fd700ddf10e8af12ca8e774c4747840a9ab8e81a14 |
| *The Red Badge of Courage* (Crane) | `The-Red-Badge-of-Courage_73` / `73.txt` | aadac535f76335db71afb196055b6f5ffedbd5257a8d2b9a49cbd7b3bf226ed0 |
| *The Wonderful Wizard of Oz* (Baum) | `The-Wonderful-Wizard-of-Oz_55` / `55.txt` | 18274f31ae11aea07ea9b4f707998636c6f75d784c60d7e8fea0b4d5c2d77af6 |

**Preparation.** The files were downloaded, hashed and checked for their Project Gutenberg start and end markers before
this registration. No window was drawn and nothing was solved.
- The body between the markers is tokenized as R118 does (`masks118.tokens`).
- Windows containing a clue word (EASTNORTHEAST, NORTHEAST, BERLIN, CLOCK) in any form are skipped.

**Development text, for calibration only:** R120's development texts (*Tom Sawyer* body; Carter first half), in fresh
windows. A window is rejected if any form shares a 20-letter run with any R120 or R123 plant plaintext.

## 3. Masks (`r124/masks124.py`)
| Mask | Definition | Status |
|---|---|---|
| **U** | Unmasked | Control |
| **G** | R118's Germanic/Dutch-like respelling (`masks118.form(toks, "G")`) | Development mask |
| **H** | R122's library operations {O1, O5, O6, O9, O11, O12, O13} in R122's order: PH → F, C → K, W → V, OO → OE, TH → T, doubled consonant → single, final E dropped (words longer than 3 letters) | **New in-library combination.** It is not one of QV's 25 training subsets, and not G |
| **J** | R122's {O5, O6, O8} (C → K, W → V, Y → J initially, otherwise IJ), then SH → SJ, then final ED → T in words longer than 4 letters | **Out of library:** SH → SJ was held out of QV's training, and ED → T is in no operation |

**Severity check** (disclosed; development text only, no solver run). On 300 *Tom Sawyer* windows, the mean quadgram
log10 score under R120's plain table QP was:
- U: −4.16;
- G: −5.08;
- H: −5.00;
- J: −5.04.

So H and J disturb English letter statistics about as much as G does. H was chosen among three candidate subsets as
the one closest to G.

## 4. Phases
### Phase 0: books (`r124/books124.py`)
- Fetch the three files and check the pinned hashes.
- Store the raw files in `r124/data/` (public domain).

### Phase 1: blind-search calibration on development data (`r124/calib124.py`)
This phase sets the acceptance threshold θ. It is frozen and pushed **before any acceptance book is solved**.

**Items:**
- 12 fresh development plants, seed 1240904, in R120's window rule:
  - plant k is in form U for even k and form G for odd k;
  - it comes from *Tom Sawyer* when ⌊k/2⌋ is even, and from the Carter first half otherwise;
  - cells R111.CELLS[(7k) mod 20] for k = 0–11;
  - random sign pair within the cell's σ, alphabet A, c and primer.
- 12 nulls: 6 uniform random 97-letter strings, and 6 letter shuffles of the first 6 plant ciphertexts.

**Search.** S123 on every one of the 20 R111 cells, with the representative sign pair for each σ, as R111 does.
- Per cell, the score is the D4 score of the picked, witnessed output.
- The item's **T** is the maximum over its cells, and its top cell is the argmax.
- Solver seeds: A 1240905 × 1000 + k, B 1240908 × 1000 + k, each used in turn across the cells.

**Threshold rule.** Let R be the T values of plants whose top-cell output has ≥ 90/97 letters right, and N the T values
of the nulls.
- If |R| ≥ 6 and min R > max N, then **θ = (min R + max N) / 2**.
- Otherwise **CALIBRATION_FAIL**: arm F is not run, and R124 cannot be VALIDATED. Arm C is still run and reported.

### Phase 2: acceptance (`r124/arm_c124.py`, `r124/arm_f124.py`)
**Arm C, conditional (the cell is supplied, as R114 A1 and R123):**
- Per book, 20 windows, one per R111 cell in R111.CELLS order, with seed 1240901.
- Each window is in all four forms, U, G, H and J. The four forms share the window's cipher parameters.
- 3 × 20 × 4 = **240 plants**.
- S123 runs at the plant's own cell, with seeds A 1240902 × 1000 + i and B 1240903 × 1000 + i.

**Arm F, blind (the full 20-cell search, as Phase 1):**
- **12 plants**, with seed 1240906. Plant k = 0–11 is drawn from book ⌊k/4⌋, in form U for even k and G for odd k,
  with cell R111.CELLS[(7k) mod 20] and its own cipher parameters.
- **12 nulls:** 6 uniform random strings, and 6 shuffles of the arm-F plant ciphertexts with even index.
- Solver seeds: A 1240907 × 1000 + k, B 1240909 × 1000 + k.
- Each item is **accepted** if T ≥ θ.

## 5. Bars (fixed now; `r124/evaluate124.py`)
**VALIDATED** if every bar 1–5 holds. In arm C, counts are of plants recovered at ≥ 90/97, and each mask has 60
plants.

| # | Bar |
|---|---|
| 1 | **U:** S123 ≥ 42/60 (70%), and S123 ≥ S105 − 3 |
| 2 | **G:** S123 ≥ max(24/60, S105 + 15) |
| 3 | **H:** S123 ≥ max(18/60, S105 + 10) |
| 4 | **Per book:** S123 ≥ 12/20 under U and ≥ 5/20 under G in **each** of the three books |
| 5 | **Arm F:** Phase 1 did not fail calibration, and all three of the following hold: (a) the top cell is the true cell for ≥ 8 of the 12 plants; (b) **no** null is accepted (0/12 with T ≥ θ); (c) every arm-F plant whose top-cell output has ≥ 90 letters right is accepted |

**Mask J is reported, not barred.** It measures the limit and is expected to fail.

**Reported for every arm and mask** (not barred):
- exact, ≥ 95 and ≥ 90 counts, with exact 95% Clopper–Pearson intervals;
- paired discordance against S105, with an exact two-sided sign test;
- letters right;
- which search was picked;
- the failure class of each miss.

**No bar can be changed after the run.** Each failed bar is reported by name. An INCOMPLETE job is a stop condition.

## 6. Budgets (`audit/run_bounded_agg.py`; 3 workers; zero retries)
| Job | Wall | CPU | RAM |
|---|---|---|---|
| Phase 0 | 600 s | 600 s | 1,024 MiB |
| Phase 1 | 4,500 s | 13,500 s | 3,072 MiB |
| Arm C | 3,600 s | 10,800 s | 3,072 MiB |
| Arm F | 4,500 s | 13,500 s | 3,072 MiB |

The estimates are about 2,300 s wall each for Phase 1 and arm F, and about 1,200 s for arm C.

## 7. What follows
**VALIDATED** supports a blind K4 run of S123 in its tested scope:
- B in {AZ, KRY}, L 1–5, F = A;
- English or English respelled by library-type operations.

That run would be a **separate registration** (R125), which would:
- retain null plaintexts;
- freeze its output before the 24 published letters are compared;
- compare that agreement with a chance baseline calibrated on null ciphertexts.

**Any failed bar** keeps S105 as the validated solver, and R111's NO_SIGNAL stays solver-limited, with R118's
qualifier.

## 8. Order
1. This file and the manifests, pushed alone.
2. Source and SOURCE.sha256.
3. Phase 0, then Phase 1, frozen and pushed.
4. Arm C and arm F, frozen.
5. The evaluation and the result.
