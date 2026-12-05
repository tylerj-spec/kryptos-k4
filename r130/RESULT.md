> **Update (5 Dec 2026):** Tyler approved Amendment 1. The new gate (seed 1300902) was GO, and the registered K4 check then ran: **EXCLUDED**. See `RESULT_A1.md`. The NO-GO record below is unchanged.

# R130 result (Claude Code, 5 Dec 2026): GATE NO-GO under the registered criterion. One corrupted plant out of 540 was scored as missed, because of a gap in the scoring rule, not the checker. K4 was not run (stop conditions 1 and 2; awaiting review)

**Mode:** CRIB_ASSISTED, exact (P21). **No K4 input was read:** `r130/k4/` does not exist, and nothing is recorded about
K4. **Independent review: NONE** (new audit group C7).

## Plaintext scorecard
1. **K4 agreement:** no plaintext was generated. The confirmed position is unchanged: 5/24 known-letter agreement,
   inconclusive significance, and no verified K4 plaintext.
2. **Capability:** not a solver round.
3. **Coverage gained:** none yet.
   - **The M-94 disk set is now sourced and pinned** (`data/`):
     - two transcriptions, compared letter by letter, agree on 648 of 650 letters;
     - the 2 differences are Crypto Museum errors, settled by the 1931 and 1939 Army manuals' worked examples;
     - with the pinned set, all 202 of 202 letter pairs in those examples fit.

## The gate (`holdout/GATE.json`, frozen ea0de98; 128 s wall, within its 1,800 s budget)
| Check | Result |
|---|---|
| G0 disks | pass |
| G1 manuals: key from CHINESELAUNDRY = printed key; 9 example lines each reproduced at exactly one offset (1931: 12, 19, 24, 7, 16; 1939: 20, 10, 9, 4) | pass |
| G1b provenance: the Crypto Museum table as printed fails exactly 3 example pairs, each at a corrected cell | pass |
| G2 plants, arm A | 300/300 |
| G3 plants, arm B | 240/240 |
| **G4 one wrong letter** | arm A 300/300; **arm B 239/240: FAIL** |
| G5 implementations: primary pruned, primary full product, reference; 162 cases | 0 disagreements |
| G6 brute force: 40 tiny devices, 32 with survivors | 0 disagreements |
| G7 random inputs (descriptive) | arm A: 0 exact, 1 DROP in 10,000; arm B: 0 exact, 3 DROP in 2,000 (all 24 shifts). Power OK for both arms |

**Verdict: NO-GO.** As registered, K4 is not run.

## Why one plant was scored as missed
**The plant.** It is at shift 2, and its corrupted letter (position 73) is the only published letter on its line.

**What the checker reported.** The corrupted letter happens to fit a leftover disk at another offset. So the checker
correctly reported an exact survivor, equal to the truth on every line that holds a correct letter.

**Why the scoring rule missed it.**
- The registered DROP rule withholds a DROP pair whenever an exact survivor already accounts for it.
- The registered "found" rule counted only the exact true vector or that DROP pair.

**The checker is not at fault.**
- The two implementations agree on the case.
- The true setting matches perfectly with the letter dropped.
- The replay `audit/replay_miss130.py` reproduces the miss from the gate's seed.

**Exclusion verdicts are unaffected.** The DROP rule withholds a pair only when an exact survivor exists, and an exact
survivor already makes a cell SURVIVORS. So an EXCLUDED verdict never depends on this rule.

## Erratum and proposal
- **Erratum 1** (`audit/ERRATUM_1.md`): arm B has 2–4 lines with published letters, not "2 or 3". Shifts 2 and 3 have 4.
  Nothing changes.
- **Amendment 1, proposed and not in force** (`audit/AMENDMENT_1_PROPOSED.md`).
  - **The rule:** count a corrupted plant as found also when its letter is alone on its line and an exact survivor
    equals the truth on every other line. With that case, a correct checker provably always finds the plant.
  - **The rerun:** a new seed, a new gate script, new outputs. The checker, the target and the evaluation are unchanged.

  This is a criterion change after a failure. It needs Tyler's decision, and independent review if he wants it.

## Points for the reviewer
1. **The record is kept as it happened.** The failed gate is frozen and is not rewritten.
2. **The gate design error is mine.** I did not work through how the "found" rule interacts with the DROP rule at
   shifts where a line holds one published letter.
3. **The pre-registration describes this check as having high power.** Random inputs almost never survive. A K4
   exclusion, if the gate is rerun and passes, would hold only for the documented disks, the published letters as given,
   and the device used as the manual describes (pre-registration §6).
