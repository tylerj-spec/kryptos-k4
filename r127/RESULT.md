# R127 result (Claude Code, 30 Nov 2026): NO_SIGNAL. The candidate chosen before checking agrees with 5/24 published letters, above every null (p₀ = 1/31), but its language score is that of a shuffle

**Mode:** BLIND (P19; Tyler, "Do all of them"). **Independent review: NONE** (audit group C5).

## Plaintext scorecard
1. **Actual K4 agreement.** The candidate fixed before checking, K4's top-cell output under S123, agrees with **5 of
   the 24** published letters.
   - **Matched chance baseline:** each of the 30 shuffles' top-cell outputs agrees with 0–4 (mean about 1.5).
   - K4's count is above every null: **p₀ = 1/31 ≈ 0.032**, the smallest value 30 nulls allow.
   - The previous figure was R111's 1/24, which had no matched baseline.
2. **Solver capability:** S123 as validated in R124. This gate's 8 blind development plants: detected 7/8, fully
   recovered 6/8.
3. **Coverage gained:** a blind search of R111's family, now including respelled plaintext of R124's types. The result
   is NO_SIGNAL, which is not an exclusion.

## In plain words
**The question.** Does K4 decrypt to readable English, or respelled English, under the autokey family R111 searched,
using the validated solver S123?

**The answer from the language score: no.**
- K4's best decryption scores −472.25. The acceptance threshold is −434.95.
- 19 of the 30 shuffled copies of K4 scored at least as well, so K4 ranks 20th of 31.
- To the solver, K4 looks like its own shuffles.
- **Decision: NO_SIGNAL.**

**The answer from the published letters is more interesting, but weak.**
- The pre-chosen candidate matches 5 of the 24 known letters at their positions. No shuffle's candidate matches more
  than 4.
- That meets the milestone test registered for this round: above every null, p₀ ≤ 1/31.

**Why it is weak evidence:**
- **p₀ = 1/31 is the floor of a 30-null test.** One test has about a 3% chance of reaching it by luck.
- **The candidate is not English-like.** A real decryption would also have scored above θ, and above the shuffles.
- **The matched secondary measure shows nothing.** That is the best agreement over all 20 settings, compared with the
  same for each null. K4's best is 5, and 7 of the 30 nulls also reach 5 or more (p = 0.26).
- **5/24 has been reached by chance before.** R111's retrospective best over its 20 settings was also 5/24.

**The honest reading:** a chance-level result that happens to clear a weak bar. It is not a recovered plaintext, and
it is not evidence that K4 is in this family.

## Results (frozen: `k4/FROZEN.sha256`; `k4/EVALUATION.json`; `k4/CLUE_CHECK.json`)
### Gate (`holdout/GATE.json`, frozen 5ca7e7b): GO
| Plants | Detected | Recovered at ≥ 90 | Letters | Nulls (T) |
|---|---|---|---|---|
| 8 | **7/8** (need 6) | **6/8** (need 4) | 95, 97, 94, 87, 94, 93, 97, 17 | −462.7 to −472.1, all below θ |

- **The one undetected plant** (G, Carter) had the true cell on top, but T = −465.8, below θ.
- **Witnesses:** 0 failures.
- **Run:** 1,095 s, within its 2,700 s budget.

### Target (K4 plus 30 shuffles, every cell retained; COMPLETE in 2,962 s, within 4,500 s; 0 witness failures)
| Quantity | Value |
|---|---|
| T(K4) | **−472.25**, top cell AZ, L 5, σ +1 |
| θ | −434.95 (K4 is below it) |
| Null T | maximum −459.0; 19 of 30 at or above T(K4) |
| Rank, empirical p | **20 / 31**, p = 0.645 |
| NULL_ONLY_TOP | false |
| **Decision** | **NO_SIGNAL** |

### Clue check (`cluecheck127.py`, run only after the freeze and the evaluation were pushed)
| Measure | K4 | Nulls (30) | p |
|---|---|---|---|
| **Primary:** top-cell candidate agreement a₀ | **5/24** | 0 (5 nulls), 1 (11), 2 (10), 3 (3), 4 (1); mean about 1.5 | **1/31 ≈ 0.032** |
| Secondary: best over the 20 cells | 5/24 | 7 of 30 at ≥ 5 | 0.26 |

- **Label:** none, because the decision is NO_SIGNAL.
- **The registered milestone test,** p₀ ≤ 1/31, is met formally.

**No ad hoc analysis.** Which positions match, and the candidate's text, were not examined outside the registered
scripts. The project's rule on K4 reading applies, and an attempt to do so was blocked. Any such look would be a
separately registered, post-freeze diagnostic.

**Commits:**
- pre-registration 338f46b;
- source 834fd0b;
- gate frozen 5ca7e7b;
- K4 frozen 29c696b;
- evaluation 8c0962b, pushed before the clue check;
- clue check cfad1fc.

## What this means
**For K4:**
- Under R111's family with S123, there is **no language signal**.
- The 5/24 agreement clears the registered chance bar at its minimum resolvable level. The secondary measure and the
  language score both say chance.
- Nothing here is a solution or a candidate solution. **No external submission is made.**

**For the scorecard.** The candidate chosen before checking now has a matched baseline: 5/24, at p₀ = 1/31. It
replaces R111's 1/24 as the latest blind attempt's figure. The two came from different searches and different
selection rules. They do not form a trend.

**A test that could tell luck from signal** (proposed for review, not started): a **confirmatory null extension**.
- Run the identical frozen search on **300** new K4 shuffles, with new seeds registered in advance.
- K4's candidate and its a₀ = 5 are already frozen, so this only sharpens p₀.
- If p₀ stays at or below 0.01, the agreement would merit an independent look.
- If p₀ rises to around 0.05 or more, it is chance.
- Cost: about 8 hours of compute.
