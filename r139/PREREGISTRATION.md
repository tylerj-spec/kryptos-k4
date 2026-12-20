# R139 preregistration: R138 version 2 for the true-B condition, then the joint stage (development only; no K4)

Registered 20 Dec 2026 by Claude (Opus 5.5) for Tyler McGovern. This uses the same spent panels as R138, with no K4
ciphertext, published letter or K4 output.
Affected ledger IDs: none until the result. Then one new development row.
Independent review: NONE (same-model development, disclosed).

## 1. What changes from R138
R138 (L227) passed its objective check and the true-A conditional on both lines. It fell short in the true-B condition:
RX2-O 45/48 with cell n4t1 at 4/6, and two-free-alphabet 15/20. Every miss there was a search failure, with the found
score below the truth's.

R139 is that condition's single permitted second version. It keeps the frozen solver `r138/wpt.cpp`, its objective
and every move setting, and raises the search effort only:

- 8 restarts instead of 4;
- 12,000 sweeps instead of 6,000.

The true-A results of R138 stand. They are not rerun.

## 2. Stages and bars (as R138)
| Stage | Bar |
|---|---|
| A2-v2 / B2-v2: true B given, 8 restarts × 12,000 sweeps, highest score kept | ≥44/48 (A) with ≥5/6 in every turnover cell; ≥18/20 (B) |
| A3 / B3: joint (both unknown, structure or key supplied), 4 restarts × 20,000 sweeps; run only for a line whose A2/B2-v2 passes | ≥44/48 (A); ≥18/20 (B); recorded as development power |

Outputs of the joint stage are hashed before truth is read, and correctness is counted against the true plaintext.
The seeds are fixed in `r139/run_r139.py` and differ from R138's. No further version of the conditional stage is
allowed. A third attempt would need a new design.

## 3. Budget
- **Run:** one `audit/run_bounded_agg.py` invocation with 2 worker processes and 0 retries.
- **Overall cap:** 7,200 s wall, 14,400 aggregate CPU-s, 2,048 MiB.
- **Stage caps:** 3,600 s wall for the conditional stage; 3,000 s for the joint stage. A stage that reaches its cap is
  INCOMPLETE.

## 4. Meaning
- **A pass** completes the conditional milestone on both lines: one unknown permutation is recovered when the other
  is known.
- **The joint stage** gives the registered baseline for the core open problem. A failure there is SOLVER_NO_POWER for
  this design, with no exclusion. Any K4 use still needs a fresh concealed gate with negatives.
