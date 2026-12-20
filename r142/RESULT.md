# R142 result: two-rotor odometer with one keyed wiring and one free wiring is excluded (EXCLUSION_STANDS)

Type B: exact, crib-assisted, counts only.

**Chronology.**

| Step | Commit | Detail |
|---|---|---|
| Registration | 8e314a5 | |
| Gate GO | ed5a9fb | |
| Gate freeze | 5bcc203 | Deviation 1 |
| Tyler's approval of core `92fa5f6f…` | c24e4c0 | |
| K4 target | — | COMPLETE: 175 s wall, 337 CPU-s |
| Target frozen | 04378aa | before evaluation |
| Evaluation | — | pinned `evaluate142.py` |
| Cross-implementation recount | — | `verify_k4_brute.py` |

## Result
K4 has **0 feasible settings** out of 199,680 in every mode:
- no error;
- one published letter set aside;
- one dropped or one inserted carved letter between the runs.

That holds for all 12 keyed variants: KRYPTOS, PALIMPSEST and ABSCISSA, as map or inverse, on the fast or the slow
rotor. All 200 shuffles also have 0, so permutation p = 1.0 and all 52 rows are EXCLUSION_STANDS.

The independent per-setting checker recounted every setting on K4 and agrees exactly
(`eval/BRUTE_RECOUNT.json`: 0, 0, 0, 0).

## What it means
- No RX2-O two-rotor odometer (R94's 16,640 structural settings) whose one rotor is wired by a sculpture keyword
  alphabet, with the other rotor wired freely, fits K4's 24 published letters. That holds even allowing one wrong
  published letter, or one dropped or extra carved letter between the two runs.
- Together with R87/R92/R93 (one free rotor) and R140 (two free rotors cannot be searched at 97 letters), this closes
  the two-rotor engine's tractable cases built from the sculpture alphabets.

## Not covered
- Other keyed alphabets or wiring constructions, and AZ wiring (R87/R92/R93).
- Two free wirings (R140).
- Other stepping schedules: RX2-D, irregular or keyword-driven stepping, more rotors.
- Reflecting machines (impossible for K4).
- Slips outside the gap between the runs, in the plaintext, or combined with a wrong letter.
- Transposition or other layers.
