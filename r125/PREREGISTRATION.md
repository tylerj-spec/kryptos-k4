# R125 pre-registration (Claude Code, 29 Nov 2026): blind K4 run of the validated portfolio solver S123, with retained nulls and a matched chance baseline for the published letters (P17)

**Mode: BLIND.** The solver gets only the 97-letter K4 ciphertext (hash-checked) and the frozen S123. No published
plaintext letter, position, phrase or mask enters the search, scoring or selection.
- R121's crib-selected FEASIBLE vectors are not used (R121 Erratum 1).
- The clue check runs only after the outputs and the evaluation are frozen and pushed (§6).

**Approval.**
- R124 (L212) validated S123 and named this round as its next step.
- The 29 Nov review's milestone: "a blind candidate matching substantially more of the 24 letters, not using them to
  construct or choose it, and exceeding a calibrated chance baseline".
- Tyler's standing instruction: "Please always go with recommended so you are not waiting on me".
- No external submission of any kind is made.

**Dependency, stated as R111 stated it.**
- S123's component A is S105, whose original GO (R105, L194) awaits the batch-B audit.
- R114 and R124 measured S105 and S123 directly, without relying on that GO.
- Conclusions about K4 stay **provisional until batch B is audited**.

**Independent review: NONE** (one model). R125 opens audit group C5.

## Plaintext scorecard
1. **K4 agreement:** this round's primary output (§6). Until the clue check, the figure is still R111's 1/24.
2. **Capability:** as validated in R124. No new measurement is made, beyond the gate's smoke check.
3. **Coverage:** a blind search of R111's family, now covering respelled plaintext of the types R124 tested. A miss is
   NO_SIGNAL, not an exclusion.

## 1. Model and solver
**The family is R111's §1, unchanged:**

    B⁻¹(C_i) = s1·A⁻¹(P_i) + s2·A⁻¹(P_{i−L}) + c   (mod 26),   i ≥ L

- A is free;
- B ∈ {AZ, KRY};
- L ∈ {1, …, 5};
- one representative sign pair per σ;
- that gives 20 cells, all searched for every input.

**The solver is S123** (`r124/s123.py`, `solve_at` and `full_search`, unchanged; sha256 in `PROTOCOL.sha256`):
- A = S105;
- B = S120 under QV (10 × 6, no polish);
- each output witnessed by forward encryption of all 97 letters;
- the pick is by R122's D4 table, with ties to A.

**Per-input statistic:** T = the best picked D4 score over the 20 cells. The top cell is its argmax.

**Acceptance threshold:** θ = **−434.9493**, R124's Phase 1 value (`r124/calib/CALIBRATION.json`, frozen 76e4179).

## 2. What R125 can and cannot show
**It can find** a plaintext in this family that scores like English, or like library-type respelled English, against
the identical search on shuffles of K4.

**It cannot exclude the family.** S123 recovers about 95% of unmasked and 50–60% of respelled unseen plants with the
cell supplied, so a miss is **NO_SIGNAL**.

**It does not cover:**
- B off the list;
- L > 5;
- F ≠ A;
- any transposition or other layer;
- non-English plaintext;
- respellings outside R124's scope.

## 3. Sealed gate (`r125/gate125.py`; before any K4 input)
**Checks:**
- the hashes of every S123 component, the D4 table and θ;
- **2** fresh development plants, seed 1250901:
  - one in form U from *Tom Sawyer*, one in form G from the Carter first half;
  - cells R111.CELLS[3] and R111.CELLS[16];
  - fresh against all R120, R123 and R124 plants (20-letter rule);
- **2** nulls: one uniform random string, and one shuffle of plant 0.

Every gate item gets S123's full 20-cell search, with solver seeds A 1250902 × 1000 + k and B 1250903 × 1000 + k.

**GO** requires all of:
- both plants have the true cell on top, ≥ 90/97 letters, and T ≥ θ;
- both nulls have T < θ;
- 0 witness failures in picked outputs.

Otherwise the result is **NO-GO**: K4 is not run.

**Budget:** 1,800 s wall / 5,400 s CPU / 3,072 MiB, zero retries.

## 4. Target (`r125/run_target125.py`; only after the gate's GO and its freeze are pushed)
**Inputs:**
- K4 (`r39/ic_gate/k4_ciphertext.txt`, sha256 2797de14…);
- **30** letter-shuffles of K4 (seed 1250400) as nulls.

**The run:**
- Every input gets the identical full search, with solver seeds A 1250402 × 1000 + k and B 1250403 × 1000 + k.
  K4 is item 0.
- **Written for every input and every cell:** both searches' plaintexts, D4 scores and witness flags, the pick, T and
  the top cell.
- **The null outputs are retained.** R111 discarded them.
- No published letter is read.

**Budget:** 4,500 s wall / 13,500 s CPU / 3,072 MiB, zero retries. The estimate is about 3,100 s wall. It is launched
with a background limit above the budget (R124 Amendment 1).

## 5. Decision (`r125/evaluate125.py`, from the frozen outputs only)
- **CANDIDATE:** T(K4) ≥ θ, **and** T(K4) is above the T of every null.
  - This is a **stop condition** (a possible K4 plaintext).
  - Report it at once, and make no claim before independent review.
  - No external submission is made without Tyler's explicit go.
- **NO_SIGNAL:** anything else.

**Also reported:** T(K4)'s rank among the 31 inputs, and its empirical p-value, (1 + #{nulls with T ≥ T(K4)}) / 31.

## 6. Post-freeze clue check, with a matched chance baseline (`r125/cluecheck125.py`)
**When:** only after `k4/FROZEN.sha256` and `k4/EVALUATION.json` are committed and pushed.

**Source:** the `CLUES` literal of `r73/sealed/reveal_k4.py` (sha256 63121cea…), giving 24 letters at 0-based positions
21–33 and 63–73.

**Primary.** The agreement a₀ of K4's **top-cell picked plaintext** with the 24 letters at their positions. This is
the candidate chosen before checking.

**Chance baseline, matched:** the same count for each null's top-cell picked plaintext, at the same positions.
- **Rank** of a₀ among the 31 inputs.
- **Empirical p₀** = (1 + #{nulls with agreement ≥ a₀}) / 31.

**Secondary (diagnostic only).** The maximum agreement over K4's 20 cells, using the picked output per cell, against
the same maximum for each null. It has its own rank and p.

**Labels:**
- **VERIFIED_CANDIDATE:** CANDIDATE, with a₀ ≥ 18/24, and a₀ above every null's.
- **FALSE_CANDIDATE:** CANDIDATE otherwise.
- Under NO_SIGNAL there is no label. a₀ and p₀ are still reported.

**The milestone test.** "Exceeding a calibrated chance baseline" means **p₀ ≤ 1/31**: a₀ is strictly above every
null's top-cell agreement.

## 7. Order
1. This file and the manifests, pushed alone.
2. Source and `SOURCE.sha256`.
3. The gate, then `holdout/GATE_FROZEN.sha256` and the manifest's GO, pushed.
4. The target, then `k4/FROZEN.sha256`, pushed.
5. The evaluation, pushed.
6. The clue check, then the result note.
