# R138 preregistration: word-model solver for two unknown permutations (development only; no K4)

Registered 20 Dec 2026 by Claude (Opus 5.5, Claude Code session) for Tyler McGovern ("Do both & keep running items until
we solve K4", 10:48 CST). Synthetic development on spent panels. **No K4 ciphertext, published letter or K4 output is
read.** No gate, exclusion or K4 run is authorized by this round.
Affected ledger IDs: none until the result. Then one new development row.
Independent review: NONE planned for this development round (same-model work, disclosed).

## 1. Why
Both open families from the charter queue reduce to one core problem.
- **Two free alphabets with a known key (L138):** Quagmire IV with a Gromark key.
- **The RX2-O two-rotor odometer with supplied structure (R94, L183):** `audit/backlog/multirotor/DESIGN.md`.

In each case two unknown permutations A and B are linked at every position i by one modular difference equation:

    A[(P_i + alpha_i) mod 26] - B[(C_i + beta_i) mod 26] = d_i   (mod 26)

| Family | alpha_i | beta_i | d_i | A | B |
|---|---|---|---|---|---|
| Quagmire IV, key k | 0 | 0 | -k_i | plaintext-alphabet positions | cipher-alphabet positions |
| RX2-O, label (ein, eout, n, r, h, d1, d2) | s1_i | s2_i | s1_i - s2_i | W1 | W2^-1 |

Decryption is `P_i = A^-1[(B[(C_i + beta_i) mod 26] + d_i) mod 26] - alpha_i`. RX2-O works on contact indices and
maps them to letters through the input alphabet `ein`.

Earlier results:
- L138 showed that the ORTH word model separates true text from what local search finds, but the search never
  reached the truth.
- R94 (L183) recovered 0/48 RX2-O cases even with one true wiring supplied, and its order-4 objective preferred wrong
  neighbours in 39/48 cases.

## 2. Solver (frozen in `r138/wpt.cpp`, one source for both families)
- **Search:** parallel tempering with 8 replicas, geometric temperatures 0.2–3.0 (log10 units) and 50 moves per
  replica per sweep.
- **Objective:** `S = quadgram log10 (k4kit quad_log10.f32) + 1.0 × W`.
  - W is the ORTH word-model segmentation score from `k4kit/data/word_model_orth.tsv`: exact words only, −7 per
    skipped letter.
  - This is the same dynamic programme as `r43dev/pt_quad_word.cpp`.
- **Moves:**
  - With probability 0.5, a targeted letter move. Pick a position, sample its letter from the quadgram context at
    temperature 1, then rewrite one entry of the free permutation (or one of the two) so that position decrypts to the
    sampled letter.
  - Otherwise, swap two entries of a free permutation.
  - Dictionary word-insertion moves are compiled in but switched off (p = 0).
- **Restarts:** every case runs 4 independent restarts with fixed seeds, and the highest S is kept. There is no truth
  feedback and no early stop.

Design disclosure: Claude chose these settings in scratch exploration on the same spent panels (RX2-O conditional:
41/48 and 32/48 with 1 restart × 3,000 sweeps; joint 0/4). These are development numbers, not fresh evidence.

## 3. Panels (spent, synthetic)
- **Line A, RX2-O:** the 48 R94 cases, `r94/inputs/PANEL.tsv` with `PANEL_TRUTH.json`, structure supplied.
- **Line B, Quagmire IV with Gromark key:** 20 messages built by the R30/L109 generator, `random.Random(30009)`,
  calibration passages 0–19 from `k4kit/data/reference_messages.json`.
  - U0–U7 repeat L109 exactly; U8–U19 continue the same generator stream.
  - The true key is supplied.

## 4. Stages, versions and bars (stop at the first failed bar within each line)
| Stage | What | Bar to continue |
|---|---|---|
| A1, B1: objective | For each case, truth versus all 650 one-swap neighbours (325 swaps in A, 325 in B) under S | At most 2 cases per line where a neighbour with fewer than 95/97 correct letters scores at or above the truth |
| A2, B2: conditional | One true permutation supplied (true A, then true B); 4 restarts × 6,000 sweeps | At least 44/48 (A) or 18/20 (B) cases with ≥95/97 correct in **each** condition; for A also at least 5/6 in every turnover cell |
| A3, B3: joint, structure/key supplied | Both permutations unknown; 1 restart × 20,000 sweeps | At least 44/48 (A) or 18/20 (B) cases ≥95/97, recorded as development power |

- **Version limit:** stages A2 and B2 get one version each. If the bar fails, the round reports SOLVER_NO_POWER for
  that condition and stops that line.
- **Fixed design:** no parameter is changed after a result is seen.
- **Success metric:** "correct" counts plaintext letters equal to the true plaintext. Raw wirings are not scored,
  because unused contacts and gauges are not identifiable.
- **Truth reads:** the joint stage reads truth only after its outputs are written and hashed.

## 5. Budget and execution
- **Wrapper:** one cumulative `audit/run_bounded_agg.py` invocation covering compile, all stages and scoring.
- **Limits:** 3,600 s wall, 7,200 aggregate CPU-s, 2,048 MiB, 2 worker processes, 0 retries.
- **Stage caps (wall):**

  | Stage | Cap (s) |
  |---|---|
  | A1 + B1 | 300 |
  | A2 + B2 | 1,800 |
  | A3 + B3 | 1,200 |

  A stage that hits its cap is INCOMPLETE.
- **Where it runs:** in Claude's cloud workspace, with outputs, logs and hashes committed afterwards.

## 6. What a result means
Passing A2/B2 shows that the word-model objective plus targeted moves recover one unknown permutation when the other is
known. That is where R94 failed. It is development evidence on spent data.

A3/B3 measures the joint core. A failure there means SOLVER_NO_POWER for this design; neither family is excluded. Any
later K4 use needs a fresh concealed gate with negatives and whole-search calibration, reviewed before K4.
