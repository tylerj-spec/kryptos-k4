# R141 result: three early exclusions survive one carving slip; nothing above chance

Type B: exact, crib-assisted, counts only. No plaintext, key letter or K4 setting was written.

**Chronology.**

| Step | Commit | Detail |
|---|---|---|
| Registration | 650cf5a | |
| Amendments 1–3 | 37ab8a7, 83a04cc, 58497ad | |
| Gate GO | 13c4c60 | Deviation 1 recorded |
| Tyler's approval of core `b09743d3…`, with conditions | c7fbde0 | |
| K4 target | — | COMPLETE: 248 s wall, 478 CPU-s |
| Target frozen | 02b0e60 | before evaluation |

The evaluation is `eval/EVALUATION.json`, from the pinned `evaluate141.py`. It has 582 rows, each compared with 200
letter-preserving shuffles. The search cap was hit 0 times on K4 and on every shuffle.

## Verdicts
**No row is ABOVE_CHANCE.** The lowest empirical rank of any weakened row is 17 of 200 shuffles at or above K4
(autokey, plain rank, one dropped letter, lag 41), which is unremarkable among 582 rows.

| Family (old row) | Modes tested | K4 | Verdict |
|---|---|---|---|
| **F13 progressive keyword key** (L13) | E0, one published letter set aside, one or two carving slips between the runs (both kinds), one key-stream slip | 0 feasible settings with ≥3 checks in every mode (shuffles reach up to 100) | **EXCLUSION_STANDS** in every mode, m 1–26 |
| **F14 any decimal key stream, incl. Gromark** (L14) | E0, one letter set aside, one or two slips | 0 of 12 settings in every mode (shuffles reach up to 12) | **EXCLUSION_STANDS** in every mode |
| **F17b ciphertext autokey, key rank in the plain alphabet** (L17) | E0, one letter set aside, one slip at every position 34–63 (both kinds) | E0: stands at lags 1–65 and 67 | Stands in **every** mode at lags 1–40, 42, 44–45, 47–53, 55–58, 60–65; other lags WEAKENED, at chance |
| **F17a ciphertext autokey, key rank in the free cipher alphabet** | as F17b | E0: stands at lags 1–31 and 12 scattered lags up to 65 | Stands in every mode at lags 1–26, 30–31, 49; elsewhere WEAKENED, at chance |

## Comparison with the old rows (Amendment 1, A1.5)
- **L13** (EXCL m 1–25): agrees. With 3 or more checks, K4 has no feasible setting at any m from 1 to 26.
- **L14** (EXCL): agrees. 0 of 12 settings.
- **L17** (EXCL lags 1–67; its code is missing, so its exact definition is unknown):
  - With the plain-alphabet key rank (F17b), it agrees except at **lag 66**. There K4 has 2 of 12 settings feasible
    at E0, and 57 of 200 shuffles reach that many.
  - With the cipher-alphabet key rank (F17a), K4 is feasible at E0 at 24 lags between 32 and 67. That variant leaves
    much more room.
  - L17's "EXCL 1–67" therefore holds only for a plain-alphabet key rank, and even then not at lag 66. The old row is
    not edited.

## What it means
- **Progressive key and any decimal key stream (which contains every Gromark key)** stay excluded on K4. That now holds
  even if Sanborn's carving dropped or added one or two ciphertext letters between the published runs, or one
  published letter is wrong. This holds for the declared alphabets (AZ, KRYPTOS, PALIMPSEST, ABSCISSA) and operations.
- **Ciphertext autokey** is excluded at short and middle lags under every error mode. At longer lags, especially with
  a free cipher-alphabet key rank, the published letters cannot decide it; K4 sits at chance there.
- **Nothing is reopened beyond chance.** Per Amendment 3, a weakened row reopens nothing and authorizes nothing.

## Not covered
Other alphabets, operations or key rules; slips outside the gap between the runs or in the plaintext; a slip
combined with a wrong letter; settings with fewer than 3 checks; autokey lags 72–96 (fewer than 3 equations);
transpositions or further layers.
