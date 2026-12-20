# R140 preregistration: does the joint two-permutation search have a funnel? (development only; no K4)

Registered 20 Dec 2026 by Claude (Opus 5.5) for Tyler McGovern. This uses the same spent panels as R138 and R139, with
no K4 ciphertext, published letter or K4 output.
Affected ledger IDs: none until the result. Then one new development row.
Independent review: NONE (same-model development, disclosed).

## 1. Question
R139 (L228) solved one unknown permutation when the other was supplied, but the joint search (both unknown) found
0/20, best 17/97. L138, L139, R97 and R106 V1 also failed jointly. The open question is *why*:

- **Effort or starts.** The objective rewards partial correctness, so more restarts or sweeps would eventually work.
- **No funnel.** The objective gives no useful reward until most of both permutations is right, so a local search
  started outside a small basin drifts to wrong optima, however long it runs.

R140 measures this directly. It starts the frozen solver from the true permutations with exactly k entries of each
permutation displaced (a random derangement of k randomly chosen entries), and records whether it returns.

## 2. Disclosed scratch run (informs the predictions)
Before this registration, Claude ran the same design once in scratch on line B only (20 cases, 3,000 sweeps, other
seeds). Recovered ≥95/97: k=4 18/20, k=6 4/20, k=8 1/20, k=10 0/20, k=13 0/20. Mean correct letters at the start:
68, 55, 45, 37, 24. Most misses ended below their start (often under 20/97), with the found score below the truth's.
Earlier scratch on 8 RX2-O cases gave 7/8, 3/8 and 0/8 at k=4, 8, 13. Those runs are not evidence here.

## 3. Design
| Item | Setting |
|---|---|
| Panels | Line A: RX2-O two-rotor, 48 cases (R94 panel, structure supplied). Line B: two free alphabets with a Gromark key, 20 cases (R30/L109 generator, key supplied). Built exactly as in `r139/run_r139.py` |
| Starts | k ∈ {2, 4, 6, 8, 10, 13} displaced entries in each permutation; one start per case and k; scramble seed 140001 |
| Solver | Frozen `r138/wpt.cpp`, R139's settings (8 replicas, Tmin 0.2, Tmax 3, λ 1.0, word lengths 3–9, pgibbs 0.5), **12,000 sweeps**, freeze 0 (both permutations free), init 1 (start from the scrambled pair) |
| Truth score | R138's frozen objective check (`r138/RESULTS.json`, stage 1 `truth_score`) |
| Recorded per run | correct letters at the start and at the end, found score, truth score |

## 4. Predictions and decision rule (fixed now)
- **P1.** Line B recovers ≥18/20 at k ≤ 4.
- **P2.** At k = 8, recovery is ≤10/20 on line B and ≤24/48 on line A.
- **P3.** At k ≥ 10, recovery is ≤2/20 on line B and ≤5/48 on line A.
- **P4.** At k ≥ 10, on each line, the mean correct letters at the end are below the mean at the start.
- **P5.** At least 90% of the runs that miss (<95/97) end with a found score below the truth's (search gaps).

**Decision.**
- If P2, P3 and P4 hold on both lines, record **JOINT_NO_FUNNEL** for this objective and move set. The truth's basin
  is then limited to roughly k ≤ 6–8 of 26 entries per permutation. That is a fraction of about 1e-30 or less of the
  joint key space, so no feasible number of restarts or sweeps reaches it. The joint free-permutation line closes for
  local search at 97 letters. Future work on these engines would need structure that shrinks the space (for example
  keyword-built alphabets) or an exact method.
- If instead recovery at k = 10 reaches ≥25% on either line, the search has a usable funnel there. The joint failure
  is then an effort or start problem, and a next version would test many restarts from partly informed starts.
- Any other pattern is reported as it falls, with no claim beyond the table.

No outcome excludes a cipher family or says anything about K4.

## 5. Budget
- **Run:** one `audit/run_bounded_agg.py` invocation, 2 solver worker processes, 0 retries.
- **Cap:** 5,400 s wall, 10,800 aggregate CPU-s, 2,048 MiB. A run that hits the cap is INCOMPLETE.
- **Size:** 408 solver runs (68 cases × 6 values of k).
