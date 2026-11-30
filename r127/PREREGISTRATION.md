# R127 pre-registration (Claude Code, 30 Nov 2026): blind K4 run of S123, with a gate whose bars are set from S123's measured blind record (detection and recovery) (P19)

**Mode: BLIND.** The solver gets only the 97-letter K4 ciphertext (hash-checked) and the frozen S123. No published
plaintext letter, position, phrase or mask enters the search, scoring or selection.
- R121's crib-selected FEASIBLE vectors are not used (R121 Erratum 1).
- The clue check runs only after the outputs and the evaluation are frozen and pushed (§6).

**Approval:** Tyler, 30 Nov 2026, "Do all of them". He was answering R126's three options (`r126/RESULT.md`):
1. a detection gate;
2. a recovery bar at a stated pass probability;
3. keeping the line closed and spending the effort elsewhere.

**How the answer is applied:**
- This gate requires **both** option 1 and option 2.
- The "spend the effort elsewhere" part of option 3 is done as a separate registration, P12 (another family). It is
  not part of this round.
- No external submission of any kind is made.

**Why a third gate.**
- R125 (2/2) and R126 (6/8) both tested full recovery. At S123's pooled blind rate of 71%, their pass probabilities
  were about 0.50 and 0.57. That was a design error, disclosed in L213 and L214.
- K4 was not read in either round.
- This gate's bars are set from S123's pooled blind record, and the pass probabilities are stated in advance (§3).

**Pre-commitment.** If this gate is NO-GO, the S123 line on K4 **ends** for this phase of the project. No fourth gate
is designed.

**Dependency.** As in R111, R125 and R126: K4 conclusions stay provisional until batch B (R105) is audited.

**Independent review: NONE** (one model). Audit group C5.

## Plaintext scorecard
1. **K4 agreement:** this round's primary output (§6). Until then, the figure is still R111's 1/24.
2. **Capability:** S123 as validated in R124. The gate adds 8 blind development plants.
3. **Coverage:** a blind search of R111's family, including respelled plaintext of R124's types. A miss is NO_SIGNAL, not
   an exclusion.

## 1. Model and solver (R125 §1, unchanged)
- **The family:** B⁻¹(C_i) = s1·A⁻¹(P_i) + s2·A⁻¹(P_{i−L}) + c, with A free, B ∈ {AZ, KRY} and L 1–5. With one
  representative sign pair per σ, that gives 20 cells.
- **The solver:** S123 (`r124/s123.py`, unchanged).
- **The statistic:** T = the best picked D4 score over the cells.
- **The threshold:** θ = **−434.9493** (R124).

## 2. What R127 can and cannot show
This is as R126 §2, including the known blind spot: genuine English can score below θ, so T(K4) is also reported
against the nulls alone.

## 3. Sealed gate (`r127/gate127.py`; before any K4 input)
**Checks:** the hashes of every S123 component, the D4 table and θ.

**Plants: 8 fresh development plants**, seed 1270901:
- plant k is in form U for even k and form G for odd k;
- it is drawn from *Tom Sawyer* when ⌊k/2⌋ is even, and from the Carter first half otherwise;
- its cell is R111.CELLS[(7k + 5) mod 20];
- it has its own sign pair, A, c and primer;
- it is fresh against every R120, R123, R124-calibration, R125-gate and R126-gate plant (20-letter rule).

**Nulls: 4.** Two uniform random strings, and two letter-shuffles of plants 0 and 1.

**Search.** S123's full 20-cell search on every item, with seeds A 1270902 × 1000 + k and B 1270903 × 1000 + k.

**Definitions:**
- a plant is **detected** if its top cell is the true cell and T ≥ θ;
- it is **recovered** if it is detected and its picked output has ≥ 90/97 letters right.

**GO requires all four:**

| Bar | Requirement | Pooled rate | Pass probability |
|---|---|---|---|
| (a) Detection, option 1 | **≥ 6/8 detected** | 31/34 | **0.97** |
| (b) Recovery, option 2 | **≥ 4/8 recovered** | 24/34 | **0.95** |
| (c) Nulls | **every null below θ** | 0 of the 30 earlier nulls reached θ (best −458.3) | — |
| (d) Witnesses | every picked output witnessed | — | — |

The pooled rates are R124's calibration and arm F, plus the R125 and R126 gates. The joint probability of (a) and
(b) is at least about 0.92, and higher because the two are positively correlated.

Otherwise the result is **NO-GO**: K4 is not run, and the line ends (pre-commitment).

**Budget:** 2,700 s wall / 8,100 s CPU / 3,072 MiB, zero retries, launched with a background limit above the budget.

## 4. Target (`r127/run_target127.py`; only after the gate's GO and its freeze are pushed)
This is R126 §4, with new seeds:
- **Inputs:** K4 (sha256 2797de14…) as item 0, and **30** letter-shuffles of K4 (seed 1270400).
- **Search:** the identical full search for every item, with seeds A 1270402 × 1000 + k and B 1270403 × 1000 + k.
- **Written:** every cell's outputs for every item. The nulls are retained.
- No published letter is read.

**Budget:** 4,500 s wall / 13,500 s CPU / 3,072 MiB, zero retries.

## 5. Decision (`r127/evaluate127.py`; R126 §5)
- **CANDIDATE:** T(K4) ≥ θ, **and** T(K4) is above every null. This is a stop condition: report it at once, make no
  claim before independent review, and make no external submission without Tyler's explicit go.
- **NO_SIGNAL:** anything else.

**Also reported:**
- the rank and the empirical p = (1 + #{nulls with T ≥ T(K4)}) / 31;
- **NULL_ONLY_TOP**, true when T(K4) is above every null whatever θ says (a flag only).

## 6. Post-freeze clue check with a matched chance baseline (`r127/cluecheck127.py`; R126 §6)
**When:** only after `k4/FROZEN.sha256` and `k4/EVALUATION.json` are committed and pushed.

**Primary:** a₀ = the agreement of K4's top-cell picked plaintext with the 24 letters of the `CLUES` literal in
`r73/sealed/reveal_k4.py` (sha256 63121cea…), at 0-based positions 21–33 and 63–73.
- **Baseline:** the same count for each null's top-cell plaintext.
- **Rank**, and p₀ = (1 + #{nulls with agreement ≥ a₀}) / 31.

**Secondary (diagnostic):** the best agreement over the 20 cells, with its own null baseline.

**Labels:**
- **VERIFIED_CANDIDATE:** CANDIDATE, with a₀ ≥ 18 and a₀ above every null's.
- **FALSE_CANDIDATE:** CANDIDATE otherwise.
- No label under NO_SIGNAL.

**The milestone test:** p₀ ≤ 1/31.

## 7. Order
1. This file and the manifests, pushed alone.
2. Source and `SOURCE.sha256`.
3. The gate, then `holdout/GATE_FROZEN.sha256` and the manifest's GO, pushed.
4. The target, then `k4/FROZEN.sha256`, pushed.
5. The evaluation, pushed.
6. The clue check, then the result note.
