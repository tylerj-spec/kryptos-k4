# R134 pre-registration (Claude Code, 6 Dec 2026): an exact in-place running-key check of K4 against 24 named texts for three priors (Berlin, Egypt and the CIA) and the sculpture's own K1–K3 text, with R132's unchanged scanner (P29)

**Mode: CRIB_ASSISTED, EXACT.** The round outputs verdicts, counts and hit records. Nothing here feeds a blind search.

**Approval.**
- **Tyler, 6 Dec 2026,** on the three open decisions (K5 intake, method-verification protocol, named-text list):
  "Do all 3". The choice of texts was delegated to Claude Code.
- **Tyler's standing authorization (6 Dec 2026):** routine research, testing, code changes, pull requests and merges
  under the established safeguards; "The priority remains finding a reproducible K4 plaintext".
- **The 5 Dec 2026 workflow:** no K4 search may depend on S105, S123, R102–R105 or any other unverified solver
  claim. This round depends on none of them.

**Independent review: NONE** (one model). Audit group C7.

**Dependencies.** None on any earlier experiment's result. The round uses:
- R132's primary and reference scanners, **unchanged**, imported from `r132/`: `r132/rk132.py` (sha256
  `ce58caae…0951a678`) and `r132/ref132.py` (`a2de1a95…53c41f46`), as pinned in `r132/SOURCE.sha256`;
- the K4 ciphertext (`r39/ic_gate/k4_ciphertext.txt`) and the published-letter literal (`r73/sealed/reveal_k4.py`,
  `CLUES`), read only by the target after the gate's freeze;
- `audit/run_bounded_agg.py`;
- R59's GITenberg URL pattern and Gutenberg body rule (`r59/corpus/build_corpus.py`), and R70's archive.org pins and
  normalisation rule (`r70/corpus/fetch_sources.py`, `r70/corpus/normalize.py`; the rule is restated in
  `r134/corpus134.py`).

## Plaintext scorecard
1. **K4 agreement:** no plaintext is generated. Any hit is stop condition 3 (§7). The confirmed position is unchanged:
   5/24 known-letter agreement, inconclusive significance, and no verified K4 plaintext.
2. **Capability:** not a solver round.
3. **Coverage:** a running key read in place from any of 24 named, pinned documents, forward or backward, under 24
   tableau conventions, with one-wrong-letter and edition-shift arms.

## 1. The hypothesis
Exactly R132's (`r132/PREREGISTRATION.md` §1), with R134's corpus:
- **Key:** the key letter at K4 position i (0-based) is T[o + i], where T is one corpus document read forward or
  backward and the 97-letter window lies inside the document.
- **Encipherment:** VIG, VARB or BEAU, with plain alphabet, cipher alphabet and key numbering each AZ or KRY
  (`KRYPTOSABCDEFGHIJLMNQUVWXZ`): **24 conventions.**
- **The check:** the 24 published letters imply 24 key letters per convention; conventions implying the same letters
  are merged into patterns. For each pattern and direction, the scanner counts how many implied letters every
  97-letter window supplies, and how many of run 1's 13 and run 2's 11 every 13- and 11-letter span supplies.

| Hit | Rule |
|---|---|
| **EXACT window** | 24/24 |
| **DROP window** | 23/24 (one wrong published letter, one mis-carved ciphertext letter, or one key-text difference) |
| **RUN1** | ≥ 12 of 13 in a 13-letter span inside one document |
| **RUN2** | ≥ 10 of 11 in an 11-letter span inside one document |

The run arms cover an edition whose letters between the two runs differ from the pinned text (an insertion, deletion
or OCR slip), and up to one differing letter inside a run.

## 2. The corpus (pinned; named texts chosen for the priors, not from K4)
`r134/corpus134.py` builds 24 documents and verifies every source hash. `r134/data/CORPUS_MANIFEST.json` records each
document's id, letter count and the sha256 of its letters. **8,963,580 letters; corpus sha256
`05c216380145561753ebfcd4d0ac82facf8f6efa3e4fc000d3aba4ca1c4233d7`.**

