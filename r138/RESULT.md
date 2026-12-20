# R138 result: the word-model objective passes; conditional recovery passes with true A and fails narrowly with true B

Development only, on spent synthetic panels. No K4 contact. One run under the bounded wrapper (`RESOURCE_LOG.json`):
COMPLETE in 1,226 s wall and 2,405 CPU-s, peak 254 MB, against a budget of 3,600 / 7,200 / 2,048 MB, with zero retries.

| Stage | Line A: RX2-O two-rotor (48 R94 cases) | Line B: two free alphabets, Gromark key (20 plants) |
|---|---|---|
| 1. Objective: truth vs 650 one-swap neighbours | **PASS.** 1 case (D_044) has a wrong neighbour at or above the truth. R94's order-4 objective failed 39/48 | **PASS.** 0 cases |
| 2. Conditional, true A given | **PASS** 47/48 ≥95/97; every cell ≥5/6. R94: 0/48 | **PASS** 19/20 |
| 2. Conditional, true B given | **FAIL by the cell rule.** 45/48 overall, but cell n4t1 4/6 (D_042 at 93, D_044 at 92); D_005 at 94 | **FAIL.** 15/20 (U7 31, U10 54, U14 66, U15 80, U3 92) |
| 3. Joint (both unknown) | Not run: stopped at the stage-2 bar | Not run: stopped at the stage-2 bar |

Conditions:
- **"True A"** supplies W1 (two-rotor) or the plaintext alphabet (two free alphabets).
- **"True B"** supplies W2⁻¹ (two-rotor) or the cipher alphabet (two free alphabets).

## What it means
- **The objective is fixed.** The ORTH word score plus quadgrams ranks the true text above almost every wrong neighbour.
  That removes the obstacle R94 identified.
- **The conditional search works in one direction.** With the first permutation known, the second is recovered in
  ~97% of cases.
- **Solving for A with B known is weaker.** The scratch exploration showed that the failures are search failures: the
  found score is below the truth's. More restarts or sweeps should close the gap, but per the registration that needs a
  new version.
- **The joint core was not measured here.** Scratch runs (0/4 RX2-O) and L138 indicate it is the hard part.
- **No family is excluded and no gate exists.** The panels are spent, and the settings were tuned on them.

## Files
- `RESULTS.json` has every case, score and cell.
- `out/` holds the exact solver inputs and outputs.
- `wpt.cpp` and `run_r138.py` are the frozen source.
