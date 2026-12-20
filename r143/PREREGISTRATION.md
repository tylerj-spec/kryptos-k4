# R143 preregistration: K3's double rotation with a K1/K2 keyword substitution that has one free alphabet (DRK; type B, counts only)

Registered 20 Dec 2026 by Claude (Opus 5.5) under Tyler's standing instruction (17:28 CST): "please proceed with the
next rounds until you solve k4". This is item 3 of his priority list (`audit/PINNING_PROCEDURE.md` §5).
`docs/CIPHER_TYPES_TESTED.md` §17 item 9 lists double rotation with free alphabets as open.
Affected ledger IDs: none until the result, then one new row.
Independent review: NONE before the run (one model).

## 1. Historical reason (rated: strong lineage, unproven combination)
- K3 is a double rotational transposition, which R72 reproduced letter for letter from Sanborn's worksheets.
- K1 and K2 are keyword Vigenère on the KRYPTOS-keyed tableau, with the keys PALIMPSEST and ABSCISSA.
- Combining the two documented methods, with one alphabet built from an unknown keyword (modelled as free), is the
  most direct "K1–K3 lineage" construction. Each half is a documented Sanborn operation; the combination is not
  documented.

## 2. Family
- **Routes.** The 2,500 same-direction and 2,500 opposite-direction double rotations from
  `strictblind/blind/routes.py`: `rot` and `rot-mixed`, widths 4–28, CW/CCW, forward and inverse. Both stage orders:
  - **S_then_T:** substitute in place, key indexed by plaintext position, then CT[j] = X[perm[j]];
  - **T_then_S:** transpose, then substitute in place, key indexed by ciphertext position.

  That gives 10,000 route-orders.
- **Substitution.** One alphabet is free (any of 26!), on either side: cipher alphabet free with the plaintext
  alphabet fixed, or the reverse. The other is fixed: AZ, KRYPTOS, PALIMPSEST or ABSCISSA.
  - **Operations:** VIG, VARB and BEAU.
  - **Key:** the periodic keyword KRYPTOS, PALIMPSEST or ABSCISSA, at every phase.
  - **Key letter value:** its rank in the fixed alphabet, or in AZ.
- **Size.** 1,200 cells per route-order, so **12,000,000 labelled settings**. These are labels, not distinct functions.

## 3. Filters (`audit/PINNING_PROCEDURE.md`)
- **Entropy budget.** log2(1.2 × 10⁷) + 88.4 ≈ 112 bits: zone PINNING_AND_SOLVER_REQUIRED. The exact pinning check
  is that solver.
- **Pinning invariant.** The route and the key are fixed by the structured half. Holds.
- **Pins.** Each published letter pins one entry of the free alphabet.
  - **Cipher alphabet free.** The entry is F⁻¹(p) ± k (or k − F⁻¹(p)), and the value is the ciphertext letter at the
    route's position.
  - **Plaintext alphabet free.** The entry is the plaintext letter, and the value is F⁻¹(c) ∓ k.
  - **Distinct pins.** The median is 16 (cipher alphabet free) and 17 (plaintext alphabet free), measured on a random
    ciphertext.
- **Why 16–17 distinct pins is enough here.** The literal "≥ 20 distinct pins" guide is not met. But the 7–8 repeated
  pins are each an exact consistency check (1/26 each), so the check is stronger, not weaker. Roughly 26⁻⁸ ×
  P(16 injective) ≈ 10⁻¹⁴ per setting, or about 10⁻⁷ chance survivors per ciphertext. Section 2 of the procedure is
  clarified to match (the guide is a proxy for a small chance rate). G3 measures the real rate.
- **Prior coverage.**
  - L115 (R32): fixed alphabets with chain keys.
  - L135 (R41): plaintext alphabet free, S_then_T only, with Gromark-type chain and K1–K3 running keys.
  - L124, L126, L127: running keys.

  None used periodic sculpture keywords or a free cipher alphabet, so this is new.

## 4. Error modes (exactly one event; never combined)
- **E0:** no error.
- **DROP:** any one of the 24 published letters set aside. This also covers one wrong ciphertext letter at a position
  a published letter maps to.
- **Not covered:** a dropped or inserted carved letter. Under a transposition its effect depends on its carved position
  across the whole text, and that is declared out of scope.

## 5. Exact check
The C core is `r143/drk.c`, wrapped by `exact143.py`. Feasible means the pins are consistent and injective.
- **DROP is exact.** The first conflicting pin and the earlier pins it clashes with are the only possible single
  removals. Each is retested.
- **Output.** Feasible counts per (side, fixed alphabet, operation, convention, keyword and phase) cell, summed over
  route-orders. Nothing else.

## 6. Gate (synthetic, before any K4 contact)
- **G1, plants.** 300 plants, built by independent forward encryption:
  - random route-order, cell and free alphabet;
  - plaintext from the reference messages;
  - a third with one published letter corrupted, the rest error-free.

  The true setting must be feasible in its mode in **300/300**.
- **G2, independent check.** A Python per-setting check by forward reasoning must agree with the C core:
  - on all 300 true settings;
  - on 20 random (route-order, cell, mode) items per plant;
  - on 100 items for each of 60 random ciphertexts.

  **Bar:** zero disagreements.
- **G3, chance.** 200 random ciphertexts, with published letters from reference messages at the published positions.
  Counts are recorded before K4 is read.
- **Gate hash manifest.** Committed with the K4 target freeze, as in R135, and named `GATE_SHA256SUMS`, so neither
  R141's nor R142's deviation recurs.

## 7. Target (after GO and Tyler's approval of a readiness core)
- **Inputs.** K4 plus 200 letter-preserving shuffles (seed 143200). The published letters come only from the pinned
  `audit/crib_gate.published_positions`.
- **Output.** Counts per mode, side and keyword, plus totals.
- **Cross-implementation recount.** On K4 only, the generic numpy check (`k4kit/pinning/pinning_solver.feasible`)
  recounts all 12,000,000 settings in both modes.

## 8. Verdicts
Rows are per mode × side × keyword, plus a total per mode.

| Verdict | Condition |
|---|---|
| EXCLUSION_STANDS | K4 count = 0 |
| EXCLUSION_WEAKENED | 0 < K4 ≤ the shuffle maximum |
| ABOVE_CHANCE | K4 > every shuffle |

Every row reports the permutation p (1 + #shuffles ≥ K4)/201 and the shuffle histogram.
- ABOVE_CHANCE is counts only and authorizes only a new readiness request. A count-1 survivor is weak by construction.
- No setting, alphabet, key or plaintext is written. Survivors never seed a search.

## 9. Budget
Gate cap 3,600 s wall / 7,200 CPU-s / 2,048 MiB; target the same. Zero retries.
