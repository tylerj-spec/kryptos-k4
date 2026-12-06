# R133 result (Claude Code, 6 Dec 2026): GATE GO. If K5 shares K4's key letter by letter under any of 24 tableau conventions, and whatever that key is, R59's unchanged solver applied to the K4 − K5 difference stream should detect it and read the published positions. On never-used books: 38/40 planted pairs detected, 40/40 conventions identified, ≥ 10/24 protocol letters in 34/40 plants and 0/40 nulls. The joint K4 + K5 test is registered and waits for K5

**Mode:** BLIND (P26; F5 rank 1). Synthetic only: no K4 file was read and no published letter was used. The round
depends on nothing from S105, S123 or R102–R105.

**Independent review: NONE** (audit group C7).

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24 known-letter agreement, inconclusive
   significance, and no verified K4 plaintext.
2. **Capability (new):** a measured blind attack on two 97-letter English texts enciphered with the same key. It
   needs no knowledge of the key, which may be a hand-made chart or one-time key: exactly the case F5 §2 called
   undecidable from K4 alone.
3. **Coverage:** none yet. With K5, H-DEPTH (`r133/PREREGISTRATION.md` §1) becomes decidable with the power below.

## Order of events
Each step was pushed before the next.
1. **Pre-registration** (d8c3274e), pushed alone, with the six books pinned (`r133/data/BOOKS.json`).
2. **Source** (283dcea6): the primary reduction and a brute-force reference, the book fetcher, the R59 solver runner
   (source unchanged; rebuilt with `g++ -O2`), the gate, target and evaluation scripts, and CI.
3. **Gate: GO**, frozen in 05bbea54. It ran COMPLETE under `audit/run_bounded_agg.py`: 3,485 s wall against
   5,400 s, 13,243 s CPU against 21,600 s, aggregate peak 5,523 MB against 8,192 MB (four solver processes sharing
   the memory-mapped model). The gate evaluation recomputed from the frozen items and results is byte-identical,
   locally and in CI.
4. **Target: not run.** It waits for K5 (§ Next).

## Gate (`r133/holdout/GATE.json`; 40 plants, 20 permutation nulls, 20 independent-key nulls; 320 solver runs)
| Bar | Requirement | Result |
|---|---|---|
| G0 books | six raw files and letter streams match | **pass** |
| G1 algebra | depth reduction = brute force | **pass:** 0 disagreements in 24 × 676 cells; 240/240 end-to-end encipherments |
| G2 detection | ≥ 28/40 above every null | **38/40** (95%; Wilson 95% CI 84–99%) |
| G3 convention | ≥ 28/40 | **40/40** |
| G4 recovery | pair-correct ≥ 60/97 in ≥ 20/40 | **22/40** (median 62; range 32–85) |
| G5 agreement | ≥ 10/24 in ≥ 24/40 plants and ≤ 1/40 nulls | **34/40 plants, 0/40 nulls** (null maximum 4) |
| G6 witnesses | 0 invalid | **0** of 320 runs |
| G7 null calibration | ≤ 4 of 20 independent-key nulls above the permutation-null maximum | **1** |

**Descriptive.**
- **Scores.** Plants scored −273.4 to −320.8 (median −293.7), nulls −313.2 to −332.2. The two kinds of null
  overlap: permutation nulls −315.0 to −327.5, independent-key nulls −313.2 to −332.2. The two undetected plants
  (−313.7 and −320.8) both had pair-correct 33.
- **The key type does not matter, as the algebra says:** median pair-correct was 57 with uniform keys, 62 with English
  keys and 66 with periodic keys.
- **Protocol-position agreement** is higher than overall recovery, because the two contiguous runs of 13 and 11 letters
  are read as words. 12 plants reach ≥ 10/24 with pair-correct below 60; 18 reach ≥ 20/24 and 5 reach 24/24. Every
  null scores 1–4.
- **The joint registered outcome** (detected **and** ≥ 10/24) holds for 34/40 plants (85%; CI 71–93%).

## What this means for K4
- **If K5 is released and shares K4's key in place,** the registered joint test should reach DEPTH SIGNAL with about
  85% probability. On the gate's evidence, a reading at ≥ 10/24 that came from no depth at all is not expected (0/40
  nulls).
- **The target's own score rule is slightly stricter than the gate's.** K4 + K5 must beat all 100 K5 permutations,
  where each plant here had to beat 40 pooled nulls. 39/40 plants beat the 20 permutation nulls alone.
- **NO DEPTH SIGNAL** would then count against H-DEPTH with about 95% power for detection.
- **This is the only route the project has found that can read K4 if its key is not derivable**, as with Sanborn's
  "coding charts" or a one-time key. It needs K5.

## Limits (as registered, §7)
- Not covered:
  - a key shared with an offset;
  - a transposition of either text, unless undone first;
  - different conventions for the two texts, or other alphabets;
  - non-English or masked plaintext (R118);
  - nulls or a length other than 97;
  - a partly shared key.
- **The plaintexts were 19th- and early 20th-century prose.** K4 and K5 may differ in style; R59's development
  record showed similar power on other books.
- **Recovery is partial.** The median plant had 62/97 letters right. A real DEPTH SIGNAL would give a partial
  reading, to be completed and verified as the registration requires (exact re-encryption, different-model review,
  Tyler's decision).

## Next
- **K5 intake.** The target needs K5's ciphertext and the additive provenance addendum `r133/k5/K5_PROVENANCE.md`. Under
  the research charter, K5's release status has deliberately not been looked up. How the project learns of K5's
  release, without exposure to any leaked K4 plaintext, is Tyler's decision.
- **Until then nothing in R133 touches K4.** The pre-registered target runs unchanged, and Claude Code tells Tyler
  before it runs.

## Stop conditions
None triggered:
- G1 had 0 disagreements and there were 0 invalid witnesses;
- no threshold, seed, book or parameter changed;
- no K4 or published-letter contact;
- the budgets were met.
