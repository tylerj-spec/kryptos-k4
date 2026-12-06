# R135 pre-registration (Claude Code, 6 Dec 2026): a masked running key, exact. K4 as a running key from any of 690 pinned documents with ONE FREE ALPHABET (a monoalphabetic masking of the plaintext, or of the ciphertext), checked against the 24 published letters (P30)

**Mode: CRIB_ASSISTED, EXACT.** The round outputs verdicts, counts and hit records. Nothing here feeds a blind search.
No decryption is produced.

**Approval.**
- **Tyler, 6 Dec 2026:** "I need you to solve it & get a good legit guess with audible process that can withstand
  scrutiny. Do this & make no mistakes." Claude Code chose this round as the best-motivated decidable family not yet
  checked (§1, "Why this family").
- **Tyler's standing authorization (6 Dec 2026):** routine research, testing, code changes, pull requests and merges
  under the established safeguards.
- **The 5 Dec 2026 workflow:** no K4 search may depend on S105, S123, R102–R105 or any other unverified solver
  claim. This round depends on none of them.

**Independent review: NONE** (one model). Audit group C7.

**Dependencies.** None on any earlier experiment's result. The round uses:
- the definitions of the T6-replayed one-free-alphabet kernel `r40/audit/onefree.c` (R40, L134; R42, L136; replay
  `r40/audit/REPLAY_ONEFREE.md`), which the primary kernel extends (§4);
- R132's and R134's corpus loaders and registered manifests, **unchanged** (`r132/corpus132.py`,
  `r132/data/CORPUS_MANIFEST.json`, `r134/corpus134.py`, `r134/data/CORPUS_MANIFEST.json`);
- the K4 ciphertext (`r39/ic_gate/k4_ciphertext.txt`) and the published-letter literal (`r73/sealed/reveal_k4.py`,
  `CLUES`), read only by the target after the gate's freeze;
- `audit/run_bounded_agg.py`.

## Plaintext scorecard
1. **K4 agreement:** no plaintext is generated. Any hit in a decided arm is stop condition 3 (§7). The confirmed
   position is unchanged: 5/24 known-letter agreement, inconclusive significance, and no verified K4 plaintext.
2. **Capability:** not a solver round.
3. **Coverage:** a running key read in place from any of 690 pinned documents, forward or backward, numbered AZ or
   KRYPTOS, with the plaintext alphabet **or** the cipher alphabet free (any of 26!) and the other one of 7 fixed
   alphabets, under all three tableau operations, with a one-wrong-letter arm.

## 1. The hypothesis
**Why this family.**
- Ed Scheidt has described K4's method as involving "masking". The simplest masking is a monoalphabetic substitution
  applied to the plaintext before encipherment, or to the ciphertext after it.
- A running key from a book is the classic non-periodic hand method. It fits K4's lack of periodic structure (L89)
  and its position-preserving clues (`audit/reviews/F5_SOLVABILITY_REVIEW_20261206.md` §4).
- The combination is exactly checkable with 24 letters (§3). It was checked only for the Carter vol. I and K1–K3
  keys (R40, R42) and with keyword alphabets (L141). R132 and R134 checked 690 documents with fixed alphabets only.

**Key.** The key letter at K4 position i (0-based) is T[o + i]. T is one corpus document (§2) read forward or
backward, the 97-letter window lies inside it, and the key number is k = the letter's rank in AZ or in KRY
(`KRYPTOSABCDEFGHIJLMNQUVWXZ`).

**Encipherment, with one free alphabet.**
- **Mode PA (masked plaintext).** The plaintext alphabet is free (any of 26!). Equivalently, any monoalphabetic
  masking of the plaintext followed by any fixed plaintext alphabet. The cipher alphabet A is one of 7 fixed
  alphabets.
- **Mode CA (masked ciphertext).** The cipher alphabet is free (equivalently, any monoalphabetic masking of the
  ciphertext). The plaintext alphabet A is one of the same 7.
