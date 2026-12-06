# P24: turning grille with a periodic substitution, feasibility and power (desk study, 6 Dec 2026)

Affected ledger IDs: none (desk study; no K4 file or published letter was read).

**Verdict: no K4 round now.**
- An exact check would have power: periods 1–10 in both orders, and TS period 11 by Monte Carlo.
- But the straightforward exact search needs about 1.4 × 10^12 DFS nodes per grille convention. That is out of reach
  in Python and roughly tens of CPU-hours in C across the four conventions.
- A faster algorithm is sketched in §4. It needs its own development, a second independent implementation and a sealed
  gate before any K4 run.

Recommendation: park P24 as **"power yes, search not yet tractable"**. Reopen it only if Tyler wants to fund the
algorithm work (§5).

## 1. Model (protocol constants only)
**Grid.** A 10 × 10 grid has 25 rotation orbits of 4 cells. A grille opens one cell per orbit, so there are
4^25 ≈ 1.13 × 10^15 grilles. Rotating the grille's starting orientation only relabels grilles.

**Four conventions,** {F1, F2} × {clockwise, anticlockwise}:
- **F1:** write the plaintext through the holes, rotation by rotation, each rotation in row-major order. Stop after 97
  letters, so the last 3 holes of rotation 4 stay empty. Read the ciphertext by rows, skipping the empty cells.
- **F2:** write the plaintext by rows into cells 0–96; cells 97–99 stay empty. Read the ciphertext through the holes,
  rotation by rotation, skipping the empty cells.

Column-major variants are the same as row-major ones with the grid transposed and the rotation direction reversed, so
they are already covered. That gives 4.50 × 10^15 transposition settings.

**Substitution.** The same 8 fixed-alphabet variants as R131: Vigenère or Beaufort, with AZ or KRYPTOS-keyed plain and
cipher alphabets. Periods 1–26, in two orders:
- **TS:** the key is indexed by ciphertext position;
- **ST:** the key is indexed by plaintext position.

## 2. Power (`audit/p24/grille_power.py`, `audit/p24/POWER_100k.json`)
**Formula.** E = 8 × Σ over settings of 26^−(24 − d), where d is the number of distinct residues mod p among the key
indices of the 24 published positions. This is the same formula as R131 §3.
- **ST:** d depends only on the positions, so E is exact.
- **TS:** E is a Monte Carlo mean over 100,000 random grilles per convention (seed 2400001). The bound
  8 × 4^26 × 26^−(24 − min(p, 24)) is also given.

| p | E_TS (MC) | E_TS bound | E_ST (exact) |
|---|---|---|---|
| 1–8 | ≤ 7.1e-7 | ≤ 8.3e-7 | ≤ 8.3e-7 |
| 9 | 1.6e-5 | 2.1e-5 | 2.1e-5 |
| 10 | 3.3e-4 | 5.6e-4 | 5.6e-4 |
| 11 | 6.5e-3 | 1.5e-2 | 1.5e-2 |
| 12 | 9.8e-2 | 3.8e-1 | 3.8e-1 |
| 13 | 2.3 | 9.8 | 9.8 |

- **Decided cells** (E ≤ 0.01) are TS 1–11 by Monte Carlo (TS 1–10 by the bound) and ST 1–10.
- Power stops at much lower periods than R131's (TS 1–18, ST 1–23), because there are about 1.4 × 10^9 times more
  settings.

## 3. Tractability of the straightforward exact search (`audit/p24/knuth_f2.py`, `audit/p24/KNUTH_F2.txt`)
**Search.** An orbit-by-orbit DFS for F2 with exact pairwise checks of all 8 variants and periods 1–10 at once.
A node is pruned when every (variant, period) pair is dead. The orbit order is greedy, so cribs are completed as early
as possible.

**Estimate.** A Knuth random-probe estimate on synthetic random ciphertext and crib letters, 200 probes per direction
and order, gives a mean tree size of **1.38–1.76 × 10^12 nodes** (median 1.47 × 10^12 ≈ Σ 4^k for k ≤ 20).

**Why it is so large.** A crib's ciphertext position is fixed only when every orbit with a cell earlier in the reading
order is fixed. The 24 cribs depend on 16–25 orbits each, so nothing can be pruned before depth ~16–20.

**Cost.**
- About 10^12 nodes per (convention, order).
- In Python, several days per cell.
- In C at ~20–50 ns per node, about 6–20 CPU-hours per (convention, order), and **≈ 50–160 CPU-hours** for the full
  4 × 2 family.
- This is far beyond the 1-hour budgets used so far.

F1 needs order statistics of the exposed cells in each rotation as well, which only makes this worse.

## 4. A faster exact algorithm (sketch, not built)
**Split the orbits.**
- **Crib orbits:** 13 orbits contain the 24 crib cells (7 of them hold two or more), and F2 adds the 3 orbits of cells
  97–99, so 15 in all. Enumerate them with local pruning: two cribs exposed in the same rotation and run have a
  ciphertext gap fixed by the crib orbits alone.
- **Free orbits:** the other 10 orbits affect the cribs only through counts of exposed cells below cell 21 and below
  cell 63 in each rotation. They can be tabulated once by those count vectors (4^10 ≈ 10^6 configurations).

**Join.** Join the two sides on the count vectors.

**Cost.** Unknown until built. The crib side alone is up to 4^15 ≈ 10^9 before pruning, and the join cost depends on
how many distinct count vectors survive. It needs:
- a careful build;
- an independent second implementation;
- planted-solution recall tests.

**A CP-SAT model** is the natural cross-check: ciphertext positions as linear sums of orbit indicators, element
constraints for the letters and the key, and modulo constraints for the residues. Installing OR-Tools in this session
was refused by the permission classifier, so it was not tried. Tyler can allow it if this line is reopened.

## 5. What reopening would take
1. Build the split enumerator (C, or numpy plus C).
2. Build an independent checker (CP-SAT or a brute-force DFS on reduced grids, such as 6 × 6 with planted solutions).
3. Measure the real tree size on synthetic inputs.
4. Pre-register only if the measured cost fits a stated budget.

Prior: low. The turning grille is F4 rank 3, and nothing ties it to K4 beyond the period-era plausibility argument in
F4.

## Validation
- No K4 file, ciphertext letter or published plaintext letter was read. The scripts use only N = 97, the 24 positions
  and random synthetic letters.
- All 400,000 sampled grilles give 24 distinct in-range positions (asserted).

## Independent review
Not yet reviewed. This is a desk study with no K4 claim. The power figures can be re-run with the two commands in the
script docstrings.
