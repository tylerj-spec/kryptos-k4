# R130 pre-registration (Claude Code, 5 Dec 2026): the US Army M-94 cylinder with its 25 documented disks. An exact crib check on K4 that depends on no solver result (P21; F4 rank 1)

**Mode: CRIB_ASSISTED, EXACT.** The round outputs verdicts and counts. It decodes only survivors, if any arise. Nothing
here feeds a blind search.

**Approval.**
- **The 5 Dec 2026 workflow:** independent construction research may continue, provided no K4 search depends on S105,
  S123, R102–R105 or any other unverified solver claim.
- **The plan:** P21 in `audit/ROLLING_QUEUE.md`, from the F4 desk catalogue
  (`audit/reviews/F4_HISTORICAL_DEVICES_CATALOGUE_20261205.md`).
- **Sourcing:** Tyler allowed the source hosts on 5 Dec ("They are allowed").

**Independent review: NONE** (one model). New audit group C7.

**Dependencies.** None on any earlier experiment's result. The round uses three infrastructure files only:
- the K4 ciphertext file;
- the published-letter literal;
- `audit/run_bounded_agg.py`.

## Plaintext scorecard
1. **K4 agreement:** no plaintext is generated unless a setting survives. The confirmed position is unchanged: 5/24
   known-letter agreement, inconclusive significance, and no verified K4 plaintext.
2. **Capability:** this is not a solver round.
3. **Coverage:** one historical device family, with its documented key material (§1).

## 1. The device and the hypothesis
### The disks
The disks are pinned in `r130/data/M94_DISKS.txt`, sha256 `97270a0c022dbbb34ef282e846f0a9dc4a264a2cc2f76f563d3287b53d7541f5`.
How they were sourced and checked is in `r130/data/SOURCES.md`:
- **Two transcriptions, compared letter by letter:**
  - the Crypto Museum table;
  - Jerry Proc's table (credited to George Mace).
- **They differ in 2 of 650 letters.** Both are errors in the Crypto Museum table, which leave two of its rows that are
  not permutations.
- **Two US Army manuals settle both differences.** The worked examples in the 1931 Basic Field Manual Vol. IV and in
  FM 24-5 (1939) fit the pinned set in all 202 letter pairs. The only misfits under the uncorrected table fall exactly
  on the two corrected letters.

### Encryption, as in FM 24-5 (1939, paras 53–54)
- The disk order σ puts disk σ(k) in slot k, for k = 0..24.
- The message is cut into lines of 25 letters.
- Line ℓ is set on the cylinder, and the cipher is read from the row g_ℓ steps away:

      c = D[(pos_D(p) + g_ℓ) mod 26]

  where D is the disk in that slot.
- The manual allows any of the 23 visible cipher rows, and a different row for each line.
- **The search allows every g_ℓ in 0..25**, a superset of the manual's choices. Any exclusion is therefore at least as
  strong as one over the manual's rows alone.

