# R141 preregistration: three early exclusions re-derived, with one carving slip allowed (type B; crib-assisted, counts only)

Registered 20 Dec 2026 by Claude (Opus 5.5) for Tyler McGovern, under his 20 Dec instruction "Do both & keep running
items until we solve k4". Charter Phase 3 (error tolerance), first re-check recommended in `audit/ERROR_TOLERANCE_MAP.md`.
Affected ledger IDs: none until the result; then one new row that cites L13, L14 and L17 without editing them.
Independent review: NONE before the run (same model); a different model or a person reviews before any promotion.

## 1. Why
L13 (progressive key), L14 (any decimal key stream, the Gromark family) and L17 (ciphertext autokey) are early EXCL rows
whose source code is not in the repository (`audit/historical/SOURCE_MAP.md`: NOT FOUND). None was tested against a
carving slip between the two published runs. K2 needed a carving correction, and Sanborn has said K4 contains errors.
R141 re-derives each family from a written definition with new code and checks it under no error (E0), one wrong
published letter (DROP), and one or two dropped or inserted ciphertext letters between the runs.

## 2. Families (in place, 97 letters, 0-based positions; published runs at 21–33 and 63–73)
Alphabets: AZ, KRYPTOS, PALIMPSEST and ABSCISSA as keyed in R40 (`KRYPTOSABCDEFGHIJLMNQUVWXZ`,
`PALIMSETBCDFGHJKNOQRUVWXYZ`, `ABSCIDEFGHJKLMNOPQRTUVWXYZ`). Ranks: P(x) = index of x in PA, Q(x) = index in CA.
Operations: VIG Q(c) = P(p) + k; VARB Q(c) = P(p) − k; BEAU Q(c) = k − P(p) (mod 26).

| Family | Key | Unknowns | Settings |
|---|---|---|---|
| **F13 progressive keyword** | k_i = K[(i+r) mod m] + s·⌊(i+r)/m⌋ | keyword K | PA, CA each of 4 (16 pairs) × 3 ops × m 1–26 × phase r 0..m−1 × step s 1–25: 421,200 |
| **F14 any decimal stream** | k_i ∈ {0,…,9}, free at every position (contains every Gromark and chain-addition key) | CA any of 26!, all k_i | PA of 4 × 3 ops: 12 |
| **F17 ciphertext autokey** | k_i = rank of c_{i−L}; for i < L a free seed | CA any of 26!, seed | PA of 4 × 3 ops × lag L 1–96 × key rank (a) Q, the free cipher rank, or (b) P: 2,304 |

## 3. Error modes (each is exactly one error event)
The slip is modelled on the original enciphered text c′ and the carved text c (K4). "Between the runs" means at an
original position from 34 to 63.

| Mode | Meaning | Applies to |
|---|---|---|
| E0 | No error | all |
| DROP | Any one of the 24 published letters set aside (24 variants) | all |
| X−1 / X+1 | One original letter dropped from / one extra letter inserted into the carving between the runs. Published positions are original positions, so run B's carved cipher letters sit one place earlier / later | all |
| X−2 / X+2 | Two such slips of the same kind between the runs | F13, F14 |
| Y−1 / Y+1 | Published positions are carved positions, and the key index for run B is one behind / ahead | F13 |
| SLIP(e) | As X±1 at each exact slip position e (34–63), with the autokey's key letters re-derived from c′; a key letter that is the lost letter is free | F17 |

For F13 and F14 the exact slip position does not matter beyond lying between the runs; for F17 it does.

## 4. Exact checks
- **F13:** the implied key at every published position is known for a given alphabet pair and operation (VIG
  k = Q(c) − P(p); VARB k = P(p) − Q(c); BEAU k = Q(c) + P(p)). A setting is feasible iff, in every residue class mod m, k_i − s·⌊(i+r)/m⌋ is constant.
- **F14:** for each cipher letter x, the published positions where it occurs restrict Q(x) to an intersection of
  ten-value windows (VIG P(p) + {0..9}; VARB P(p) − {0..9}; BEAU {0..9} − P(p)). A setting is feasible iff the
  cipher letters can take distinct values in their windows (bipartite matching).
- **F17 (a):** each published position i ≥ L gives one bijective equation between Q(c_i) and Q(c_{i−L}):
  VIG Q(c_i) − Q(c_{i−L}) = P(p_i); VARB Q(c_i) + Q(c_{i−L}) = P(p_i); BEAU Q(c_{i−L}) − Q(c_i) = P(p_i). An exact
  depth-first search branches over the 26 values of one letter per connected component, propagates the equations,
  and requires distinct cipher letters to get distinct values. A setting that reaches 10^6 search nodes is UNKNOWN,
  which is never counted as excluded.
- **F17 (b):** each published position i ≥ L fixes Q(c_i): VIG P(p_i) + P(c_{i−L}); VARB P(p_i) − P(c_{i−L}); BEAU
  P(c_{i−L}) − P(p_i). Feasible iff consistent and injective.

Each check reports feasible / infeasible. No plaintext and no key letters are written.

## 5. Gate (synthetic, before any K4 contact; frozen with its result)
- **G1, planted recovery.** 300 plants per family: R40-style reference messages with the two published words at the
  published positions, a random setting, and, for 200 of them, one random slip of a random mode. The checker must
  call the true setting feasible in its true mode in 300/300.
- **G2, second implementation.** An independent brute-force checker for each family (forward encryption from a
  solved key for F13; backtracking assignment for F14 and F17) must agree with the main checker on every setting of
  60 random ciphertexts and the 300 plants.
- **G3, chance rate.** 200 uniform random 97-letter ciphertexts: feasible counts per family and mode, recorded before
  K4 is read.

GO needs G1 300/300 per family, G2 zero disagreements and G3 recorded. Otherwise NO-GO and no K4 run.

## 6. Target (only after GO and Tyler's approval of the readiness summary)
K4 (`r39/ic_gate/k4_ciphertext.txt`) and 200 letter-preserving shuffles of it (seed 141200), every family and mode,
with the published letters loaded from `r42/sealed/reveal.py` `CLUES`. Output: feasible-setting counts only.

## 7. Decision rules (per family and mode)
- **K4 has 0 feasible settings:** EXCLUDED in that mode. A family excluded in E0, DROP and every slip mode gains the
  tolerance tag E1-crib + E1-shift (+ E1-indel for F17).
- **K4 has feasible settings and its count exceeds every shuffle's** (or the shuffles' 99th percentile when 200 do
  not separate): **LEAD**, stop condition 3. Counts only are reported to Tyler. A blind round would be the only route
  to text.
- **Otherwise:** CHANCE-LEVEL, reported as WEAK in that mode.

The E0 results are also compared with L13, L14 and L17. A disagreement is reported as a finding about those rows; the
old rows are not edited.

## 8. Budget
One `audit/run_bounded_agg.py` invocation each for the gate and the target. Gate cap 3,600 s wall, 7,200 CPU-s,
2,048 MiB. Target cap 3,600 s wall, 7,200 CPU-s, 2,048 MiB. Zero retries.
