# P33 rehearsal-1: positive control of the Option L machinery (Claude Code, 7 Dec 2026)

**Status: PASS as a machinery check. Development data; this result does not count toward P33 acceptance**
(PREREGISTRATION §8). Claude Code made the throwaway seed and held it throughout, so the rehearsal is **not blind**
with respect to the builder. The frozen solver still read only the ciphertexts. No K4 data was read or used.

Affected ledger IDs: none (synthetic machinery check; no K4 input; no ledger row changes)
Validation: CI `p33-reveal` (PR #164, job 146470121319) re-ran `reveal_check.py` on the repository history and printed the same order, builder audit and scores as the local run whose output is `rehearsal-1_evaluation.json`. The CI artifact itself could not be downloaded (the session proxy refuses the artifact storage host); the job log lines are quoted in §1.
Independent review: pending; covered by `audit/reviews/P33_P34_REVIEW_REQUEST_20261207.md` (ChatGPT)

## 1. What was exercised (Option L, DESIGN §9.4)
| Step | Commit | Content |
|---|---|---|
| F freeze | `84f4debf` (last commit touching `PROTOCOL.sha256`; merged in PR #162) | `PROTOCOL.sha256`, `FROZEN.json`, solver `p33-solver-v2`, c* 0.50 |
| A build | `3098ac00` | `challenges.json` + `truth.sealed`: 450 challenges, menu `p33-dev-menu-2`, frozen counts, `seed_kind` sealed, development pool (6 documents), seed commitment `cd4c17c2…` |
| B answers | `49918074`, merged to `main` in PR #163 **before** the reveal | `answers.json` (sha256 `d185b2ee…`, records `challenges_sha256` and the frozen protocol hash) + `solver_log.txt` |
| C reveal | `234b8a6a` (PR #164) | `SEED_REVEAL.txt` only |
| D check | CI `p33-reveal` on PR #164 | order, freeze, commitment, counts and challenges hash verified; then the sealed truth was opened and scored |

On PR #163 the set was still unrevealed. As designed for step B, the workflow skipped it ("not revealed yet") and ran
only the checker's self-tests. The CI job log on PR #164 reads:

```
=== rehearsal-1 ===
order: freeze 84f4debf1896 < build 3098ac00ea98/3098ac00ea98 < answers 499180741ccb < reveal 234b8a6ac1a1
reveal order and freeze verified; opening the sealed truth
builder audit: 450/450 truth records re-encrypt exactly
pooled recoverable n=200 top1=178/200 exact=161/200; negatives confidently false 0/250; standards met: True
```

Solver cost: CPU per challenge median 70.6 s, max 90.4 s (budget 300 s); about 2 h 14 min wall on 4 cores.

## 2. Results (frozen c* 0.50; Wilson 95% intervals)
| Family | n | Confident top-1 | top-1 ignoring confidence | Exact 97/97 | Exact within confident top-1 | Witness valid |
|---|---|---|---|---|---|---|
| D1 | 40 | 37/40 [0.80, 0.97] | 37/40 [0.80, 0.97] | 36/40 [0.77, 0.96] | 36/37 [0.86, 1.00] | 37/40 [0.80, 0.97] |
| D2 | 40 | 38/40 [0.83, 0.99] | 38/40 [0.83, 0.99] | 33/40 [0.68, 0.91] | 33/38 [0.73, 0.94] | 39/40 [0.87, 1.00] |
| D3 | 40 | 33/40 [0.68, 0.91] | 33/40 [0.68, 0.91] | 32/40 [0.65, 0.90] | 32/33 [0.85, 0.99] | 33/40 [0.68, 0.91] |
| D4 | 40 | 34/40 [0.71, 0.93] | 34/40 [0.71, 0.93] | 32/40 [0.65, 0.90] | 31/34 [0.77, 0.97] | 35/40 [0.74, 0.95] |
| N1 | 50 | 0/50 [0.00, 0.07] | 0/50 [0.00, 0.07] | - | - | 0/50 [0.00, 0.07] |
| N2 | 50 | 0/50 [0.00, 0.07] | 0/50 [0.00, 0.07] | - | - | 0/50 [0.00, 0.07] |
| N3 | 50 | 0/50 [0.00, 0.07] | 0/50 [0.00, 0.07] | - | - | 0/50 [0.00, 0.07] |
| O1 | 50 | 0/50 [0.00, 0.07] | 0/50 [0.00, 0.07] | - | - | 0/50 [0.00, 0.07] |
| O2 | 50 | 0/50 [0.00, 0.07] | 0/50 [0.00, 0.07] | - | - | 0/50 [0.00, 0.07] |
| O3 | 40 | 36/40 [0.77, 0.96] | 36/40 [0.77, 0.96] | 28/40 [0.55, 0.82] | 28/36 [0.62, 0.88] | 36/40 [0.77, 0.96] |
| **pooled recoverable** | 200 | **178/200 [0.84, 0.93]** | 178/200 [0.84, 0.93] | 161/200 [0.74, 0.85] | **160/178 [0.85, 0.94]** | 180/200 [0.85, 0.93] |

| Text condition | n | Confident top-1 | Exact within confident top-1 |
|---|---|---|---|
| plain | 106 | 103/106 [0.92, 0.99] | 98/103 [0.89, 0.98] |
| error:misspell | 26 | 25/26 [0.81, 0.99] | 22/25 [0.70, 0.96] |
| error:slip | 10 | 10/10 [0.72, 1.00] | 8/10 [0.49, 0.94] |
| error:omit | 13 | 7/13 [0.29, 0.77] | 4/7 [0.25, 0.84] |
| masked:T | 19 | 18/19 [0.75, 0.99] | 16/18 [0.67, 0.97] |
| masked:G | 26 | 15/26 [0.39, 0.74] | 12/15 [0.55, 0.93] |

**Negatives and confusers:** 0/250 confidently false (one-sided 95% upper bound 1.2%). All 250 abstained.

**Pooled standards (PREREGISTRATION §6):** recoverable n 200 (≥ 200 ✓); confident top-1 89% (≥ 80% ✓); exact within
confident top-1 90% (≥ 50% ✓); negatives 250 (≥ 200 ✓); confidently false 0 (≤ 1 ✓). **All met.**

**Family certification (own stratum):** D1 ✓, D2 ✓, D3 ✓ (33/40, one above the bar), D4 ✓, **O3 ✓ (36/40; exact
within 28/36)**. No N1/N2 challenge was confidently named as any family.

## 3. The misses
- **O3:** all 4 misses are abstentions on `masked:G` (Germanic respelling) texts. None was confidently wrong, and the
  true family was in the top 3 for all 40.
- **One confident wrong family among recoverables:** D4 challenge C0174 (`masked:G`) was named D1 at confidence 0.99
  **with all 97 letters recovered**. The D1 (periodic keyword) reading decrypts this routed-keyword challenge exactly,
  so it is an equivalent reading, scored as the wrong family under the frozen rules. It is not a negative, so it does
  not touch the confident-false standard.
- Other recoverable misses are abstentions, concentrated in `error:omit` (carving omissions, 6) and `masked:G` (7),
  as in development set 4.

## 4. Against the recorded prediction (PREREGISTRATION §12)
| Prediction | Outcome |
|---|---|
| Pooled standards met; 0 or 1 of 250 negatives confidently false | **Held** (0/250) |
| O3 certification uncertain (≈0.94 at the point estimate, 0.59 at 0.80) | O3 36/40, above the 32/40 bar |
| D3 and D4 may miss their bars | Both passed (D3 by one challenge) |

Updated O3 development estimate, excluding the calibration set (dev set 4 plus rehearsal): **55/64 confident top-1,
Wilson 0.75–0.92**. At that point estimate, the chance that O3 reaches 32/40 on an acceptance build is about 0.90; at
the interval's lower end it is about 0.32. O3 certification on `a1` therefore remains likely but not assured. Including
the calibration set gives 78/88 (0.80–0.94), which overstates held-out performance and is shown only for completeness.

## 5. Consequence
The rehearsal passes. The reveal machinery works end to end in CI, and the frozen solver meets every standard on a
fresh 450-challenge development draw. Nothing in the solver, classifier, c* or thresholds changes; a change would need a
new version and a new freeze (§8), and none is proposed.

Next (PREREGISTRATION §7): Tyler builds acceptance set `a1` on his own computer, following
`audit/p33/BUILDER_STEPS.md`. Only `a1` counts. The ChatGPT review (`audit/reviews/P33_P34_REVIEW_REQUEST_20261207.md`,
items R1–R7) should be relayed before that build, because review findings count only before it.

No K4 run follows from this rehearsal. P35, a single blind K4 run, requires all of: O3 certified on `a1`, P34-B GO (running),
an audit sign-off and Tyler's authorization.