| Prior | Document | Source and pin | Letters |
|---|---|---|---|
| Berlin | J. F. Kennedy, "Ich bin ein Berliner", 26 June 1963 | Wikisource, oldid 15171453 | 2,825 |
| Berlin | R. Reagan, remarks at the Brandenburg Gate, 12 June 1987 | Wikisource scan pages 2–13 of "Ronald Reagan's Berlin Wall Speech" (page oldid 15443208), each pinned by oldid | 12,898 |
| Berlin | G. H. W. Bush, Proclamation 6346, 3 Oct 1991 (German-American Day; names the opening of the Berlin Wall in November 1989) | Wikisource, oldid 11574169 | 3,126 |
| Berlin | Baedeker, *Berlin and Its Environs*, 1912 | archive.org OCR (R70's pin) | 517,144 |
| Egypt | G. Elliot Smith, *Tutankhamen and the Discovery of His Tomb*, 1923 | Gutenberg 59783 | 102,028 |
| Egypt | Carter and Mace, *The Tomb of Tut·ankh·Amen* vol. II, 1927: two independent scans | archive.org OCR (US scan; Digital Library of India scan) | 351,185 and 335,647 |
| Egypt | Carter, *The Tomb of Tut·ankh·Amen* vol. III, 1933: two independent scans | archive.org OCR (two Digital Library of India scans) | 260,900 and 261,099 |
| Egypt | Carter's diary (1922), 1923 account and 1924 lecture: the excerpts already in the repository | `archive/2026-10-27_solver_and_carter_excerpts/` | 753, 937, 830 |
| Egypt | A. B. Edwards, *A Thousand Miles up the Nile*, 1877 | Gutenberg 70565 | 849,507 |
| Egypt | Herodotus, *History*, tr. Macaulay, vols. 1 and 2 (Book II is Egypt) | Gutenberg 2707, 2456 | 685,852 and 643,163 |
| Egypt | Lucie Duff Gordon, *Letters from Egypt*, 1865 | Gutenberg 17816 | 551,987 |
| Egypt | A. Weigall, *The Treasury of Ancient Egypt*, 1911 | Gutenberg 16160 | 347,670 |
| Egypt | Baedeker *Egypt and the Sûdân* 1908; Murray's *Handbook for Egypt* 1907; *Cook's Tourists' Handbook for Egypt* 1876; Budge, *The Book of the Dead* 1898 | archive.org OCR (R70's pins) | 1,386,690; 1,977,829; 511,251; 120,736 |
| CIA | Executive Order 12333, *United States Intelligence Activities*, 4 Dec 1981 (in force in 1990) | Wikisource, oldid 4812499 | 37,990 |
| Sculpture | K1–K3 plaintext as published (with Sanborn's K2 correction) | `k4kit/data/k1k3_plaintext.txt`, first 769 letters | 769 |
| Sculpture | K1–K3 ciphertext | `archive/…/cia_k1k3_cipher_drop_q.txt` | 768 |

**Pins.**
- **Wikisource:** the raw wikitext of each pinned revision is committed in `r134/data/wikisource/`, with its sha256 in
  `corpus134.py`. All are US government works or a 1963 presidential speech, in the public domain. The pages were
  read through the normal page endpoint (`index.php?oldid=N&action=raw`), three seconds apart; the Wikimedia API
  refused this client (HTTP 429) and was not used.
- **Gutenberg** files are fetched from GITenberg on raw.githubusercontent.com and checked by sha256.
- **archive.org** OCR files are fetched through the stream page, as R70 did, accepted only if their SHA-1 equals
  archive.org's metadata, and checked by sha256.
- **Repository files** are checked by sha256.

**Normalisation.**
- Gutenberg books: R59's body rule (licence header and footer removed; A–Z only).
- Everything else: R70's rule (Unicode NFKD, upper case, A–Z only). archive.org OCR is kept whole, as in R70: front
  matter, running heads and OCR noise stay in the stream.
- Wikitext first passes through `strip_wikitext()`, a fixed rule:
  - comments, `<noinclude>` blocks (scan-page headers) and references are removed;
  - templates are resolved innermost first: `center`, `UC`, `Sc`, `font-size` and `section` keep their last argument;
    all others (header, licence, audio, shortcut) are removed;
  - category, file and interlanguage links are removed; other links keep their label;
  - magic words and tags are removed, and HTML entities decoded.

**How the list was chosen.**
- Tyler's three priors (Berlin 1989, Egypt 1986, the CIA), plus the sculpture's own text.
- The aim was texts Sanborn could have held in 1989–90 that name those subjects: Berlin speeches and a Berlin guide;
  Tutankhamun and Nile books, Carter's own volumes and excerpts; the order governing CIA activities.
- **Wanted but not obtainable as pinned original text:** the National Security Act of 1947 and the CIA Act of 1949
  (Wikisource has only codified or amended forms), and President Bush's remarks of 9–10 Nov 1989 (not on
  Wikisource).
- Carter and Mace vol. I is not included: L106, L111 and R132 (L220) already checked it.
- **No document is added or removed after this registration.**

## 3. Chance expectation (registered before any K4 contact)
**Under the null,** K4's ciphertext letters are independent and uniform. Then for any fixed span the chance that a
pattern matches it at m given places is 26^−m, whatever the text. Starts: 8,963,580 per direction, 2 directions, at
most 24 patterns, so S ≈ 4.30 × 10^8.
- **EXACT:** S × 26^−24 ≈ 4.7 × 10^−26
- **DROP:** S × 601 × 26^−24 ≈ 2.8 × 10^−23
- **RUN1:** S × 326 × 26^−13 ≈ 5.7 × 10^−8
- **RUN2:** S × 276 × 26^−11 ≈ 3.2 × 10^−5
- **Any hit:** ≈ 3.2 × 10^−5, so every hit is stop condition 3 (§7).

**Covered:** each of the 24 documents as pinned, forward and backward, as an in-place running key under the 24
conventions, with the 24 published letters at their published positions; up to one wrong letter in the full window
(DROP); any edition offset between the runs if each run's own span matches its arm (RUN1, RUN2).

