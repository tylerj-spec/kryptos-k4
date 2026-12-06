# R131 pre-registration (Claude Code, 5 Dec 2026): AMSCO transposition with a periodic substitution in fixed alphabets. An exact crib check on K4 that depends on no solver result (P22; F4 rank 2)

**Mode: CRIB_ASSISTED, EXACT.** The round outputs verdicts and counts. It details only passing settings at decided
periods, if any arise. Nothing here feeds a blind search.

**Approval.**
- **Tyler, 5 Dec 2026:** "Move forward all next experiments & do all recommended options".
- **The plan:** F4 rank 2 (`audit/reviews/F4_HISTORICAL_DEVICES_CATALOGUE_20261205.md`), queued as P22.
- **The 5 Dec 2026 workflow:** no K4 search may depend on S105, S123, R102–R105 or any other unverified solver claim.
  This round depends on none of them.

**Independent review: NONE** (one model). Audit group C7.

**Dependencies.** None on any earlier experiment's result. The round uses three infrastructure files only:
- the K4 ciphertext (`r39/ic_gate/k4_ciphertext.txt`);
- the published-letter literal (`r73/sealed/reveal_k4.py`, `CLUES`);
- `audit/run_bounded_agg.py`.

## Plaintext scorecard
1. **K4 agreement:** no plaintext is generated unless a setting passes at a decided period. The confirmed position is
   unchanged: 5/24 known-letter agreement, inconclusive significance, and no verified K4 plaintext.
2. **Capability:** this is not a solver round.
3. **Coverage:** one classical transposition family combined with periodic substitution (§1).

## 1. The hypothesis
### The AMSCO transposition
- **Grid.** Width w, from 2 to 9 columns. Plaintext fills cells row by row, left to right.
- **Cell sizes.** Cells hold alternately 1 and 2 letters along a row. The first cell of row 0 holds s0 letters, s0 = 1 or
  2. Two rules for how later rows start are included:
  - **alternate:** row r starts with s0 if r is even, and with 3 − s0 if r is odd;
  - **same:** every row starts with s0.

  Alternating cell sizes straight through the whole grid is the same as "same" for even widths and "alternate" for odd
  widths, so it is covered.
- **The last cell.** It may be partial. Cells after the last letter are empty.
- **Reading.** Columns are read in the order σ (every one of the w! orders), each column top to bottom, each cell's
  letters in order. This gives a list `order` with `ct[j] = pt[order[j]]`. That is the **forward** direction.
- **Inverse direction.** The transposition applied the other way: `ct[order[i]] = pt[i]`.
- **Source.** No primary description of AMSCO was reachable from the allowed hosts. The definition follows the American
  Cryptogram Association's description as commonly given. Both row-start rules and both directions are included, so
  descriptions that differ only in these details are covered.

**The settings.** Their canonical order is: width, then s0, then row-start rule (alternate, same), then direction
(forward, inverse), then σ in lexicographic order. There are **3,272,896** settings, giving **1,813,348** distinct
placements of the 24 published positions (21–33 and 63–73, counted from 0).

### The periodic substitution
- **Period:** p = 1–26.
- **Key value** at a key position:
  - Vigenère: k = C(c) − P(p);
  - Beaufort: k = C(c) + P(p);

  both mod 26, where C(x) and P(x) are a letter's rank in the cipher and plain alphabets.
- **Alphabets:** (P, C) is any pair from AZ (the standard alphabet) and KRY (`KRYPTOSABCDEFGHIJLMNQUVWXZ`). That gives
  **8 variants**: two rules × four alphabet pairs.
- **Variant Beaufort** (k = P(p) − C(c)) is the negative of Vigenère, so it passes or fails exactly when Vigenère does.
  It is covered.
- **The key letters themselves are free:** any key of period p.

### The two orders
- **TS** (transpose, then substitute): c = Sub(T(p)). The key position of published letter i is its ciphertext
  position.
- **ST** (substitute, then transpose): c = T(Sub(p)). The key position is the plaintext position i.

### The check
A combination (setting, order, variant, p) **passes** if, for every pair of published letters whose key positions are
congruent mod p, the two letters imply the same key value. The check is exact; nothing is scored.

## 2. What a verdict covers, and what it does not
**Covered:** the settings, variants, orders and periods above, with the 24 published letters taken as correct and at
their published positions.

