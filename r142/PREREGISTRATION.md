# R142 preregistration: two-rotor odometer with one keyed wiring and one free wiring (RX2-K; type B, counts only)

Registered 20 Dec 2026 by Claude (Opus 5.5).
- **Mandate.** Tyler asked for both engines to keep running until K4 is solved. At 17:16 CST he sent an outside review
  that says "register R142 and build the planted-control gate".
- **Prior work.** The equivalence search is `audit/reviews/G0_RX2K_20261220.md` (779c6e9, header fix 58ca17e). It
  follows R140's conclusion (L229) that one keyed and one free alphabet stay searchable.
- **Affected ledger IDs:** none until the result, then one new row.
- **Independent review:** NONE before the run (one model). The outside reviewer reviews the readiness summary.

## 1. Family
R94's RX2-O model (`r94/reference.py`), unchanged:
- M_i = W1(P_i + s1_i) − s1_i, then C_i = W2(M_i + s2_i) − s2_i;
- 16,640 structural labels: contact numberings 4 × 4, n 1–4, phase r, turnover h 0–25, and directions d1, d2 = ±1.

One wiring is keyed:
- **Keyed alphabets:** KRYPTOS, PALIMPSEST or ABSCISSA (`reference.ALPH`).
- **As a wiring:** contact i goes to the AZ contact of the alphabet's i-th letter ("+"), or the inverse ("−").
- **Position:** on the fast rotor (R1) or the slow rotor (R2).

The other wiring is any of 26!. That gives 16,640 × 12 = 199,680 labelled settings. AZ as the keyed wiring is out of
scope, because it reduces to R87/R92/R93 (G0).

**Historical reason, and its weakness, stated plainly.** K1 and K2 used the KRYPTOS-keyed tableau carved on the
sculpture, and a keyed rotor is that alphabet strip made to step. But the sculpture's tableau is a table, not a
stepping device. No Sanborn document shows a rotor or a stepping strip. **This is the weakest historical
justification accepted for a K4 round so far.** It is accepted only as a §17 family that follows from R140's
finding, and it ranks below documented sheet operations (rubric question 4).

## 2. Exact check (no search, no UNKNOWN)
- **The equation.** Each published position gives A[P+α] − B[C+β] = d, with A = W1, B = W2⁻¹, α = s1, β = s2,
  d = s1 − s2, and contact indices from the label's numberings.
- **Pinning.** With the keyed wiring known, each published position pins one entry of the free wiring:
  - keyed R1: B[(C+β) mod 26] = K[(P+α) mod 26] − d;
  - keyed R2: A[(P+α) mod 26] = K⁻¹[(C+β) mod 26] + d.
- **Feasibility.** A setting is feasible iff its pins are consistent (same entry, same value) and injective
  (different entries, different values).
- **Completion convention.** A feasible setting counts once, however many completions of the unpinned entries exist.
  The same convention applies to K4 and every shuffle.

## 3. Error modes (as R141; exactly one event; never combined)
| Mode | Meaning |
|---|---|
| E0 | No error |
| DROP | Any one of the 24 published letters set aside |
| X−1 / X+1 | One original ciphertext letter dropped from / one extra letter inserted into the carving strictly between the runs (original positions 34–63): run B's carved letters sit one place earlier / later, while the rotor state stays with the original position |

## 4. Gate (synthetic, before any K4 contact)
- **G1, planted recovery.** 300 plants:
  - random label, keyed alphabet, orientation and rotor, with a random free wiring;
  - plaintext from the reference messages;
  - a third with no error, the rest spread over DROP, X−1 and X+1.

  Slips are made on a 98- or 96-letter original and carved at 34–62; a DROP corrupts one published letter. The true
  setting must be feasible in its true mode in **300/300**.
- **G2, second implementation.** An independent per-setting check builds the pins on the wiring itself, not its
  inverse, by forward reasoning, and tests them with a dictionary. It must agree with the main check on every
  sampled item: 20 random (setting, mode) pairs per plant, plus 100 per random ciphertext for 60 random ciphertexts.
  **Bar:** zero disagreements.
- **G3, chance rate.** 200 random ciphertexts, with the published letters taken from reference messages at the
  published positions. All modes. Recorded before K4 is read.

**Predeclared chance estimate.** For 24 pins on distinct entries, the chance that random pins are injective is
26!/(2·26²⁴) ≈ 2.2 × 10⁻⁸ per setting. That is about 0.004 feasible settings per ciphertext at E0, and about 0.9
expected across 200 shuffles. Repeated entries add consistency checks and make it smaller. DROP and the slips raise
it. G3 measures the real rate.

## 5. Target (only after GO and Tyler's approval of a readiness core)
K4 (`r39/ic_gate/k4_ciphertext.txt`) and 200 letter-preserving shuffles (seed 142200), with the published letters
loaded by `audit/crib_gate.published_positions` (pinned `r42/sealed/reveal.py`). The output is feasible-setting counts
per keyed alphabet, orientation, rotor and mode, and nothing else. They are frozen and pushed before evaluation.

## 6. Verdicts (per keyed alphabet × orientation × rotor × mode, and per mode in total)
| Verdict | Condition |
|---|---|
| **EXCLUSION_STANDS** | K4 count = 0 |
| **EXCLUSION_WEAKENED** | 0 < K4 ≤ the maximum over the 200 shuffles |
| **ABOVE_CHANCE** | K4 > every shuffle |

Every row also reports the permutation p-value (1 + #shuffles ≥ K4) / 201 and the shuffle histogram.

**ABOVE_CHANCE authorizes nothing beyond bringing Tyler a new readiness request.** It goes to Tyler first, as counts
only. At a K4 count of 1, p is about 0.005 at best. That is a weak signal by construction, not "close to solved".
- **No surviving setting, key, wiring or plaintext is written.**
- **Getting text** would need a separate registered blind round. Survivors never seed it.
- **A weakened row** reopens nothing.

## 7. Process
- **Freeze order (as R141, Amendment 2).** Each step is a separate commit, pushed and passing CI before the next:
  1. the gate, then its freeze file in a later commit (avoiding R141 Deviation 1);
  2. Tyler's approval of the readiness core;
  3. the K4 counts with their freeze;
  4. the evaluation.
- **Process slip carried forward.** The G0 note's first push lacked the review-note header fields (CI failure on
  779c6e9, fixed in 58ca17e).
- **Budget.** Gate cap 3,600 s wall / 7,200 CPU-s / 2,048 MiB; target cap the same. Zero retries.
