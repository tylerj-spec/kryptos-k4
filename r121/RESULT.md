# R121 result (Claude Code, 29 Nov 2026): R116's 8 open order-2 vectors are genuinely consistent with K4's published letters; every other order ≤ 2 vector stays excluded

**Mode:** crib-assisted, aggregate-only, exclusion-only (P10; Tyler: "Yes, start"). It decodes nothing.
**Independent review: NONE**; this is audit group C4.

## Plaintext scorecard
1. **K4 agreement:** no plaintext was generated. The figure is still R111's 1/24.
2. **Capability:** not a solver round.
3. **Coverage:** order 1 is excluded (unchanged). At order 2, 668 of 676 vectors are excluded, and the 8 open vectors
   are now **decided FEASIBLE**.

## In plain words
**The question.** R116 left 8 rules of the form "each key value = a·(previous) + b·(the one before) + constant"
neither ruled in nor out. They used two unknown alphabets. R121 checked every possible starting state of each rule,
17,576 per rule. For each state it searched exhaustively for two alphabets that make all 24 published letters work.

**The answer.** **All 8 rules are genuinely consistent** with the published letters. Each has 312, 624 or 1,248
consistent states.
- Those counts are exact multiples of 312, the size of the cipher's built-in symmetry: 12 multipliers × 26 shifts.
- So each rule has only **1, 2 or 4 essentially different solutions**.

**Nothing new is ruled out:**
- order 1 stays fully excluded, even with one wrong letter;
- the other 668 order-2 rules stay excluded;
- none of the 198 rules R116 excluded only exactly can now be excluded with one letter dropped.

**This is not a lead.** R115 showed that most random ciphertexts leave some order-2 rules consistent. A consistent
rule is simply one the published letters cannot rule out. Testing these 8 would need a solver that recovers
plaintext with the key structure supplied, and none is validated for this family.

## Results (`k4/AGGREGATES.json`, frozen in abadcf7; `k4/EVALUATION.json`; `k4/CROSSCHECK.json`)
| Vector (a1, a2) | C121 | Feasible key states | Essentially distinct (÷ 312) |
|---|---|---|---|
| (11, 20) | FEASIBLE | 624 | 2 |
| (21, 19) | FEASIBLE | 312 | 1 |
| (21, 6) | FEASIBLE | 1,248 | 4 |
| (22, 7) | FEASIBLE | 312 | 1 |
| (24, 7) | FEASIBLE | 312 | 1 |
| (8, 19) | FEASIBLE | 624 | 2 |
| (8, 6) | FEASIBLE | 1,248 | 4 |
| (9, 20) | FEASIBLE | 312 | 1 |

**The family:**

| Order | Vectors | C121 EXCL | Of which at DROP | FEASIBLE | UNDECIDED | Verdict |
|---|---|---|---|---|---|---|
| 1 | 26 | 26 | 26 | 0 | 0 | **EXCLUDED_DROP** (as R116) |
| 2 | 676 | 668 | 470 (all X115-implied) | **8** | 0 | PARTIAL |

There were no stop flags: no vector X115 excluded turned out FEASIBLE.

**Checks:**
- **Gate run 1 was INCOMPLETE** on its wall budget, because the reference's full state count blew up. It produced no
  verdict and read no K4 input.
- **Amendment 1** added per-state caps with UNDECIDED, and per-state comparisons. It was approved under Tyler's
  standing instruction.
- **Gate run 2 was GO** (197 s):
  - G1: 0/200 true vectors excluded, and 0 wrong-letter plants at DROP;
  - G2: 0 violations; C121 excludes 31 of 138 X115-OPEN vectors on random data;
  - G3: 0 disagreements on 12,602 states.
- **Target:** COMPLETE, 319 s wall, 942 s CPU.
- **Cross-check:** the reference agrees on **all 26,248** compared K4 states, with 0 undecided and 0 disagreements. It
  independently confirms a feasible state for each of the 8 vectors.

**Commits:**
- pre-registration 6f72770;
- source 6d2f3db;
- run 1 INCOMPLETE e42daad;
- Amendment 1 3f5032e;
- gate 33bfdfa;
- K4 freeze abadcf7.

## What this means
- **The order ≤ 2 linear-recurrence family with two free alphabets is now completely decided on K4.**
  - It is excluded except for these 8 vectors.
  - They are consistent with the published letters, with 1–4 essentially distinct key-state classes each.
- **Masking scope:** reading A, and reading B for masks that keep the crib letters' equality pattern.
- **Not covered:**
  - orders 3 and above;
  - recurrences mod 10;
  - nonlinear or restarted keys;
  - two or more wrong letters;
  - transposition layers.
- **A possible next step**, which would need a work order. With a vector and its state class fixed, the key is known
  up to symmetry, so K4 reduces to "two free alphabets with a given key". That is the L90/L112/L138 problem, and
  earlier rounds found it hard to identify at 97 letters. Any attempt would need a validated solver first.
