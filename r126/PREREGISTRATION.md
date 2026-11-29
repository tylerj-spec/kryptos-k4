# R126 pre-registration (Claude Code, 29 Nov 2026): re-registered blind K4 run of S123, with an 8-plant gate of R111's power (P18)

**Mode: BLIND.** The solver gets only the 97-letter K4 ciphertext (hash-checked) and the frozen S123. No published
plaintext letter, position, phrase or mask enters the search, scoring or selection.
- R121's crib-selected FEASIBLE vectors are not used (R121 Erratum 1).
- The clue check runs only after the outputs and the evaluation are frozen and pushed (§6).

**Approval:** Tyler, 29 Nov 2026, "Yes start it". He was answering whether to start R126 after R125's gate NO-GO
(stop condition 1, `audit/reviews/R125_RESULT.md`). No external submission of any kind is made.

**What changes from R125: only the gate.**
- R125's gate required 2/2 positive controls at ≥ 90/97. At S123's validated blind rate (9/12 in R124's arm F), that
  passes with probability about 0.56.
- R125 missed: both plants had the true cell on top, but 86 and 84 letters right. K4 was not read.
- R126's gate has R111's power: **≥ 6/8 plants**.
- θ, the solver, the target, the decision and the clue check are R125's, unchanged.

**Pre-commitment.** If this gate is NO-GO, the S123 line on K4 **ends**, pending review. No further gate redesign is
attempted.

**Dependency, as in R111 and R125.**
- S123's component A is S105, whose original GO (R105) awaits the batch-B audit.
- R114 and R124 measured S105 and S123 directly.
- K4 conclusions stay provisional until batch B is audited.

**Independent review: NONE** (one model). Audit group C5.

## Plaintext scorecard
1. **K4 agreement:** this round's primary output (§6). Until then, the figure is still R111's 1/24.
2. **Capability:** as validated in R124. The gate adds 8 blind development plants.
3. **Coverage:** a blind search of R111's family, including respelled plaintext of R124's types. A miss is NO_SIGNAL, not
   an exclusion.

## 1. Model and solver (R125 §1, unchanged)
- **The family:** B⁻¹(C_i) = s1·A⁻¹(P_i) + s2·A⁻¹(P_{i−L}) + c, with A free, B ∈ {AZ, KRY} and L 1–5. With one
  representative sign pair per σ, that gives 20 cells.
- **The solver:** S123 (`r124/s123.py`, `full_search`, unchanged; sha256 in `PROTOCOL.sha256`).
- **The statistic:** T = the best picked D4 score over the cells.
- **The threshold:** θ = **−434.9493** (`r124/calib/CALIBRATION.json`).

## 2. What R126 can and cannot show
This is as R125 §2:
- **It can find:** an English-like or library-type respelled plaintext in this family that out-scores the identical
  search on shuffles.
- **It cannot exclude the family.**
- **It does not cover:**
  - B off the list;
  - L > 5;
  - F ≠ A;
  - any other layer;
  - non-English plaintext;
  - respellings outside R124's scope.

**Known blind spot (from R125's gate).** Genuine English can score below θ, as dialect did there. So T(K4) is also
reported against the nulls alone (§5).

## 3. Sealed gate (`r126/gate126.py`; before any K4 input)
**Checks:** the hashes of every S123 component, the D4 table and θ.

**Plants: 8 fresh development plants**, seed 1260901:
- plant k is in form U for even k and form G for odd k;
- it is drawn from *Tom Sawyer* when ⌊k/2⌋ is even, and from the Carter first half otherwise;
- its cell is R111.CELLS[(7k + 1) mod 20];
- it has its own sign pair within σ, its own A, c and primer;
- it is fresh against every R120, R123, R124-calibration and R125-gate plant (20-letter rule).

**Nulls: 4.** Two uniform random strings, and two letter-shuffles of plants 0 and 1.

**Search.** S123's full 20-cell search on every item, with seeds A 1260902 × 1000 + k and B 1260903 × 1000 + k.

**GO** requires all three:
- **≥ 6/8 plants recovered.** A plant is recovered if the top cell is its true cell, its picked output has ≥ 90/97
  letters right, and T ≥ θ;
- **every null below θ** (T < θ);
- every picked output witnessed.

Otherwise the result is **NO-GO**: K4 is not run, and the line ends (pre-commitment above).

**Budget:** 2,700 s wall / 8,100 s CPU / 3,072 MiB, zero retries, launched with a background limit above the budget.

## 4. Target (`r126/run_target126.py`; only after the gate's GO and its freeze are pushed)
This is R125 §4, with new seeds:
- **Inputs:** K4 (`r39/ic_gate/k4_ciphertext.txt`, sha256 2797de14…) as item 0, and **30** letter-shuffles of K4 (seed
  1260400).
- **Search:** the identical full search for every item, with seeds A 1260402 × 1000 + k and B 1260403 × 1000 + k.
- **Written for every item and every cell:** both searches' plaintexts, D4 scores and witness flags, the pick, T and
  the top cell. The nulls are retained.
- No published letter is read.

**Budget:** 4,500 s wall / 13,500 s CPU / 3,072 MiB, zero retries.

## 5. Decision (`r126/evaluate126.py`; R125 §5)
- **CANDIDATE:** T(K4) ≥ θ, **and** T(K4) is above every null's T. This is a stop condition: report it at once, make no
  claim before independent review, and make no external submission without Tyler's explicit go.
- **NO_SIGNAL:** anything else.

**Also reported:**
- T(K4)'s rank among the 31 inputs;
- the empirical p = (1 + #{nulls with T ≥ T(K4)}) / 31;
- **NULL_ONLY_TOP**, true when T(K4) is above every null **whatever θ says**. This covers the blind spot above. It is
  a reported flag only, not a CANDIDATE.

## 6. Post-freeze clue check with a matched chance baseline (`r126/cluecheck126.py`; R125 §6)
**When:** only after `k4/FROZEN.sha256` and `k4/EVALUATION.json` are committed and pushed.

**Source:** the `CLUES` literal of `r73/sealed/reveal_k4.py` (sha256 63121cea…), giving 24 letters at 0-based positions
21–33 and 63–73.

**Primary:**
- a₀ = the agreement of K4's top-cell picked plaintext, against each null's top-cell agreement;
- its rank, and p₀ = (1 + #{nulls with agreement ≥ a₀}) / 31.

**Secondary (diagnostic):** the best agreement over the 20 cells, with its own null baseline.

**Labels:**
- **VERIFIED_CANDIDATE:** CANDIDATE, with a₀ ≥ 18/24 and a₀ above every null's.
- **FALSE_CANDIDATE:** CANDIDATE otherwise.
- Under NO_SIGNAL there is no label. a₀ and p₀ are still reported.

**The milestone test:** p₀ ≤ 1/31, meaning a₀ is strictly above every null's.

## 7. Order
1. This file and the manifests, pushed alone.
2. Source and `SOURCE.sha256`.
3. The gate, then `holdout/GATE_FROZEN.sha256` and the manifest's GO, pushed.
4. The target, then `k4/FROZEN.sha256`, pushed.
5. The evaluation, pushed.
6. The clue check, then the result note.