- **The 7 alphabets** are R40's: AZ, KRY, PALP, ABSP, ACAKRY, ACAPAL, ACAABS (exactly as in `r40/audit/onefree.c`).
- **Operations:**
  - VIG: c = C[(x + k) mod 26];
  - VARB: c = C[(x − k) mod 26];
  - BEAU: c = C[(k − x) mod 26];

  where x is the plaintext letter's rank in the plaintext alphabet.

**The check** (the kernel's definitions, unchanged from `onefree.c`). At the 24 published positions j:
- **Mode PA:** the value is y_j = A⁻¹(c_j) − k_j for VIG and BEAU, or A⁻¹(c_j) + k_j for VARB. Some plaintext alphabet
  fits iff "published letter p_j ↔ y_j" is a partial bijection.
- **Mode CA:** the value is z_j = A⁻¹(p_j) + k_j for VIG, or A⁻¹(p_j) − k_j for BEAU and VARB. Some cipher alphabet
  fits iff "ciphertext letter c_j ↔ z_j" is a partial bijection.
- **Why two operations suffice:**
  - With a free plaintext alphabet, BEAU's values are VIG's negated, so the two are one check ("VIG|BEAU").
  - With a free cipher alphabet, BEAU's values are VARB's negated ("BEAU|VARB").
  - The gate tests all three operations explicitly (G1).
- **V** = the number of position pairs that violate the bijection: (same value, different letter) + (same letter,
  different value). V = 0 ⇔ consistent.
- **V1** = min over j of (the violating pairs not involving j). V1 = 0 ⇔ the other 23 positions are consistent.

**Settings:** document × direction × start × numbering (2) × alphabet (7) × operation class (2), per mode.

**Hits.**
| Hit | Rule |
|---|---|
| **EXACT** | V = 0 |
| **DROP** | V > 0 and V1 = 0: one published letter wrong, one mis-carved ciphertext letter, or one key-text difference |

**No run arms.** With a free alphabet, a 13- or 11-letter run carries too few constraints: about 48 chance run hits
in mode PA alone. The key text must therefore be contiguous over the whole span of positions 21–73, with at most one
difference (DROP).

## 2. The corpus (pinned; unchanged from R132 and R134)
`r135/corpus135.py` loads R132's 666 documents and R134's 24 documents through their own loaders, unchanged. It
verifies both registered manifests byte for byte and concatenates them in that order.
- **690 documents, 33,816,697 letters,** all longer than 96 letters: 33,750,457 window starts per direction.
- **Settings:** 1,890,025,592 per mode; 3,780,051,184 in all.
- The binary corpus file passed to the kernel is written outside the repository; its sha256 is recorded in the gate
  and the target.
- **What the corpus holds:**
  - R132: the KJV Bible, Shakespeare, Milton, Whitman, every inaugural address and the 1945–2006 State of the Union
    addresses, Brown, webtext, 20 Gutenberg novels, Carter and Mace vol. I.
  - R134: the Berlin, Egypt, CIA and K1–K3 texts.

## 3. Chance expectation (registered before any K4 contact; `r135/power135.py`)
**Under the null,** K4's ciphertext letters are independent and uniform. In mode CA the key values are also treated
as uniform. English keys are not uniform, so these figures are approximations. G5's random inputs and the target's 20
shuffles check them empirically, and §7 recomputes the mode-CA figures for K4's actual ciphertext letter groups.
- **Mode PA:** the labels are the 24 published letters, which fall in 13 groups (four of them single letters).
  - P(V = 0) = (26)₁₃ / 26²⁴ = 7.11 × 10⁻¹⁸.
  - P(V1 = 0) ≤ Σ over j of P(the other 23 are consistent) = 3.75 × 10⁻¹⁵.
- **Mode CA:** the labels (ciphertext letters) and the values are both uniform.
  - P(V = 0) = Σ_k S(24, k)·((26)_k / 26²⁴)² = 1.35 × 10⁻¹² (S = Stirling numbers of the second kind).
  - P(V1 = 0) ≤ 24 × the same sum for 23 positions = 3.52 × 10⁻¹⁰.

| Arm | Expected chance hits over 1,890,025,592 settings | Status |
|---|---|---|
| PA EXACT | 1.34 × 10⁻⁸ | **decided** |
| PA DROP | ≤ 7.09 × 10⁻⁶ | **decided** |
| CA EXACT | 2.54 × 10⁻³ | **decided** |
| CA DROP | ≤ 0.665 | **undecided** (descriptive; compared with the shuffles) |

An arm is **decided** when its registered expectation is ≤ 0.01. A hit in a decided arm is stop condition 3.

**Covered:** each of the 690 documents as pinned, forward and backward, under both numberings, with either alphabet
free and the other one of the 7; the 24 published letters at their published positions; one wrong letter in mode PA.

**Not covered:**
- other texts or editions;
- a key text with an insertion or deletion between positions 21 and 73;
- two free alphabets (no power: L106);
- free alphabets other than one side's, or a masked key text;
- letter-skipping or derived keys;
- transpositions or further layers;
- masks that move or merge published letters;
- two or more wrong published letters (one in mode CA).

**Relation to earlier work.**
- **R40 (L134) and R42 (L136):** the same check (free plaintext alphabet; free cipher alphabet) with the Carter
  vol. I and K1–K3 running keys and chain-addition keys: 0 consistent, min V 6 and 5. The T6 replay reproduced
  both. R135 extends them to 690 documents and adds the DROP arm.
- **L141 (R47):** Carter and K1–K3 keys with a keyword alphabet on one side and a free alphabet on the other.
- **L106:** Carter with two free alphabets: 585 chance passes, no power.
- **R132 (L220) and R134 (L222):** the same documents with fixed alphabets. Every fixed-alphabet EXACT hit there would
  also be an EXACT hit here, under AZ or KRY.

## 4. Implementations
- **Primary:** `r135/onefree135.c`. It is `r40/audit/onefree.c` with the same 7 alphabets, value definitions and V
  tally, plus:
  - keys read from a corpus file (every document, both directions, both numberings, every start with the window
    inside the document);
  - V1 from the same tallies, via the identity V1 = V − max_j inv_j, where inv_j is the violating pairs involving j;
  - hit and minimum lists, and a modulo lookup table.

  Every 997th test is re-counted by brute force over all pairs (V and V1); any mismatch aborts. Built with
  `gcc -O3 -march=native -Wall -Wextra -Werror`.
- **Reference:** `r135/ref135.py` (numpy). It computes the values straight from the definitions and compares every
  pair of positions explicitly, vectorised over windows, to get V, every inv_j and V1. It shares no code with the
  kernel.
- **Agreement standard:** identical setting counts, identical V and V1 histograms, and identical hit lists. A
  prototype of both agreed on a synthetic 2.6-million-letter corpus in both modes: 145,157,320 settings each, with
  identical histograms and hit lists, and a planted setting found (disclosure, §9).

## 5. Gate (synthetic only; seed 1350901; no published letter and no K4 file is read)
- **G0:** both registered corpus manifests are reproduced from the raw files; the combined corpus is 690 documents
  and 33,816,697 letters.
- **G1 (algebra):** 168 single-window plants: 2 modes × 7 alphabets × 3 operations (VIG, VARB, BEAU) × 2
  numberings × 2 seeds. Each is enciphered by an independent encryptor (the cipher equations with a random free
  alphabet), and both implementations must give V = 0 for the true setting under its operation class. **K1 worked
  example:** K1's 63 letters (R134's gate literal, checked against the archived CIA ciphertext file) with the key
  PALIMPSEST on the KRYPTOS tableau must give V = 0 in mode PA (A = KRY,
  VIG|BEAU, KRY numbering) and in mode CA (A = KRY, VIG, KRY numbering), in both implementations.
