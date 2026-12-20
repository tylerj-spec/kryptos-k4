# R141 Amendment 1 (before the gate runs; no K4 contact)

Written 20 Dec 2026 by Claude after a plumbing smoke test of the checker on uniform random ciphertexts and after
Tyler relayed an outside review of the design. No gate result exists yet. Every change below applies before the
counted gate and the K4 check.

## A1.1 Counts by number of checks
The smoke test showed that settings with no constraint at all are trivially feasible. For example, at m = 26 some
phases put no two published letters in the same key slot. A bare total of feasible settings can therefore never be
zero. Counts are reported by check band instead:

- **F13:** checks = published letters used minus nonempty key slots (one fewer under DROP). Bands: 0, 1–2, 3 or more.
  Exclusion claims are made only for settings with 3 or more checks, as in L36.
- **F17:** results per lag L, with the number of usable equations at that lag. Lags 74–96 have none (L17 OPEN).
- **F14:** all 12 settings are reported individually.

## A1.2 Error model: bound and historical reason
- **Historical reason.** K2's carved ciphertext omitted a letter, as Sanborn disclosed in 2006: the restored S
  changes the ending to X LAYER TWO. So a carving slip in the ciphertext is a documented Kryptos error type.
- **Where the slip can be.** Slips are in the carved ciphertext stream only, never in the plaintext or the published
  letters, and only strictly between the two published runs (original positions 34–63).
- **X±1 and SLIP(e)** allow exactly one dropped or inserted letter.
- **X±2** allows exactly two, of the same kind. It is declared and reported separately, and it is the only mode with
  more than one slip.
- **Y±1** is a key-stream slip (one key index skipped or repeated between the runs, class E1-state). It also has no
  plaintext change.
- **Modes never combine.** A setting is never credited for DROP plus a slip.

## A1.3 Gate thresholds (fixed now)
- **G1.** Plants are generated with the same error model as the check: a third with no error, the rest spread over
  that family's modes. Slip positions are 34–62; the DROP corruption is one changed published letter. The true setting
  must be feasible in its true mode in **300/300** per family.
- **G2.** Each plant also gets 20 random (setting, mode) comparisons, and each of 60 random ciphertexts gets 300 (100
  per family). This replaces "every setting", which is about 10⁹ brute-force checks and not runnable in the budget.
  The brute-force autokey search has a 50,000-node cap; capped items are UNKNOWN and are not compared.
  - **Bar:** zero disagreements among compared items, and at most 10% UNKNOWN.
- **G3.** The chance counts on 200 uniform random ciphertexts are recorded in `r141/gate/GATE.json` before K4 is read.

## A1.4 Result vocabulary (replaces §7's labels)
A row is a family, a mode and a check band; for F17, a lag.

| Verdict | Condition |
|---|---|
| **EXCLUSION_STANDS** | K4 has no feasible setting with 3 or more checks |
| **EXCLUSION_WEAKENED** | K4 has feasible settings with 3 or more checks, at or below the shuffles' level |
| **ABOVE_CHANCE** | K4's count of such settings exceeds every one of the 200 shuffles |

- Each of the three is a statement about the old exclusion under that error model, not about K4's method.
- A weakened exclusion, or an above-chance count, does **not** by itself justify registering that family. That
  would need a separate historical reason, its own registration and its own readiness hash approved by Tyler.
- ABOVE_CHANCE is reported to Tyler first, as counts only.
- No plaintext, key letter or setting list for K4 is written in any case.

## A1.5 Comparison with the old rows
The E0 results are compared with L13 (EXCL m 1–25), L14 (EXCL) and L17 (EXCL lags 1–67). A difference is reported as
a finding. The old rows are not edited.
