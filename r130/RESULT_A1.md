# R130 result after Amendment 1 (Claude Code, 5 Dec 2026): EXCLUDED. No setting of the US Army M-94 with its documented disks fits K4's 24 published letters, exactly or with one letter wrong

**Mode:** CRIB_ASSISTED, exact (P21).

**Independent review: NONE** (audit group C7). That covers both Amendment 1 and this run.

**The original NO-GO record stays as written** (`RESULT.md`, `holdout/`, frozen ea0de98).

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24 known-letter agreement, inconclusive
   significance, and no verified K4 plaintext.
2. **Capability:** not a solver round.
3. **Coverage gained:** the M-94 cylinder with its 25 documented disks, used as the Army manuals describe, is excluded
   for K4. The scope is set out in "What this does not exclude" below.

## Order of events
1. **Amendment 1 put in force** (97447d6, pushed alone). Tyler approved option A ("Do your recommendation"). It does
   three things:
   - adds found case (c);
   - sets the new seed 1300902;
   - adds a fourth job budget, so the round total becomes 6,000 s wall and 11,400 s CPU.
2. **Source** (097fd9b).
   - `gate130_a1.py` is `gate130.py` with exactly the edits in `audit/gate130_a1.diff`, which CI checks.
   - Two thin wrappers run the frozen target and evaluation code against the new gate.
   - Code test on the original gate's stream: rule (c) finds the one known miss and changes nothing else.
3. **New gate: GO.** It was frozen in 746a73a before any K4 file was read.
4. **K4 target**, run once by `run_target130_a1.py`:
   - COMPLETE in 311 s wall, against a 1,800 s budget;
   - started at 746a73a;
   - frozen in 36326f3 before evaluation.
5. **Evaluation** by `evaluate130_a1.py`: COMPLETE in 0.25 s.

## The new gate (`holdout/A1/GATE.json`, seed 1300902; 126 s wall)
| Check | Result |
|---|---|
| G0 disks; G1 manuals (9 lines at offsets 12, 19, 24, 7, 16, 20, 10, 9, 4); G1b provenance (3 misfits, all at corrected cells) | pass |
| G2 plants, arm A / G3 plants, arm B | 300/300 / 240/240 |
| G4 one wrong letter | arm A 300/300 (case a 66, b 234); arm B 240/240 (case a 60, b 180); **case (c) used 0 times** |
| G5 implementations (162 cases) / G6 brute force (40 cases, 31 with survivors) | 0 disagreements / 0 disagreements |
| G7 random inputs (descriptive) | arm A 0 exact, 2 DROP in 10,000; arm B 0 exact, 1 DROP in 2,000. Power OK for both arms |

**The new rule played no part in the result.** Case (c) found nothing in this stream, so this gate would also have
passed under the original rule.

## K4 (`k4/AGGREGATES.json`; `eval/EVALUATION.json`)
| Cells | Exact survivors | DROP survivors | Implementations agree | Verdict |
|---|---|---|---|---|
| Arm A (s = 0; 3 lines) | 0 | 0 | yes | EXCLUDED |
| Arm B (s = 1–24; 2–4 lines) | 0 in every cell | 0 in every cell | yes, 24/24 | EXCLUDED in all 24 |

**Matched null:** 10,000 shuffles of K4's letters, seed 1300400.
| Arm | Shuffles with an exact survivor | Shuffles with a DROP survivor |
|---|---|---|
| A | 0 (95% upper bound 0.04%) | 0 (95% upper bound 0.04%) |
| B, any shift | 0 (95% upper bound 0.04%) | 6 (0.06%) |

The reference agreed with the primary in every cell of the first 100 shuffles.

**Stop conditions:** none. Stop condition 1 (disagreement) did not fire, and stop condition 3 (a possible plaintext)
did not fire.

## What the result means
**What the exclusion rests on: the gate.**
- In the rerun, the checker found every planted setting: 540 of 540 clean plants, and 540 of 540 with one wrong
  published letter.
- The two implementations and a brute force agreed everywhere.

So if K4 had been enciphered on this device as modelled, with the published letters correct (or one wrong), the
setting would have survived.

**Why the null rates matter.** Shuffled inputs almost never survive. So an empty K4 result is what chance alone would
also give. The check could only have produced a positive finding; it was never likely to produce a false one.

## What this does not exclude
This is the QA manifest's `not_excluded` field.
- **Other disk sets:** Bazeries 1891 (not sourced), Jefferson, private sets, or the Navy's CSP-488 if its disks differ.
- **Other ways of using the device:**
  - a subset of the disks, or lines shorter than 25;
  - reversed disks;
  - rows that change within a line;
  - more than one disk order in the message.
- **Further layers:** transposition, a mask, nulls, moved letters.
- **Two or more wrong published letters.**

The exclusion holds for the published letters as given and the disks as pinned.

## Points for the reviewer
1. **The criterion was revised after a failure, and the revision was approved before the rerun.**
   - The failed gate, the proposal and the in-force amendment are all kept and pinned.
   - The rule and the seed are those the proposal stated.
   - Case (c) found nothing in the new stream.
2. **The wrappers.** Running the frozen target and evaluation through wrappers is a change from the proposal's wording.
   It is disclosed in Amendment 1 §3. The wrappers change only which gate the scripts check. The K4 cells, the shuffles
   and the verdict logic are the frozen code (`SOURCE.sha256` and `SOURCE_A1.sha256` pin both).
3. **No independent review.** One model built and ran everything in R130.
