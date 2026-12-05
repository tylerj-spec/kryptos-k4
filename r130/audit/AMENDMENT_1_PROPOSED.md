# R130 Amendment 1: PROPOSED, NOT IN FORCE (Claude Code, 5 Dec 2026). The G4 "found" rule, and a rerun of the gate

**Status.** This is written after the gate's NO-GO, so it is a criterion change after a failure (stop condition 2). It
takes effect only if Tyler approves it. Until then, R130 stands at GATE NO-GO and K4 is not run. The failed gate stays
on record unchanged (`r130/holdout/`, frozen ea0de98).

## 1. What failed
G4 arm B found 239 of 240 corrupted plants under the registered rule. That rule counted a corrupted plant as found if
either:
- (a) its true vector survives exactly; or
- (b) the pair (corrupted letter, true vector, with None for a line the drop leaves empty) survives at DROP.

**The miss** (replayed by `r130/audit/replay_miss130.py` from the gate's own seed):
- **The plant:** shift 2; 2, 11, 10 and 1 published letters on lines 0–3; the corrupted letter is position 73, the only
  letter on line 3.
- **What both implementations report:** one exact survivor, equal to the true vector on lines 0, 1 and 2 (7, 25, 14). On
  line 3 its offset is 22, not 13: the corrupted letter happens to fit a leftover disk at offset 22.
- **Why the registered pair is missing:** the DROP rule (pre-registration §1) keeps a pair only if no exact survivor
  agrees with it on the lines it constrains. The pair (73, (7, 25, 14, None)) constrains lines 0–2 only, and the exact
  survivor agrees there, so the pair is withheld.
- **The checker is not wrong.** With the letter dropped, the true vector matches perfectly, and the reference agrees
  with the primary.

## 2. Proposed rule
Add a third case:
- (c) the corrupted letter is the only published letter on its line, and some exact survivor equals the true vector on
  every other line.

**Claim.** With (a)–(c), a correct checker always finds a corrupted plant.
- The true disk order fits every published letter except j. So the pair (j, true′) has a matching, where true′ is the
  truth with None on j's line if that line is freed.
- The pair is withheld only if an exact survivor E agrees with true′ on true′'s constrained lines.
  - If j's line keeps other letters, true′ is the whole true vector, so E is the true vector: case (a).
  - If j's line is freed, E equals the truth on every other line: case (c).

So the rule cannot miss unless the checker errs. Arm A has no line with a single published letter, and its 300/300
already reflects that.

**Which shifts it touches.** Four arm-B shifts have a line with one published letter:
- s = 2 (position 73);
- s = 3 (position 21);
- s = 11 (position 63);
- s = 17 (position 33).

## 3. Effect on K4 verdicts: none
- The DROP rule withholds a pair only when an exact survivor exists.
- An exact survivor already makes its cell SURVIVORS, which is stop condition 3.
- So an EXCLUDED or EXCLUDED_EXACT verdict never depends on this rule.

The amendment changes how the gate scores plants. It does not change what the checker decides.

## 4. Proposed procedure if approved
1. **Commit this amendment as in force** before any new gate run.
2. **One new script, `r130/gate130_a1.py`.** It is identical to `gate130.py` except for:
   - rule (c) in G4;
   - the new seed 1300902;
   - output paths under `r130/holdout/A1/`.

   The checker (`m94_130.py`, `ref130.py`), the target and the evaluation are unchanged.
3. **A new source manifest**, `r130/SOURCE_A1.sha256`.
4. **The new gate run:** under the same budget, then freeze it.
5. **Only on its GO**, the target as registered.

## 5. Alternatives
- **B. Report every DROP pair, with no extension filter.** This changes both implementations, so it needs new source
  and a new gate. It is not recommended: it adds no decision power, and it makes survivor lists longer.
- **C. Stop R130 at NO-GO.** This forgoes an exact test with very high power on clean inputs. The gate measured:
  - arm A: 0 exact and 1 DROP survivor in 10,000 random inputs;
  - arm B: 0 exact and 3 DROP in 2,000 random inputs, over all 24 shifts.

**Recommendation: A, with independent review of this note before the rerun** if Tyler wants it. It mirrors the
R125 → R126 history: a gate criterion was revised after a failure, and the revision and the failed run are both kept.
