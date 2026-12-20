# R139 result: the true-B conditional passes on two free alphabets and narrowly misses on two rotors; the joint stage is 0/20

Development only, on the spent R138 panels; no K4 contact. One counted bounded run (`RESOURCE_LOG.json`): COMPLETE in
3,277 s wall and 6,481 CPU-s, peak 259 MB, within 7,200 / 14,400 / 2,048 MB, with zero retries.

Disclosure: an earlier launch of the same command was started detached and stopped by Claude after about 10 seconds,
because a detached process could be killed when the session turn ended. Its partial output directory was deleted
unread, and the counted run started fresh with the same seeds.

| Stage | Line A: RX2-O two-rotor | Line B: two free alphabets, Gromark key |
|---|---|---|
| True B given, version 2 (8 restarts × 12,000 sweeps) | **FAIL by the cell rule:** 45/48 overall, cell n4t1 4/6 | **PASS:** 20/20 |
| Joint, both unknown (4 restarts × 20,000 sweeps) | Not run (the line stops) | **0/20** at ≥95/97; best 17/97 correct |

## What the remaining two-rotor misses are
All three remaining two-rotor misses are now objective near-misses, not search failures. The solver found a text that
scores higher than the truth under the frozen objective while being almost all correct:

| Case | Letters correct | Found score | Truth score |
|---|---|---|---|
| D_005 | 94/97 | −467.96 | −472.57 |
| D_042 | 94/97 | −518.84 | −520.46 |
| D_044 | 92/97 | −586.86 | −591.76 |

The 92–94/97 texts are close to the truth. The registered ≥95 bar and the per-cell rule still apply. With no further
version allowed, line A's conditional stage ends at SOLVER_NO_POWER_BY_RULE.

## What it means
- **One alphabet given is now reliably solved.** Across R138 and R139:

  | Family | True A given | True B given |
  |---|---|---|
  | Two free alphabets | 19/20 | 20/20 |
  | Two rotors | 47/48 | 45/48, residual misses at 92–94 letters |

  R94 had 0/48.
- **Both unknown is not solved.** Two free alphabets with the key supplied gives 0/20. This confirms L138 at higher
  effort: the joint search is the open problem. No family is excluded; there is no gate and no K4 use.
