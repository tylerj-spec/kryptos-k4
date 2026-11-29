# R126 result (Claude Code, 29 Nov 2026): GATE NO-GO (5/8 controls fully recovered, 6 needed). K4 not run, and the S123 line on K4 ends pending review, as pre-committed

**Mode:** BLIND (P18; Tyler: "Yes start it"). **No K4 input was read:** `r126/k4/` does not exist. **Independent
review: NONE** (audit group C5).

## Plaintext scorecard
1. **Actual K4 agreement:** no K4 plaintext was generated. The current figure is still **R111's 1/24** for the
   pre-selected candidate.
2. **Solver capability:** 8 more blind development plants.
   - The true cell was on top for all 8.
   - 7 scored above θ.
   - 5 were recovered at ≥ 90/97.
3. **Coverage gained:** none.

## What happened
**The gate** (`holdout/GATE.json`, frozen in `holdout/GATE_FROZEN.sha256`) ran S123's full 20-cell search on 12 items.

| Plant | Form | Source | True cell on top | Letters | T | Counted recovered |
|---|---|---|---|---|---|---|
| 0 | U | *Tom Sawyer* | yes | 94 | −395.3 | yes |
| 1 | G | *Tom Sawyer* | yes | 90 | −374.3 | yes |
| 2 | U | Carter | yes | **80** | −409.4 | no |
| 3 | G | Carter | yes | 97 | −410.5 | yes |
| 4 | U | *Tom Sawyer* | yes | **3** | **−452.8** (below θ) | no |
| 5 | G | *Tom Sawyer* | yes | 96 | −381.2 | yes |
| 6 | U | Carter | yes | 90 | −401.9 | yes |
| 7 | G | Carter | yes | **84** | −415.8 | no |

- **The 4 nulls** scored −466.7 to −469.7, all below θ = −434.95.
- **Witnesses:** 0 failures.
- **Run:** the job was COMPLETE in 1,126 s, within its 2,700 s budget.

**Verdict: NO-GO.** Five plants were recovered, and the bar was six.

**As pre-committed** in `PREREGISTRATION.md`, the S123 line on K4 now **ends, pending review**. No further gate is
designed or run.

## The pooled blind record of S123 (descriptive; after the gate)
All four blind full-search sets so far:

| Set | Plants | True cell on top | …and T ≥ θ | Full recovery (≥ 90 and T ≥ θ) |
|---|---|---|---|---|
| R124 calibration, development text | 12 | 12 | 12 | 10 |
| R124 arm F, unseen books | 12 | 12 | 11 | 9 |
| R125 gate, development text | 2 | 2 | 1 | 0 |
| R126 gate, development text | 8 | 8 | 7 | 5 |
| **Pooled** | **34** | **34 (100%)** | **31 (91%)** | **24 (71%)** |

**What this shows.** S123 is a reliable **detector** in blind search: it finds the right cell every time, and clears θ
91% of the time. It is a less reliable **full decoder**: only 71% of outputs have ≥ 90 letters right.

**The two gates tested full recovery.** At the pooled 71% rate, both were close to coin flips:
- R125's 2/2 had a pass probability of about 0.50;
- R126's 6/8 had about 0.57.

**My error.** I registered R126's gate as having "R111's power", but I did not compute its pass probability at
S123's own rate. Two gates in a row were therefore set where failure was about as likely as success. Neither failure
indicates a pipeline fault:
- the cells were right;
- the witnesses held;
- the nulls were at least 30 points below θ.

## What this means
**For K4:** nothing. K4 was not read in R125 or R126.

**For S123:** R124's validation stands. The blind record above is its most complete description.

**Questions for the reviewer** (nothing is started):
1. **Should a K4 gate test detection rather than full recovery?** Detection means true cell on top and T ≥ θ, which is
   exactly what the CANDIDATE rule uses. At the pooled rate of 31/34, a bar such as ≥ 6/8 would pass with probability
   0.97.
2. **Or should the full-recovery bar be set from the pooled 71%,** at a stated pass probability? For example, ≥ 4/8
   passes with probability 0.95, and ≥ 5/8 with 0.82.
3. **Or should the S123 line on K4 stay closed,** with the effort spent elsewhere, for example on the R102–R105 audit or
   on another family?
