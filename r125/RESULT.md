# R125 result (Claude Code, 29 Nov 2026): GATE NO-GO. Both positive controls fell short of 90/97 letters, so K4 was not run (stop condition 1; awaiting review)

**Mode:** BLIND, registered as P17. **No K4 input was read:** `r125/k4/` does not exist, and nothing is recorded about
K4. **Independent review: NONE** (audit group C5).

## Plaintext scorecard
1. **Actual K4 agreement:** no K4 plaintext was generated. The current figure is still **R111's 1/24** for the
   pre-selected candidate.
2. **Solver capability:** unchanged from R124. The gate adds two blind development plants.
   - Both put the true cell on top.
   - Neither reached ≥ 90/97 letters: they reached 86 and 84.
3. **Coverage gained:** none.

## What happened
**The gate** (`holdout/GATE.json`, frozen in `holdout/GATE_FROZEN.sha256`) ran S123's full 20-cell search on 4 items.

| Item | True cell | Top cell | Letters right | T | Over θ = −434.95 |
|---|---|---|---|---|---|
| Plant 0, U, *Tom Sawyer* | AZ, L 2, σ −1 | same | **86** (S105 88, QV 86; QV picked) | −436.02 | no |
| Plant 1, G, Carter | KRY, L 4, σ +1 | same | **84** (S105 84; QV failed) | −426.80 | yes |
| Null, random | — | — | — | −459.45 | no |
| Null, shuffle of plant 0 | — | — | — | −464.20 | no |

- **GO needed** both plants on top at their true cell, with ≥ 90 letters right and T ≥ θ, and both nulls below θ.
- **Plant results:** the cells were right, but the letters were not.
- **Nulls:** both behaved.
- **Witnesses:** 0 failures in any search.
- **Run:** the job was COMPLETE in 549 s wall, within its 1,800 s budget.

**Verdict: NO-GO.** As registered, K4 is not run.

**A missed planted positive control is mandatory stop condition 1** (`audit/OPERATING_PROCEDURE_ROLLING.md` §4). The
batch is interrupted for review. No follow-up round is started.

## Why the controls missed (descriptive; after the gate)
**Plant 0** is dialect speech from *Tom Sawyer* ("…YOUREJUSTOLDPIELONGSIDEOWHATIAMOHLORDYLOR").
- Its **true plaintext scores −443.06** under the D4 judge, which is already below θ. So even an exact decryption
  would not have cleared the threshold.
- Both searches stopped at 86–88 letters. The errors are letter-pair confusions, for example H/B, F/P and W/F.

**Plant 1** is Carter text in R118's respelling, containing a Roman numeral ("III").
- S105 reached 84 letters, mapping respelled K back to C.
- The QV search failed in that cell (4 letters).

**The gate's design.** Requiring 2/2 controls at ≥ 90 had substantial failure risk:
- S123's validated blind rate at ≥ 90 was 9/12 in R124's arm F;
- at that rate, two of two pass with probability about 0.56;
- R111's gate required 6/8.

This is a fact about the gate as registered, found after it ran. It is not grounds to change this round.

**What the miss does and does not say:**
- It does **not** show a pipeline fault. The cells were right, the witnesses held, and the nulls were below θ.
- It **does** show that some genuine English, such as dialect, scores below θ. It also shows that the blind
  recovery rate at ≥ 90 is well short of certain.

## What this means
**For K4:** nothing. K4 was not read.

**For S123:** R124's validation stands. These two plants add to its blind record: combined with R124's arm F, 9 of 14
blind plants were recovered at ≥ 90. They also add a known weakness: dialect and roman numerals lower the score of
genuine text.

**Proposed for review** (not started; queue item P18): a re-registered blind K4 run, R126.
- It would have a gate with R111's power: 8 fresh development plants and 4 nulls, GO if ≥ 6/8 plants are recovered on
  top above θ and every null is below.
- It would pre-commit that a second gate NO-GO ends the S123 K4 line pending review.
- The R125 gate plants would not be reused, and θ would stay fixed.
- It would start only after review of this stop.