**Not covered:**
- other transpositions (columnar, route and rail-fence families are in L47, L48 and L161);
- AMSCO with 10 or more columns;
- non-periodic or progressive keys, and other alphabets;
- extra layers, and nulls;
- masks that move or merge clue letters (F1's masking scope);
- **one or more wrong published letters** (there is no DROP arm here).

## 3. Power (registered before any K4 contact)
**The table.** `r131/data/POWER_TABLE.json` is made by `r131/power131.py` from the layouts and the 24 positions alone.
It reads no K4 file and no published letter. It gives, for each order and period, the expected number of passing
settings × variants under independent uniform ciphertext letters:
- E = 8 × Σ over settings of 26^−(24 − r), where r is the number of distinct key-position residues mod p;
- E is exact per setting and variant;
- by Markov's inequality, the chance of any false pass in a cell is at most E.

**Decided and undecided cells.**
- **Decided cells:** E ≤ 0.01. That is TS at periods 1–18, and ST at periods 1–23.
- **Undecided cells:** TS at 19–26 (E from 0.06 to 9.1 × 10⁴), and ST at 24–26 (E from 2.2 to 1.0 × 10⁶). These get
  counts only.
- **Over all decided cells together,** the expected number of false passes is 0.012.

**The placements hash.** The placements of the 24 positions, in canonical order, hash to sha256
`8a785302fe0edfe81d340921492c1069849af3c09b8ecc8c35ce8bd8b88e7238`.

## 4. Implementations
- **Primary, `r131/amsco131.py`.**
  - It places the positions by column offsets, vectorised over σ.
  - It checks distinct placements with a pairwise rule: a pair whose implied keys differ kills every period that
    divides the pair's distance between key positions.
- **Reference, `r131/ref131.py`.**
  - It enciphers each setting in full, by filling the cells and reading the columns.
  - Per period, it builds a map from residue to key value.
- **Third placement implementation:** `power131.py`, by plain loops (§3).

## 5. Gate (synthetic only)
The gate reads no K4 file and no published letter. Its crib letters are random letters at the protocol positions. Seed
1310901.

| Check | Requirement |
|---|---|
| **G0 AMSCO** | (a) On 2,000 random settings, the reference's transposition is a permutation, and decrypting undoes it. (b) The primary's placements for all 3,272,896 settings hash to the registered value. (c) The reference's placements equal the primary's for every setting of widths 2–6 and for 20,000 random wider settings |
| **G1 plants** | 400 plants: 200 TS and 200 ST, each with a random setting, variant, period 1–26, key and plaintext. In each, the true (setting, variant, period) passes in the primary, checked in a batch of 1,000 placements that contains it. Requires 400/400 |
| **G2 implementations** | Primary and reference give identical pass sets for every order, variant and period on: (a) every setting of widths 2–6 (6,976) for 30 inputs: 10 random, 10 TS plants and 10 ST plants, all of width ≤ 6; (b) 2,000 random settings of widths 7–9, plus the true settings, for 10 random inputs and 10 plants of width 7–9. Requires 0 disagreements |
| **G3 power table** | Recomputed from the primary's placements, it equals the registered table, every E to 6 significant digits |
| **G4 random inputs** (descriptive) | Full primary scans of 3 random inputs. Pass counts per order and period, beside the table, and the time per scan |

**Verdict.** GO if G0–G3 pass. Any disagreement is stop condition 1.

## 6. Target (once, only after the gate's GO and freeze are committed and pushed)
**Inputs.** K4, with the 24 published letters read from the `CLUES` literal.

**What runs.**
1. A full primary scan of K4.
2. A matched null: 20 shuffles of K4's letters, seed 1310400, each fully scanned by the primary.
3. A reference re-check of K4 on:
   - every setting of widths 2–6;
   - a fixed random sample of 2,000 wider settings, seed 1310500;
   - every K4 pass in a decided cell.

**Output.**
- **Per order, variant and period:** pass counts, both as settings and as distinct placements.
- **For each pass in a decided cell:** the setting, the key residues it forces, and the partial decryption those
  residues force.
- **Undecided cells:** counts only.
- **The null:** counts per shuffle, order and period.

## 7. Evaluation (deterministic; reads only the frozen output and the frozen gate)
**Per order and period.**
- **Decided cell:**
  - **EXCLUDED** if no variant passes;
  - otherwise **SURVIVORS**: stop condition 3. Report it for independent review and submit nothing.
- **Undecided cell:** the K4 count, E, and the shuffles' median and maximum. There is no verdict and no flag.

**Overall.**
- **EXCLUDED for all decided cells** if no decided cell has a pass.
- **NO_VERDICT** if the primary and the reference disagree anywhere on K4 (stop condition 1).

## 8. Budgets (`audit/run_bounded_agg.py`; one process per job; zero retries)
| Job | Wall | CPU | Memory |
|---|---|---|---|
| Gate | 1,800 s | 3,600 s | 2,048 MiB |
| Target | 3,600 s | 3,600 s | 2,048 MiB |
| Evaluation | 600 s | 600 s | 2,048 MiB |
| **Total** | **6,000 s** | **7,800 s** | |

## 9. Disclosure
Before this registration, I prototyped the placements and the check on synthetic data only:
- the power table, which depends on no K4 letter;
- the time per scan, about 62 s;
- a random-input scan.

No K4 file or published letter was read.
