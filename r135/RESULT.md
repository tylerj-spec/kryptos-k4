# R135 result (Claude Code, 6 Dec 2026): EXCLUDED. No running key read in place from any of 690 pinned documents (33.8 million letters), forward or backward, fits K4's 24 published letters with one free alphabet: neither a masked (freely substituted) plaintext over any of R40's 7 cipher alphabets, even with one letter wrong, nor a masked ciphertext over any of the 7 plaintext alphabets

**Mode:** CRIB_ASSISTED, exact (P30). No solver result is used. The round depends on nothing from S105, S123 or
R102–R105. No decryption was produced.

**Approval:** Tyler, 6 Dec 2026: "I need you to solve it & get a good legit guess with audible process that can
withstand scrutiny. Do this & make no mistakes." Claude Code chose this family as the best-motivated decidable one not
yet checked. The round ran under the standing authorization.

**Independent review: NONE** (audit group C7).

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24 known-letter agreement, inconclusive
   significance, and no verified K4 plaintext.
2. **Capability:** not a solver round.
3. **Coverage gained:** Scheidt's "masking" combined with the classic running key, at full corpus scale. For every
   97-letter window of the 690 documents that R132 and R134 pinned, the round checked two cases:
   - **Mode PA:** any plaintext alphabet (all 26! of them, equivalently any monoalphabetic masking of the plaintext)
     over any of the 7 cipher alphabets.
   - **Mode CA:** any cipher alphabet (any masking of the ciphertext) over any of the 7 plaintext alphabets.

   Each window was read forward and backward, with the key numbered AZ or KRYPTOS, under Vigenère, variant Beaufort and
   Beaufort. In both modes, no window can produce the 24 published letters at their positions. In mode PA this also
   holds with any one of the 24 positions dropped (one wrong letter). Before this round, the free-alphabet check had
   been run only with Carter vol. I and the K1–K3 keys (R40, R42). R132 and R134 checked the same documents with fixed
   alphabets only.

## Order of events
Each step was pushed before the next.
1. **Pre-registration** (f0f81fa1), pushed alone. It fixed the hypothesis, the corpus (R132's and R134's manifests,
   unchanged), the chance table (`r135/power135.py`), the gate, the budgets and the evaluation rules, including a
   conditional chance check for mode CA. No K4 file was read.
2. **Source** (050ce64c), pinned in `r135/SOURCE.sha256`:
   - **Kernel** (`onefree135.c`): R40's T6-replayed `onefree.c`, keeping its 7 alphabets, value definitions and
     V tally. It adds corpus keys, V1 = V − max_j inv_j and a document-part selector. Every 997th test is re-counted
     by brute force over all pairs.
   - **Reference** (`ref135.py`): numpy, with explicit pairwise comparison and no shared code.
   - **Driver, corpus loader, gate, target and evaluation scripts**, plus a unit test.

   The CI workflow followed (ec0e1c4c).
3. **Gate: GO**, frozen in 01c71d1b before any K4 file was read. 880 s wall and 2,934 s CPU, against 3,600 s and
   12,000 s; aggregate peak 1,210 MB, against 4,096 MB.
   - **G0:** both corpora are rebuilt from the raw files and reproduce their registered manifests byte for byte
     (690 documents, 33,816,697 letters, combined sha256 `809f5c8f…`).
   - **G1:** 168 algebra plants pass in both implementations: 2 modes × 7 alphabets × VIG, VARB and BEAU explicitly ×
     2 numberings × 2. **K1's 63 letters** with key PALIMPSEST give V = 0 in both modes and both implementations. The
     K1 literals match the archived CIA ciphertext and the pinned K1–K3 plaintext. The alphabet tables agree across
     the gate, the reference and the kernel.
   - **G2:** 300/300 plants, each scanned against its whole source document. Every true setting was listed with
     exactly the verdict the gate's own brute-force checker gave it, including V, V1 and the drop list:
     - 100 PA EXACT and 100 CA EXACT;
     - 50 PA DROP and 50 CA DROP. For 9 and 11 of these, the corrupted letter happened to leave the window consistent,
       so the expected and observed verdict was EXACT.
   - **G3:** 4/4 plants found in full-corpus scans (EXACT and DROP in each mode).
   - **G4:** 0 disagreements between kernel and reference over 8 runs (4 inputs × 2 modes, 69 documents, 220,847,480
     settings each), in setting counts, V and V1 histograms and hit lists. Both implementations found both plants.
   - **G5** (descriptive): six random full-corpus scans give 0 hits, min V 4–5 and min V1 1–3.
4. **K4 target**, run once:
   - started at 01c71d1b;
   - COMPLETE in 2,093 s wall and 8,183 s CPU, against 3,600 s and 12,000 s; aggregate peak 1,271 MB;
   - frozen in bbb7c8cd before evaluation.
5. **Evaluation:** 0.25 s, deterministic. CI recomputes it byte for byte.

## Result (`r135/eval/EVALUATION.json`)
**K4: 0 hits in every arm, in both modes.** Each mode has 1,890,025,592 settings. The kernel ran 1,895,731 brute-force
self-checks per mode, all passing. The full reference re-check in both modes gives identical setting counts, V and V1
histograms and (empty) hit lists.

| Arm | K4 hits | Chance expectation, registered (uniform) | Conditional on K4's ciphertext groups | Status |
|---|---|---|---|---|
| PA EXACT (V = 0) | 0 | 1.3 × 10⁻⁸ | — | decided |
| PA DROP (V1 = 0) | 0 | ≤ 7.1 × 10⁻⁶ | — | decided |
| CA EXACT (V = 0) | 0 | 2.5 × 10⁻³ | 1.7 × 10⁻⁷ | decided |
| CA DROP (V1 = 0) | 0 | ≤ 0.67 | ≤ 8.8 × 10⁻⁵ | undecided (registered; descriptive) |

