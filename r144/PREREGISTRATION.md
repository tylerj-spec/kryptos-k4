# R144 preregistration: Alberti-style stepped alphabets with one free alphabet, every phase, with carving and stepping slips (type B, counts only)

Registered 20 Dec 2026 by Claude (Opus 5.5) under Tyler's standing instruction ("please proceed with the next rounds
until you solve k4"). It continues item 7 of `audit/PINNING_PROCEDURE.md` §5, the carving-slip re-checks, and fills a
phase gap.
- **Items 5 and 6 of the list, triaged first:**
  - Keyword-derived masking is mostly absorbed: a keyword monoalphabetic pre-substitution is a free plaintext
    alphabet, which R141–R143 and R88 already allow.
  - Homophonic + transposition fails the pinning filter: a homophonic decode map is not injective, so its pins carry
    only consistency checks. R66 covered it blind.
- **Affected ledger IDs:** none until the result, then one new row citing L177, L176, L181 and L182 without editing them.
- **Independent review:** NONE before the run (one model). The cross-implementation check reuses R87's and R88's own
  original exact-check functions.

## 1. Historical reason (rated: classic hand device; not documented for Sanborn)
Alberti's cipher disk (1467) has a fixed outer alphabet and a movable inner mixed alphabet, turned by a fixed amount at
regular intervals. It is the archetypal hand polyalphabetic and the ancestor of the tableau method Sanborn used in K1
and K2. A single stepping rotor (Hebern) is its mechanical form.

## 2. Family
| Part | Model | Settings |
|---|---|---|
| **RQ** (R88's stepped progressive Quagmire with one free alphabet, now at every phase) | s_i = d·⌊(i+r)/n⌋. Cipher alphabet free: c = W[A(p) + s]. Plaintext alphabet free: A(c) = W[p] + s. A is AZ, KRYPTOS, PALIMPSEST or ABSCISSA; d 1–25, n 1–96, r 0..n−1 | 931,200 |
| **RX** (R87/R92/R93's single stepping rotor) | W(E_in(p) + s) = E_out(c) + s with any wiring W; 16 contact pairs; d ±1; n 1–96; r 0..n−1 | 148,992 |

Total: **1,080,192 labelled settings**, about 108 bits. Each published letter pins one entry of the free alphabet or
wiring.

**New coverage, compared with what has been tested:**
- RQ at phases r ≥ 1, in every mode. R88 used phase 0 only.
- RQ and RX under carving and stepping slips. R87, R88, R92 and R93 tested E0 and dropped letters only.

RQ at phase 0 and RX under E0/DROP repeat L177, L176, L181 and L182, and are reported separately as regressions.

## 3. Error modes (exactly one event; never combined)
| Mode | Meaning |
|---|---|
| E0 | No error |
| DROP | Any one of the 24 published letters set aside (also one wrong ciphertext letter at a published position) |
| X−1 / X+1 | One original ciphertext letter dropped from / one extra letter inserted into the carving strictly between the runs (state stays with the original position) |
| X−2 / X+2 | Two such slips of one kind |
| Y−1 / Y+1 | One lost / extra stepping update between the runs: run B's state index one behind / ahead (E1-state) |

## 4. Exact check
`r144/exact144.py` builds every setting's pins with numpy. The generic C check `k4kit/pinning/pins.c` (via
`fast_feasible`) tests consistency and injectivity, and does DROP exactly. It produces counts only.

## 5. Gate (synthetic, before any K4 contact)
- **G1, plants.** 300 plants by independent forward encryption:
  - a random family part, setting and phase;
  - plaintext from the reference messages;
  - a third with no error, the rest spread over DROP, X±1, X±2 and Y±1.

  The true setting must be feasible in its mode in **300/300**.
- **G2, original checkers.** R87's `rotor87.exact_check` and R88's `rq88.exact_check`, run on a virtual ciphertext
  that carries the phase and the mode, must agree with the main check:
  - on all 300 true settings;
  - on 20 random items per plant;
  - on 100 items for each of 60 random ciphertexts.

  **Bar:** zero disagreements.
- **G3, chance.** 200 random ciphertexts, with published letters from reference messages. Counts are recorded before
  K4 is read.
- **Gate hash manifest.** Named `GATE_SHA256SUMS` and committed with the target freeze.

## 6. Target (after GO and Tyler's approval of a readiness core)
- **Inputs.** K4 plus 200 letter-preserving shuffles (seed 144200). The published letters come only from the pinned
  `audit/crib_gate.published_positions`.
- **Output.** Counts per mode and part (RQ cipher-alphabet free, RQ plaintext-alphabet free, RX), split by phase 0 and
  phase ≥ 1.
- **Cross-implementation recount.** On K4 only, the original R87/R88 exact-check functions recount every setting in
  every mode.

## 7. Verdicts and budget
- **Verdicts.** As in R143: EXCLUSION_STANDS / EXCLUSION_WEAKENED / ABOVE_CHANCE per mode × part (and phase group),
  with the permutation p and the shuffle histogram.
- **What a lead means.** ABOVE_CHANCE authorizes only a new readiness request. No setting, alphabet or plaintext is
  written.
- **Budget.** Gate cap 3,600 s wall / 7,200 CPU-s / 2,048 MiB; target the same; zero retries.
