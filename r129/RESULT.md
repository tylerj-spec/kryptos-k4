# R129 result (Claude Code, 1 Dec 2026): INCONCLUSIVE. With 300 new shuffles, chance reaches R127's 5/24 about 1 time in 60 (p₀ = 6/301 ≈ 0.020), between the registered bars

**Mode:** BLIND search, with a post-freeze comparison (P20; Tyler, "Do 1"). **Independent review: NONE** (audit group
C6).

## Plaintext scorecard
1. **Actual K4 agreement:** unchanged and not re-derived. R127's candidate, chosen before checking, agrees with **5 of
   the 24** published letters.
   - Against 300 new matched shuffles: **5 shuffles reach 5 or more** (four at 5, one at **6**).
   - **p₀ = 6/301 ≈ 0.020.** R127's 1/31 was the floor of a 30-null test. This round's estimate is the unbiased one.
2. **Solver capability:** not re-measured. This is S123 as validated in R124 and gated in R127. Its gate here
   reproduced an R127 null exactly.
3. **Coverage gained:** none. This round measures one chance rate.

## In plain words
**The question.** R127's chosen candidate matched 5 of the 24 known letters. No shuffle among 30 matched more than 4.
Was that luck, or something rarer?

**The answer: neither bar is met.**
- The identical search was run on 300 fresh shuffles of K4's letters. Five of their chosen candidates matched 5 or
  more known letters, and one matched 6.
- So a shuffle does as well as K4 about **1.7%** of the time. The exact 95% interval is 0.5% to 3.8%.
- The registered bars were: at most 1% reads as above chance, and at least 5% reads as chance. **1.7% falls between,
  so the registered reading is INCONCLUSIVE.**

**What the other measures say: chance.**
- **Language score:** K4's best decryption scores −472.25. 241 of the 330 shuffles score at least as well, so it ranks
  242nd of 331. It looks like a shuffle.
- **Best agreement over all 20 settings:** K4's is 5. **79 of 300** shuffles also reach 5 or more (p = 0.27).
- Only the pre-chosen candidate's agreement is low-probability, and only at about 2%.

**The honest reading.** A real decryption would also score as English, and it does not. One measure at p ≈ 0.02,
among the many K4 tests this project has registered, is about what chance alone would produce. This is not a
recovered plaintext and not evidence that K4 is in R111's family. **No external submission is made.**

## Results (frozen: `nulls/FROZEN.sha256`, ace2125f; `eval/EVALUATION.json`, 539444b)
### Gate (`holdout/GATE.json`, frozen 7ab7927): GO
- R127's null item 1, re-solved with R127's seeds, reproduced exactly: T −468.0307, the same top cell and all 20
  cells' picked plaintexts and scores.
- 396 s, within its 1,200 s budget.

### Nulls (300 new shuffles, seed 1290400; 6 chunks, all COMPLETE, zero retries, 0 witness failures)
| Chunk | k | Wall (s) | CPU (s) | Peak (MB) |
|---|---|---|---|---|
| 0 | 1–50 | 4,196 | 15,867 | 1,349 |
| 1 | 51–100 | 4,076 | 15,516 | 1,402 |
| 2 | 101–150 | 4,127 | 15,662 | 1,388 |
| 3 | 151–200 | 4,284 | 16,224 | 1,471 |
| 4 | 201–250 | 4,085 | 15,493 | 1,406 |
| 5 | 251–300 | 4,016 | 15,293 | 1,403 |

Budget per chunk: 6,600 s wall, 26,000 s CPU, 3,072 MiB.

### Evaluation (`evaluate129.py`, 0.25 s, within its 600 s budget; run only after the null freeze was pushed)
| Measure | K4 | 300 new nulls | p |
|---|---|---|---|
| **Primary:** top-cell candidate agreement a₀ | **5/24** (R127, frozen) | 0 (59), 1 (98), 2 (71), 3 (46), 4 (21), **5 (4), 6 (1)**; mean 1.63 | **6/301 = 0.020: INCONCLUSIVE** |
| Pooled with R127's 30 nulls | 5/24 | 5 of 330 at ≥ 5 | 6/331 = 0.018 |
| Secondary: best over the 20 cells | 5/24 | 79 of 300 at ≥ 5 | 80/301 = 0.27 |
| Language statistic T | −472.25 | 241 of 330 (R127 and R129) at or above | rank 242/331 |

- **Chance rate of a top-cell agreement ≥ 5:** 5/300 = 1.7% (exact 95% interval 0.5–3.8%).
- R127's 30 nulls had none at ≥ 5, which is not unusual at this rate (probability about 0.6).

**Commits:**
- pre-registration 090d879;
- source c2df774;
- gate 7ab7927;
- chunks 3ff02e9, 665f7cf, b32322e, aec66c6, 27075ca, 25bd051;
- null freeze ace2125;
- evaluation 539444b.

## What this means
**For K4.** R127's 5/24 is no longer "above every null". It is a roughly 1-in-60 event under the same search on
shuffled letters, with the language score and the secondary measure both at chance. Under R111's family with S123,
there is still **no signal**.

**For this line of work.** R129 recommends closing it, with no further null extension.
- At the estimated rate of about 2%, more shuffles would most likely settle between the two bars again.
- Even ABOVE_CHANCE would not have been a solution (pre-registration §6).

**For the scorecard.** The latest blind attempt's figure stays 5/24, now with p₀ ≈ 0.020 against 300 matched nulls
instead of 1/31 against 30.

## Points for the reviewer
1. **The pre-stated reading is INCONCLUSIVE.** It is not reclassified here.
2. **One null reached 6/24**, so K4's 5 is not the maximum among matched controls.
3. **Multiplicity.** This project has registered many tests on K4. One measure at p ≈ 0.02 among them is unremarkable,
   and no correction was registered.
4. **No ad hoc K4 reading.** The matching positions and the candidate's text were not examined outside the registered
   scripts.
