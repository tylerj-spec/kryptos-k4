# R132 result (Claude Code, 6 Dec 2026): EXCLUDED. No in-place running key from any of 666 pinned documents (24.85 million letters: the King James Bible, Shakespeare, Milton, every inaugural and 1945–2006 State of the Union address, Brown, webtext, 20 novels, Carter & Mace), forward or backward, under 24 tableau conventions, fits K4's published letters, even with one letter wrong or with an edition shift between the two runs

**Mode:** CRIB_ASSISTED, exact (P25). No solver result is used. The round depends on nothing from S105, S123 or
R102–R105. No decryption was produced.

**Independent review: NONE** (audit group C7).

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24 known-letter agreement, inconclusive
   significance, and no verified K4 plaintext.
2. **Capability:** not a solver round.
3. **Coverage gained:** every in-place running key taken from the 666 pinned documents is excluded for K4 under the
   24 conventions. That includes K1 and K2's own KRYPTOS tableau (VIG with P = C = K = KRY), one wrong letter in
   the window (DROP), and any shift between the runs (RUN1 and RUN2 arms). The scope is below.

## Order of events
Each step was pushed before the next.
1. **Pre-registration** (71fe85d), with the corpus manifest pinned (corpus sha256 `6d687322…c35c2`).
2. **Source** (90bea16): primary `rk132.py` and reference `ref132.py`, plus the gate, target and evaluation scripts.
   CI workflow in 00cdcd4.
3. **Gate: GO**, frozen in 5919547 before any K4 file was read. 666 s wall against a 1,800 s budget; peak 606 MB.
   - **G0:** the corpus rebuilt from the raw files reproduces the registered manifest exactly (666 documents,
     24,853,117 letters).
   - **G1:** all 24 conventions × 676 (plaintext, key) pairs agree between the two implementations, and both
     recover every key letter. K1's 63 letters are reproduced by VIG_KRY_KRY_KRY and by no other convention, in
     both implementations.
   - **G2:** 300/300 plants found with their true convention and direction: 100 EXACT (24/24 at the true place), 100
     DROP (23/24, with the changed index reported exactly), 100 SHIFT (both runs complete, run 2 shifted by 1–3
     letters either way).
   - **G3:** 6/6 plants found in full scans (24 conventions, both directions).
   - **G4:** 0 disagreements between primary and reference on 13 inputs (4 random, 6 plants, 2 edge plants and one
     straddle plant), in the window lists, run-hit lists and 26,000 sampled window counts. The straddle plant's
     window across a document end was reported by neither.
   - **G5** (descriptive): three random inputs reach at most 12, 11 and 10 of 24, with no hits.
4. **K4 target**, run once:
   - started at 5919547;
   - COMPLETE in 440 s wall against a 1,800 s budget, aggregate peak 653 MB;
   - frozen in 8659973 before evaluation.
5. **Evaluation:** 0.25 s, deterministic. CI recomputes it byte for byte.

## Result (`r132/eval/EVALUATION.json`)
**K4: 0 hits of every kind.** The 24 conventions give 24 distinct implied patterns.

| Hit | Rule | K4 | Chance expectation (registered) |
|---|---|---|---|
| EXACT window | 24/24 | 0 | 1.3 × 10⁻²⁵ |
| DROP window | 23/24 | 0 | 7.9 × 10⁻²³ |
| RUN1 | ≥ 12/13 anywhere | 0 | 1.6 × 10⁻⁷ |
| RUN2 | ≥ 10/11 anywhere | 0 | 9.0 × 10⁻⁵ |

**The reference agrees:** identical window and run-hit lists (both empty) and 2,000 sampled window counts with 0
disagreements.

**Descriptive only.** The best window anywhere supplies 10 of the 24 implied key letters (6 windows). The 20
letter-shuffles of K4 reach 10 or 11 (median 10). None of them has a hit. K4 is at chance level.

| Window count | K4 windows (all conventions, both directions) |
|---|---|
| 0–5 | 1,189,610,482 |
| 6 | 242,278 |
| 7 | 25,612 |
| 8 | 2,156 |
| 9 | 154 |
| 10 | 6 |
| ≥ 11 | 0 |

## What this excludes, and what it does not (pre-registration §3)
**Excluded:** K4 as an in-place running key read from any of the 666 pinned documents, forward or backward, with
the 24 published letters at their published positions, under VIG, variant Beaufort or Beaufort with plain alphabet,
cipher alphabet and key numbering each AZ or KRYPTOS-keyed. Also excluded:
- one wrong letter anywhere in the 97-letter window (a mis-carved letter, a wrong published letter, or one
  key-text difference);
- a different edition whose text between the runs is shorter or longer, as long as each run's own 13 or 11 letters
  match with at most one difference.

**Not excluded:**
- other texts, or other editions with two or more differences inside a run;
- text normalised differently (keeping digits or accented letters);
- keys that skip letters, take every n-th letter, or start by another rule;
- other alphabets, autokey or derived keys, transpositions or further layers;
- masks that move or merge published letters;
- two or more wrong published letters inside one run.

## Relation to earlier work
- **Not in the registration, added here:** R70 (L159) checked five named travel and Egyptology texts (two Baedekers,
  Murray, Cook, Budge) exactly, with 6 conventions and routes. None of them is in R132's corpus, so the
  registration's statement that no earlier round checked these 666 documents exactly still holds.
- R59 (L149) is the statistical counterpart for an *unknown* English key text.
- L109, L111 and L114 checked Carter vol. I (an OCR text) exactly at 24/24. R132 adds Carter (`r34/carter_az.txt`)
  with DROP and run arms and 24 conventions.

## Stop conditions
None triggered:
- condition 1: 0 disagreements, and all 300 + 6 plants were found;
- condition 3: 0 hits on K4.
- No threshold changed, no budget was exceeded, and no published letter reached the gate.