**Not covered:**
- other texts or editions with more than one difference inside a run, or OCR with two or more errors inside a run;
- text that this normalisation changes (for example running heads inside the key span, or letters the rule drops);
- keys that skip letters, take every n-th letter, or start by another rule;
- other alphabets, autokey or other derived keys, and any transposition or further layer;
- masks that move or merge published letters;
- two or more wrong published letters inside one run.

**Relation to earlier work.**
- **R70 (L159):** the five archive.org travel and Budge texts, under 6 conventions (key letter in the plaintext
  alphabet), 21 routes, and an exhaustive full-block check. R134 checks them unrouted under all 24 conventions, with
  the DROP and run arms.
- **L93:** the three Carter excerpts and the K1–K3 ciphertext under fixed alphabets with two key numberings.
- **L16, L19, L126:** K1–K3 as a running key in other models.
- **The other 14 documents** (the two Berlin speeches and the proclamation, Smith, the four scans of Carter vols. II
  and III, Edwards, the two Herodotus volumes, Duff Gordon, Weigall and EO 12333) have not been checked as a running
  key before. The K1–K3 plaintext was (L16, L19); here it is checked under all 24 conventions with the DROP and run
  arms.

## 4. Implementations
- **Primary and reference: R132's, unchanged.** `r132/rk132.py` (vectorised run and window counts) and
  `r132/ref132.py` (pigeonhole `str.find`, tableau lookup), imported from `r132/`. Their sha256 values are in this
  round's PROTOCOL and SOURCE manifests.
- **Corpus loader:** `r134/corpus134.py` (new; registered here).
- **Gate, target and evaluation:** `r134/gate134.py`, `r134/run_target134.py` and `r134/evaluate134.py` are R132's
  scripts with only round-specific constants changed: round name, seeds, paths, the corpus module and its sha256, and
  the scope wording. They are committed in the source commit, before the gate runs.

## 5. Gate (synthetic only; seed 1340901)
R132's gate (`r132/PREREGISTRATION.md` §5), unchanged in every check and threshold, on R134's corpus. It reads no K4
file and no published letter. Its plaintexts are random letters and its keys are corpus windows.
- **G0 corpus:** reproduces `CORPUS_MANIFEST.json` exactly.
- **G1 conventions:** 24 × 676 encipherments and the implied letters of both implementations; K1 reproduced by
  VIG_KRY_KRY_KRY only.
- **G2 plants:** 100 EXACT, 100 DROP and 100 SHIFT plants with the true convention and direction; **300/300**.
- **G3 end-to-end:** 6 plants with all 24 conventions and both directions; all found.
- **G4 implementations:** 13 inputs (4 random, 2 EXACT, 2 DROP, 2 SHIFT, 2 edge and 1 straddle), with identical
  window and run-hit lists and 2,000 sampled window counts each; **0 disagreements**.
- **G5:** descriptive scans of 3 random inputs.

**Verdict.** GO if G0–G4 pass. Any disagreement or missed plant is stop condition 1.

## 6. Target (once, only after the gate's GO and freeze are committed and pushed)
- A full primary scan of K4 with the 24 published letters: 24 conventions, both directions.
- A matched null: 20 shuffles of K4's letters (seed **1340400**), each fully scanned by the primary.
- A full reference scan of K4, compared with the primary's lists, and 2,000 sampled window counts (seed
  **1340500**).

Output: K4's patterns, every window and run hit (document, direction, offset or start, count, conventions,
mismatched indices), K4's window-count histogram and maximum, and the same per shuffle. **No decryption is produced.**

## 7. Evaluation (deterministic; reads only the frozen output and the frozen gate)
- **NO_VERDICT** if the implementations disagree anywhere on K4 (stop condition 1).
- **SURVIVORS** if K4 has any EXACT, DROP, RUN1 or RUN2 hit: **stop condition 3.** The hit records go to Tyler and the
  independent reviewer. Nothing is decrypted, merged as a result or submitted until Tyler decides.
- **EXCLUDED** otherwise, for the scope in §3.
- **Descriptive:** K4's maximum window count and histogram beside the shuffles'.

## 8. Budgets (`audit/run_bounded_agg.py`; one process per job; zero retries)
| Job | Wall | CPU | Memory |
|---|---|---|---|
| Gate | 1,800 s | 3,600 s | 2,048 MiB |
| Target | 1,800 s | 3,600 s | 2,048 MiB |
| Evaluation | 300 s | 600 s | 2,048 MiB |

## 9. Disclosure
Before this registration:
- **The corpus was built and the stripped wikitext inspected.** I read each Wikisource document's start and end and
  searched them for markup words. One residue (`&nbsp;` read as letters in Proclamation 6346) led to the entity rule
  above, before registration.
- **A synthetic smoke test** ran R132's unchanged scanners on this corpus: two random inputs (maximum window counts 9
  and 10; no run hits; identical lists) and one planted window, found at 24/24 by both. A full primary scan took
  about 5.7 s and a reference scan 1.3 s; peak memory was 241 MB.
- **No K4 file or published letter was read.** The K1 worked example in G1 uses K1's published ciphertext and
  plaintext, which are not K4 data.