- **G2 (plants):** 300 plants, each scanned against its whole source document (every setting of its mode) by the
  kernel:
  - 100 EXACT in mode PA, 100 EXACT in mode CA;
  - 100 DROP (50 per mode), each with one checked position corrupted (the published letter in mode PA, the
    ciphertext letter in mode CA).

  Each plant draws a random document, direction, offset, numbering, alphabet, operation (all three), free alphabet
  and plaintext. Its true setting must be listed with the verdict an independent brute-force checker gives it (EXACT,
  or DROP with the corrupted index among the drops).
- **G3 (end to end):** 4 plants (EXACT and DROP, each mode), each scanned against the full corpus in its mode. The
  true setting is found; other hits are counted.
- **G4 (implementations):** kernel versus reference on 4 inputs (2 random; 1 EXACT plant in mode PA; 1 DROP plant in
  mode CA), both modes, over the documents with index ≡ 0 (mod 10). There must be **0 disagreements** in setting
  counts, V and V1 histograms and hit lists. The kernel's self-checks must all pass.
- **G5 (descriptive):** three random inputs scanned against the full corpus in both modes, giving EXACT and DROP
  counts and min V and min V1.
- **GO** iff G0–G4 all pass. Otherwise NO-GO, and stop condition 1.

## 6. Target (once, only after the gate's GO and its freeze are committed and pushed)
`r135/run_target135.py`:
- the K4 ciphertext with the 24 published letters, both modes, kernel, full corpus;
- a **reference re-check of the full K4 scan:** identical setting counts, V and V1 histograms and hit lists in both
  modes, with 0 disagreements;