### The two arms
| Arm | Message position i sits at | Lines and offsets | Reading |
|---|---|---|---|
| **A** (primary, the manual's procedure) | slot i mod 25, line ⌊i/25⌋ | The published letters lie in lines 0, 1 and 2, on 21 slots (0–8 and 13–24). Slots 21–23 carry two letters each. 26³ = 17,576 offset vectors | K4 is a whole M-94 message |
| **B** (start shift s = 1..24) | global index i + s | 2 or 3 lines hold published letters. Each shift is a separate cell, 24 cells | K4 is a contiguous part of a longer M-94 message that began s letters earlier |

### The exact check (per cell)
- **Survival.** An offset vector survives if the slots that hold published letters can take **distinct** disks with
  every published letter enciphered correctly. Disk d fits slot k when, for every published letter p at that slot with
  ciphertext c, the step from p to c on d equals the offset of that letter's line.
- **DROP.** A (dropped letter, offset vector) pair survives with one published letter removed. If that leaves a line
  with no published letter, its offset is None. A pair is kept only if no exact survivor agrees with it on the lines it
  constrains.
- **Unconstrained slots** take the remaining 4 disks in any order. They do not affect survival.

## 2. Implementations
1. **The primary (`r130/m94_130.py`)** works offset-first:
   - it precomputes bitmasks of the disks that fit each letter at each offset;
   - it walks the offset vectors line by line, pruning a partial vector once its closed slots are empty (more than one
     empty slot at DROP, since one drop repairs one slot only);
   - it finishes with an augmenting-path bipartite matching.
2. **The reference (`r130/ref130.py`)**, written separately and sharing no code, works disk-first:
   - it walks the constrained slots line by line and tries every unused disk;
   - it finds a line's offset by trying all 26 rows on the first disk placed in that line, and checks each later slot by
     enciphering directly;
   - it records every complete assignment's vector, and repeats the search with each published letter removed for
     DROP.
3. **The primary's unpruned mode** walks the full product of offsets.
4. **A brute force** for tiny devices (§3, G6).

**Disclosure.** Before this registration, a synthetic-only prototype of both implementations was run. It read no K4 file
and no published letter, and was used only to size the budgets and the gate. On 40 synthetic cases the three walks
agreed, and every plant was found. The source committed after this file is that prototype, finalized.

Survivors keep complete key material (Procedure Amendment 1):
- the shift s and the offset of every constrained line;
- the dropped letter, if any;
- every disk-to-slot matching up to 50, and the total count up to 10,000;
- the decryption at the determined positions under the first matching.

## 3. Sealed gate (`r130/gate130.py`; synthetic only, reads no K4 file and no published letter)
- **Seed:** 1300901.
- **Published positions:** only the 24 indices 21–33 and 63–73, used as protocol constants.
- **Plants:**
  - a uniform random 97-letter plaintext;
  - a uniform random order of the 25 pinned disks;
  - an offset per line uniform in 1..25 (the manual never uses the plaintext row);
  - the plaintext letters at the 24 positions play the published letters.
- **Corruption:** one cipher letter at a random published position is replaced by a different random letter.
- **A corrupted plant is found** if its true vector survives exactly, or (its corrupted letter, its true vector) survives
  at DROP, with None for a line the drop leaves empty.

| Check | What | Pass |
|---|---|---|
| G0 disks | The file matches its pinned hash. 25 distinct permutations of A–Z, each starting at A, labelled 1–25 and B–Z | exact |
| G1 manuals | The numerical key from CHINESELAUNDRY, by the manuals' procedure, equals the printed key. Every example line (1931: 5, 1939: 4) is reproduced under the pinned disks at **exactly one** offset in 0..25 | 9 of 9 |
| G1b provenance | With the Crypto Museum table as printed (`SOURCE_TABLES.json`), exactly 3 example pairs fail. Each involves the letter missing from that disk, and under the pinned set each fits at a corrected cell | exact |
| G2 plants, arm A | 300 plants with s = 0. The true vector is among the exact survivors | 300 of 300 |
| G3 plants, arm B | 10 plants per shift, 240 in all. The true vector is among the exact survivors of its own shift | 240 of 240 |
| G4 one wrong letter | 300 corrupted arm-A plants and 240 corrupted arm-B plants | all found |
| G5 implementations | Arm A: 30 plants, 30 corrupted plants and 30 random inputs. Arm B: one of each per shift (72). The primary (pruned), the primary (full product) and the reference give identical exact and DROP sets | 0 disagreements |
| G6 brute force | 40 tiny devices: 6 random disk permutations, lines of 4, s in 0..3, 12-letter messages, 5 published positions in two lines (sometimes a single letter in one line, so that DROP frees it); half planted (offsets 1..25), half random. A brute force over every injective slot-to-disk map and every offset vector, for the full set and with each letter removed, under the same extension rule. Primary (both modes), reference and brute force agree | 0 disagreements |

**GO** if G0–G6 all pass. Otherwise **NO-GO**, and K4 is not touched.

**G7, descriptive, not part of GO:** random 97-letter inputs with random letters at the 24 positions:
- 10,000 for arm A;
- 2,000 for arm B (all 24 shifts each).

It gives the share of inputs with at least one exact survivor and with at least one DROP survivor. **Power bars:**

| Arm | Exact | DROP |
|---|---|---|
| A | ≤ 1% | ≤ 5% |
| B (any shift) | ≤ 5% | ≤ 25% |

An arm that fails its bar is reported as LOW_POWER. Its exclusions stay exact, but a survivor in it would not be
evidence.

**Budget:** 1,800 s wall / 3,600 s CPU / 2,048 MiB, one process.

## 4. Target (`r130/run_target130.py`; only after the gate's GO and its freeze are pushed)
- **Input:** K4, `r39/ic_gate/k4_ciphertext.txt` (sha256 2797de14…).
- **Published letters:** the `CLUES` literal in `r73/sealed/reveal_k4.py` (sha256 63121cea…), 24 letters.
- **Checks:**
  - arm A and every arm-B shift, exact and DROP, by both the primary and the reference;
  - their sets must be identical.
- **Matched null:**
  - 10,000 letter-shuffles of K4 (seed 1300400, distinct, not K4 itself), with the published letters at their
    positions;
  - the primary checks arms A and B, exact and DROP;
  - the reference re-checks the first 100 shuffles.
- **Outputs, frozen before evaluation:**
  - `r130/k4/AGGREGATES.json`: per cell, the survivor counts and full survivor records; null counts per arm; the null
    cross-check;
  - `r130/k4/FROZEN.sha256`.
- **Budget:** 1,800 s wall / 3,600 s CPU / 2,048 MiB, one process, zero retries.

## 5. Decision (`r130/evaluate130.py`)
**Per cell** (arm A; each arm-B shift):
- **EXCLUDED** if there are no exact and no DROP survivors;
- **EXCLUDED_EXACT** if there are no exact survivors but some DROP survivors;
- **SURVIVORS** if there is any exact survivor.

**Per arm:** the cell verdicts, pooled.

**Stop conditions:**
- **Any survivor, exact or DROP, in any cell** is a possible K4 plaintext: **stop condition 3.**
  - It is reported for independent review with its complete key material, its determined decryption and the matched
    null rate.
  - Nothing is submitted anywhere.
- **Any disagreement** between the implementations on K4 or on the null cross-check is **stop condition 1**, and the
  round gives no verdict.

**The null's role.** It describes how often chance alone produces survivors, as context for any survivor. It does not
change a verdict.

## 6. What this cannot exclude
- **Other disk sets:** the Bazeries 1891 set, Jefferson's own, the Navy CSP-488 if its disks differ, any private set.
- **Other device use:**
  - disks taken in a subset, or lines shorter than 25;
  - disks mounted reversed;
  - a cipher row other than a fixed offset per line;
  - more than one disk order within the message.
- **A further layer:** a transposition, a mask, nulls, or any change to the published letters' positions.
- **Two or more wrong published letters.**

Exclusions hold only for the published letters as given and the disks as pinned.

## 7. Order
1. This file, the manifests, the budgets and the pinned data, pushed alone.
2. Source.
3. The gate, its freeze and GO.
4. The target and its freeze.
5. The evaluation and the result.