**Conditional check.** K4's ciphertext letters at the 24 positions form 14 groups (sizes 3, eight 2s and five 1s).
The conditional CA EXACT expectation (1.7 × 10⁻⁷) is below the registered 0.01, so CA EXACT stays decided.

**How close K4 comes (descriptive)**, with the 20 shuffles (seed 1350400) for comparison:

| Mode | K4 min V (settings) | Shuffles' min V | K4 min V1 (settings) | Shuffles' min V1 | Shuffles' hits |
|---|---|---|---|---|---|
| PA | 6 (1) | 5–7, median 6 | 4 (4) | 3–4, median 4 | none |
| CA | 5 (2) | 1–7, median 3.5 | 3 (6) | 0–4, median 1 | 0 EXACT; DROP in 4 of 20 (7, 4, 24, 1) |

K4 is no closer to a fit than its own shuffles:
- **Mode PA:** its min V of 6 equals the shuffle median. 4 shuffles come closer, 11 tie and 5 are farther.
- **Mode CA:** its min V of 5 is above the shuffle median of 3.5. 14 shuffles come closer, 4 tie and 2 are farther.

R40 and R42, the smaller free-alphabet checks, reported min V 6 and 5.

## Notes
1. **Mode-CA chance rates are higher than the uniform formula.** Four shuffles had CA DROP hits, 36 in all. The
   registered unconditional bound is ≤ 0.67 per scan. §3 of the pre-registration warned that the uniform-value model is
   an approximation for English keys. Real key letters repeat more often than uniform ones, so chance fits come
   easier. This bears only on how a mode-CA hit would be read. It does not affect the exclusion: the check is exact, so
   a true setting inside the coverage cannot be missed. K4 has no hit in any arm. K4's conditional CA EXACT figure
   (1.7 × 10⁻⁷) would stay below 0.01 even if the model understated it a thousandfold.
2. **G3's extra hit** (diagnostic `r135/diag/replay_g3.py`, output `REPLAY_G3.txt`; synthetic only):
   - The diagnostic replays the gate's random stream, matches the frozen G3 record and rescans.
   - The PA EXACT plant's scan had one other hit: a chance DROP fit in an unrelated document (Herodotus vol. 2), under
     a different alphabet and operation.
   - The plant's random plaintext letters form 17 groups, against 13 for K4's published letters. With 17 groups the
     mode-PA DROP bound is about 0.14 per full scan, against about 7 × 10⁻⁶ for K4's letters. It is not a kernel artefact.
3. **Development before the source commit** used random synthetic inputs only, with development seeds; no K4 file was
   read.
   - Kernel and reference agree over the full corpus in mode PA, and on the 1/10 subset in both modes.
   - A relative-path bug in the driver was found and fixed.
   - Part scheduling was changed to largest first, for load balance.
   - A kernel micro-optimisation gave byte-identical output but no speed-up, and was discarded.
   - Budgets were checked with a dry run under `run_bounded_agg`.

## Scope (what is and is not excluded)
**Excluded for K4:** an in-place running key from any of the 690 documents as pinned and normalised to A–Z, forward
or backward, numbered AZ or KRYPTOS, under VIG, VARB or BEAU, in two cases:
- the plaintext alphabet free and the cipher alphabet one of AZ, KRY, PALP, ABSP, ACAKRY, ACAPAL or ACAABS, with any one
  of the 24 positions allowed to be wrong;
- the cipher alphabet free and the plaintext alphabet one of the same 7.

The 24 published letters are taken at their published positions. This includes:
- every Quagmire I-type system (keyed plaintext alphabet over a straight or KRYPTOS cipher alphabet) whose key number
  is the AZ or KRYPTOS rank of a running-key letter;
- every EXACT and DROP case of R132 and R134. Their 24 conventions use only AZ and KRY alphabets, so each is a
  special case of mode PA here.

**Mode CA with one wrong letter.** The registered CA DROP arm is undecided: a hit there would not be significant. K4
has 0 CA DROP hits, and the check is exact. It follows that no setting in mode CA fits 23 of the 24 positions either.
This is reported descriptively, as registered.

**Not excluded:**
- other texts or editions, or a key text with an insertion or deletion between positions 21 and 73;
- two free alphabets (no power, L106), including Quagmire IV;
- a key numbered by the free alphabet itself, as in the Quagmire II indicator convention. This is a masked key text,
  which is not covered unless that alphabet is one of the 7;
- letter-skipping or derived keys;
- transpositions or further layers;
- masks that move or merge published letters;
- two or more wrong published letters.

## Files
- `r135/PREREGISTRATION.md`, `PROTOCOL.sha256`, `QA_MANIFEST.json`, `power135.py`, `budgets/`
- Source: `onefree135.c`, `ref135.py`, `scan135.py`, `corpus135.py`, `gate135.py`, `run_target135.py`,
  `evaluate135.py`, `audit/tests/test_r135.py` (`SOURCE.sha256`)
- Gate: `holdout/GATE.json`, `GATE_CONSOLE.log`, `GATE_RESOURCE_LOG.json`, `GATE_FROZEN.sha256`
- Target: `k4/AGGREGATES.json`, `k4/FROZEN.sha256`, `TARGET_CONSOLE.log`, `TARGET_RESOURCE_LOG.json`
- Evaluation: `eval/EVALUATION.json`, `eval/EVAL_RESOURCE_LOG.json`
- Diagnostic: `diag/replay_g3.py`, `diag/REPLAY_G3.txt`
- CI: `.github/workflows/r135-masked-running-key.yml`
