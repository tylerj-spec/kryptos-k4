# R134 result (Claude Code, 6 Dec 2026): EXCLUDED. No in-place running key from any of 24 named texts for Berlin, Egypt and the CIA, or from K1–K3 themselves (8.96 million letters), forward or backward, under 24 tableau conventions, fits K4's published letters, even with one letter wrong or with an edition shift between the two runs

**Mode:** CRIB_ASSISTED, exact (P29). No solver result is used. The round depends on nothing from S105, S123 or
R102–R105. No decryption was produced.

**Approval:** Tyler, 6 Dec 2026, "Do all 3". The choice of texts was delegated to Claude Code. The round ran under
the standing authorization ("The priority remains finding a reproducible K4 plaintext").

**Independent review: NONE** (audit group C7).

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24 known-letter agreement, inconclusive
   significance, and no verified K4 plaintext.
2. **Capability:** not a solver round.
3. **Coverage gained:** every in-place running key taken from the 24 named, pinned documents is excluded for K4 under
   the 24 conventions. The documents are:
   - Berlin: Kennedy 1963, Reagan 1987, Proclamation 6346, Baedeker's *Berlin* 1912;
   - Egypt: Smith 1923; Carter and Mace vols. II and III, two scans each; Carter's excerpts; Edwards; Herodotus;
     Duff Gordon; Weigall; Baedeker 1908; Murray 1907; Cook 1876; Budge 1898;
   - CIA: Executive Order 12333;
   - the sculpture: the K1–K3 plaintext and ciphertext.

   The exclusion includes K1 and K2's own KRYPTOS tableau (VIG with P = C = K = KRY), one wrong letter in the window
   (DROP), and any shift between the runs (RUN1 and RUN2 arms). 14 of the documents had never been checked as a
   running key before. The scope is below.

## Order of events
Each step was pushed before the next.
1. **Pre-registration** (ec5b7914), with the corpus manifest pinned (corpus sha256 `05c21638…4233d7`) and the raw
   wikitext of the five Wikisource texts committed.
2. **Source** (dbad6019): the gate, target and evaluation scripts, adapted from R132's with only the round constants
   changed. R132's primary `rk132.py` and reference `ref132.py` are imported unchanged; both hashes are pinned in
   `r134/SOURCE.sha256`.
3. **Gate: GO**, frozen in ffd6ea7f before any K4 file was read. 185 s wall against a 1,800 s budget; peak 243 MB.
   - **G0:** the corpus rebuilt from the raw files reproduces the registered manifest exactly (24 documents,
     8,963,580 letters).
   - **G1:** all 24 conventions × 676 (plaintext, key) pairs agree between the two implementations, and both
     recover every key letter. K1's 63 letters are reproduced by VIG_KRY_KRY_KRY and by no other convention, in
     both implementations.
   - **G2:** 300/300 plants found with their true convention and direction: 100 EXACT, 100 DROP and 100 SHIFT.
   - **G3:** 6/6 plants found in full scans (24 conventions, both directions).
   - **G4:** 0 disagreements between primary and reference on 13 inputs (4 random, 6 plants, 2 edge plants and one
     straddle plant), in the window lists, run-hit lists and 26,000 sampled window counts.
   - **G5** (descriptive): three random inputs reach at most 10 of 24, with no hits.
4. **K4 target**, run once:
   - started at ffd6ea7f;
   - COMPLETE in 127 s wall against a 1,800 s budget, aggregate peak 260 MB;
   - frozen in 93f1d304 before evaluation.
5. **Evaluation:** 0.25 s, deterministic. CI recomputes it byte for byte.

## Result (`r134/eval/EVALUATION.json`)
**K4: 0 hits of every kind.** The 24 conventions give 24 distinct implied patterns.

| Hit | Rule | K4 | Chance expectation (registered) |
|---|---|---|---|
| EXACT window | 24/24 | 0 | 4.7 × 10⁻²⁶ |
| DROP window | 23/24 | 0 | 2.8 × 10⁻²³ |
| RUN1 | ≥ 12/13 anywhere | 0 | 5.7 × 10⁻⁸ |
| RUN2 | ≥ 10/11 anywhere | 0 | 3.2 × 10⁻⁵ |

