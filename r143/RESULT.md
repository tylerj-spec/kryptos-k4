# R143 result: K3 double rotation + K1/K2 keyword substitution with one free alphabet is excluded (EXCLUSION_STANDS)

Type B: exact, crib-assisted, counts only.

**Chronology.**

| Step | Commit | Detail |
|---|---|---|
| Registration | 2f7bd56 | |
| Gate GO | f2ca86f | |
| Tyler's approval of core `18be52e8…` | de8255e | "Yes, I approve everything" |
| K4 target | — | COMPLETE: 157 s wall, 302 CPU-s |
| Target frozen, with the gate hash manifest | 0c25a98 | |
| Evaluation | — | pinned `evaluate143.py` |
| Cross-implementation recount | — | `recount_k4_numpy.py` |

No deviations.

## Result
K4 has **0 feasible settings** out of 12,000,000, with no error and with any one published letter set aside. That holds
on both sides (cipher alphabet free, plaintext alphabet free) and for all three keywords. All 200 shuffles also have 0,
so permutation p = 1.0 and all 12 rows are EXCLUSION_STANDS.

The independent numpy recount (generic pairwise check, `k4kit/pinning`) agrees: 0 and 0 in both modes
(`eval/NUMPY_RECOUNT.json`).

## What it means
No combination of the following fits K4's 24 published letters, even allowing one wrong published letter (or one
wrong ciphertext letter where a published letter lands):
- **Transposition:** K3's double rotation, any of 5,000 routes with widths 4–28, before or after the substitution.
- **Substitution:** K1/K2's keyword method with the keys KRYPTOS, PALIMPSEST or ABSCISSA, at any phase.
- **Alphabets:** one completely free alphabet, the other fixed (AZ, KRYPTOS, PALIMPSEST or ABSCISSA).

The fixed-alphabet versions are special cases, so they are excluded too.

## Not covered
- Other transpositions or grid sizes, including widths over 28 or non-rotational routes.
- Other keys (running, chain, autokey, unknown keywords) and two free alphabets.
- A dropped or inserted carved letter.
- Further layers.