- 20 K4 letter-shuffles (seed 1350400), kernel, both modes, as a descriptive null.

The output (`r135/k4/AGGREGATES.json`) is frozen in `r135/k4/FROZEN.sha256` before evaluation.

## 7. Evaluation (deterministic; reads only the frozen output and the frozen gate)
`r135/evaluate135.py`:
- **EXCLUDED** if the decided arms (PA EXACT, PA DROP, and CA EXACT unless the conditional check below makes it
  undecided) have 0 hits and the reference agrees. The check is exact, so a true setting inside the coverage cannot
  be missed; the chance figures only bear on how a hit is read.
- **Stop condition 3** if any decided arm has a hit. Hits are listed by setting only; nothing is deciphered, and
  Tyler is told.
- **Stop condition 1** on any disagreement.

**Conditional chance check (mode CA).** The target records only the group sizes of the ciphertext letters at the 24
positions. The evaluation recomputes the mode-CA expectations for those groups, with values still uniform:
- EXACT: (26)_g / 26²⁴ per setting, where g is the number of groups;
- DROP: at most the sum over j of (26)_{g_j} / 26²³ per setting, where g_j is the number of groups without position j.

If the conditional CA EXACT expectation exceeds 0.01, CA EXACT is reported as **undecided**: its hits are compared
with the shuffles instead of triggering stop condition 3, and they are still listed by setting and reported to Tyler.
Mode PA's labels are the published letters, so its figures need no conditioning.

CA DROP is reported as a count against the shuffles. Min V and min V1 are reported descriptively against the
shuffles and against R40's and R42's min V of 6 and 5.

## 8. Budgets (`audit/run_bounded_agg.py`; one job each, up to 4 worker processes; zero retries)
| Job | Wall | CPU (aggregate) | RAM (aggregate) |
|---|---|---|---|
| Gate | 3,600 s | 12,000 s | 4,096 MB |
| Target | 3,600 s | 12,000 s | 4,096 MB |
| Evaluation | 300 s | 600 s | 2,048 MB |

## 9. Disclosure
- Before this registration, the kernel and the reference were prototyped in the scratch directory on a synthetic
  random corpus only: agreement in both modes and one planted setting found. The chance figures were computed by
  `r135/power135.py`, which uses the 24 positions and the published words' letter groups (13 groups) and no K4 file.
- Nothing was read from the K4 ciphertext for this registration.