**The reference agrees:** identical window and run-hit lists (both empty) and 2,000 sampled window counts with 0
disagreements.

**Descriptive only.** The best window anywhere supplies 10 of the 24 implied key letters (one window). The 20
letter-shuffles of K4 reach 9–12 (median 10). None of them has a hit. K4 is at chance level.

| Window count | K4 windows (all conventions, both directions) |
|---|---|
| 0–5 | 430,048,913 |
| 6 | 83,029 |
| 7 | 8,654 |
| 8 | 614 |
| 9 | 37 |
| 10 | 1 |
| ≥ 11 | 0 |

## What this excludes, and what it does not (pre-registration §3)
**Excluded:** K4 as an in-place running key read from any of the 24 pinned documents, forward or backward, with the
24 published letters at their published positions, under VIG, variant Beaufort or Beaufort with plain alphabet,
cipher alphabet and key numbering each AZ or KRYPTOS-keyed. Also excluded:
- one wrong letter anywhere in the 97-letter window (a mis-carved letter, a wrong published letter, or one
  key-text difference);
- a different edition whose text between the runs is shorter or longer, as long as each run's own 13 or 11 letters
  match with at most one difference.

**Not excluded:**
- other texts, or other editions with two or more differences inside a run (or OCR with two or more errors inside a
  run);
- text that this normalisation changes: running heads or page numbers inside the key span, or letters the rule drops;
- keys that skip letters, take every n-th letter, or start by another rule;
- other alphabets, autokey or derived keys, transpositions or further layers;
- masks that move or merge published letters;
- two or more wrong published letters inside one run;
- texts on the priors that were wanted but are not pinned here: the National Security Act of 1947, the CIA Act of
  1949, and President Bush's remarks of 9–10 Nov 1989 (pre-registration §2).

## Notes
- **Repeated text raises the gate's "other run hits", not the false-hit rate.** In G3, two plants drew many run
  hits outside the plant:
  - an EXACT plant from Baedeker's *Egypt* 1908 drew 209;
  - a SHIFT plant from one scan of Carter vol. III drew 56.


  `r134/diag/replay_g3.py` replays the gate's random sequence to G3 and locates these hits (output in
  `r134/diag/REPLAY_G3.txt`; it reads no K4 file). Every extra hit is in the plant's own convention and direction:
  the planted key span itself recurs as ordinary text.
  - The Baedeker plant's 11-letter run-2 span is common phrasing. It recurs at 10/11 across 12 Egypt and Berlin
    books: Murray 42, Baedeker 34, Edwards 24 and others.
  - The Carter plant's run-2 span occurs in full 28 times in its own scan and 26 times in the twin scan. The twin
    scan also carries its run-1 span.

  R132's Carter plant did the same (25). This is descriptive. Under uniform ciphertext the chance that a fixed span
  matches is 26^−m whatever the text, so repetition does not raise the registered expectation. It only correlates
  hits. The random gate inputs and the 20 shuffles had no hits.
- **Duplicate scans are intentional.** Each Carter volume enters twice, from independent scans. An OCR slip in one
  scan's key span is then unlikely to repeat in the other.

## Relation to earlier work
- **R70 (L159):** the four archive.org travel books (Baedeker 1908, Murray, Cook) and Budge, under 6 conventions,
  21 routes and a full-block check. R134 checks them unrouted under all 24 conventions with the DROP and run arms.
  Baedeker's *Berlin* 1912 is R70's pin.
- **L93:** the three Carter excerpts and the K1–K3 ciphertext under fixed alphabets with two key numberings.
- **L16, L19, L126:** K1–K3 as a running key in other models.
- **R132 (L220):** the same scanner on 666 general documents, including Carter and Mace vol. I. None of R134's
  documents is in R132's corpus.
- **New here:** the two Berlin speeches and the proclamation, Smith, the four scans of Carter vols. II and III,
  Edwards, the two Herodotus volumes, Duff Gordon, Weigall and EO 12333 (14 documents).

## Stop conditions
None triggered:
- condition 1: 0 disagreements, and all 300 + 6 plants were found;
- condition 3: 0 hits on K4.
- No threshold changed, no budget was exceeded, and no published letter reached the gate.
