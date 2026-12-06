# R132 pre-registration (Claude Code, 6 Dec 2026): an exact in-place running-key check of K4 against a pinned 24.85-million-letter corpus of famous English texts, with 24 tableau conventions and one-wrong-letter and edition-shift arms (P25)

**Mode: CRIB_ASSISTED, EXACT.** The round outputs verdicts, counts and hit records. Nothing here feeds a blind search.

**Approval.**
- **Tyler, 6 Dec 2026:** standing authorization for routine Kryptos research, testing, code changes, pull requests and
  merges, under the established safeguards; "The priority remains finding a reproducible K4 plaintext".
- **The 5 Dec 2026 workflow:** independent construction research only. No K4 search may depend on S105, S123,
  R102–R105 or any other unverified solver claim. This round depends on none of them.

**Independent review: NONE** (one model). Audit group C7.

**Dependencies.** None on any earlier experiment's result. The round uses:
- the K4 ciphertext (`r39/ic_gate/k4_ciphertext.txt`);
- the published-letter literal (`r73/sealed/reveal_k4.py`, `CLUES`);
- `audit/run_bounded_agg.py`;
- R59's pinned source lists and Gutenberg body rule (`r59/corpus/build_corpus.py`: file names and sha256 only), and
  the Carter & Mace letters already in the repository (`r34/carter_az.txt`).

## Plaintext scorecard
1. **K4 agreement:** no plaintext is generated. Any hit is stop condition 3 (§7). The confirmed position is unchanged:
   5/24 known-letter agreement, inconclusive significance, and no verified K4 plaintext.
2. **Capability:** not a solver round.
3. **Coverage:** a running key read in place from any of 666 pinned documents, forward or backward, under 24 tableau
   conventions (§1, §2).

## 1. The hypothesis
**Key.** The key letter at K4 position i (0-based, i = 0–96) is T[o + i], where T is one corpus document (§2) read
forward or backward (the document's letters reversed), and o is a window offset with the 97-letter window inside
the document.

**Encipherment.** For plaintext letter p and key letter k, with P, C and K each either AZ (the standard alphabet) or
KRY (`KRYPTOSABCDEFGHIJLMNQUVWXZ`) and ranks taken in them:
- **VIG:** c = C[(P(p) + K(k)) mod 26];
- **VARB** (variant Beaufort): c = C[(P(p) − K(k)) mod 26];
- **BEAU** (Beaufort): c = C[(K(k) − P(p)) mod 26].

That gives **24 conventions**: 3 operations × plain alphabet P × cipher alphabet C × key numbering K. K1 and K2's
own method, the KRYPTOS tableau, is VIG with P = C = K = KRY. As a worked example, it reproduces K1's 63 letters from
its plaintext and the key PALIMPSEST, and no other of the 24 conventions does. The gate checks this (G1).

**Implied key.** Under each convention the 24 published letters (positions 21–33 and 63–73) imply 24 key letters
uniquely: k = C(c) − P(p) for VIG, P(p) − C(c) for VARB, and C(c) + P(p) for BEAU, mod 26, read in K. Conventions
that imply the same 24 letters are merged into one **pattern**.

**The check.** For each pattern, each direction and each start in the corpus:
- **Window count:** how many of the 24 implied letters the 97-letter window at offset o supplies (run 1 at
  o + 21 … o + 33, run 2 at o + 63 … o + 73).
- **Run counts:** how many of run 1's 13 letters a 13-letter span supplies, and how many of run 2's 11 letters an
  11-letter span supplies, at every start, regardless of the other run.

**Hits.**
| Hit | Rule |
|---|---|
| **EXACT window** | window count 24/24 |
| **DROP window** | window count 23/24: one published letter wrong, or one mis-carved ciphertext letter, or one key-text difference |
| **RUN1** | ≥ 12 of 13 in a 13-letter span inside one document |
| **RUN2** | ≥ 10 of 11 in an 11-letter span inside one document |

The run arms cover a key text whose edition differs from the corpus's between the two runs (inserted or deleted
letters, different spelling or punctuation), so that the two runs sit at a different distance from 42, and a key
text where up to one letter in a run differs.

## 2. The corpus (pinned; generic text only)
`r132/corpus132.py` builds 666 documents and verifies every source hash. `r132/data/CORPUS_MANIFEST.json` records
each document's id, letter count and sha256 of its letters. **24,853,117 letters; corpus sha256
`6d6873224f32dbdfa2017fe0a266696129d4e0497f16265ab3a9ad9644ec35c2`.**

| Source (sha256-pinned by R59, except Carter) | Documents | Letters |
|---|---|---|
| 20 Project Gutenberg novels (R59's `BOOKS`: Moby-Dick, A Tale of Two Cities, Sherlock Holmes, Great Expectations, Dracula, Huckleberry Finn, Jane Eyre, Emma, Little Women, Wuthering Heights, Sense and Sensibility, Alice, Pride and Prejudice, Frankenstein, Tom Sawyer, Dorian Gray, War of the Worlds, Treasure Island, Heart of Darkness, The Time Machine), body only | 20 | 9,531,396 |
| Carter & Mace 1923, vol. I (`r34/carter_az.txt`, sha256 `6761a507…3f13ee0`) | 1 | 282,924 |
| NLTK Brown corpus (500 samples, 1961 American English, tags removed) | 500 | 4,745,928 |
| NLTK webtext (Firefox forum, Monty Python and the Holy Grail script, overheard quotes, Pirates of the Caribbean script, personal ads, wine reviews) | 6 | 1,307,202 |
| NLTK inaugural addresses (1789–2009) | 60 | 665,532 |
| NLTK State of the Union addresses (1945–2006) | 65 | 1,663,115 |
| NLTK Gutenberg selection (King James Bible; Shakespeare's Julius Caesar, Hamlet and Macbeth; Paradise Lost; Leaves of Grass; Blake's poems; three Chesterton books; Bryant, Burgess, Edgeworth, Persuasion); the 4 members that duplicate novels above are skipped as in R59 | 14 | 6,657,020 |

**Normalisation:** upper-case, keep A–Z only. Brown's `word/tag` tokens keep the word. Gutenberg books keep R59's
body (licence headers removed).

**Why these texts.** They are the large, freely pinned English texts already used by the project, and they include the
classic candidates for a famous key text: the King James Bible, Shakespeare, Milton, every inaugural address
(1789–2009) and State of the Union address (1945–2006), and the Carter book that K3 quotes. They are not chosen from K4 in any way. No document is added or
removed after this registration.

**Raw files** are downloaded by `corpus132.py fetch RAW_DIR` from raw.githubusercontent.com into a directory outside
the repository, and every run verifies them against the pinned hashes before use.

## 3. Chance expectation (registered before any K4 contact)
**Under the null,** K4's ciphertext letters are independent and uniform. Then every pattern letter is uniform, and
for any fixed corpus span the chance that a pattern matches it at m given places is 26^−m, whatever the corpus's
letter frequencies are. So the expected number of chance hits is exact as an average over K4, and linear sums give
an upper bound over the 48 pattern-directions:
- starts: about 24.85 × 10^6 per direction, 2 directions, at most 24 patterns, so S ≈ 1.19 × 10^9;
- **EXACT:** S × 26^−24 ≈ 1.3 × 10^−25;
- **DROP:** S × (24 × 25 + 1) × 26^−24 ≈ 7.9 × 10^−23;
- **RUN1:** S × (13 × 25 + 1) × 26^−13 ≈ 1.6 × 10^−7;
- **RUN2:** S × (11 × 25 + 1) × 26^−11 ≈ 9.0 × 10^−5.

**Total, any hit:** ≈ 9.0 × 10^−5. A hit of any kind is therefore significant at that level under the null, which is
why every hit is stop condition 3 (§7).

**What a verdict covers, and what it does not.**
- **Covered:** each of the 666 documents as pinned, forward and backward, as an in-place running key under the 24
  conventions, with the 24 published letters at their published positions; up to one wrong letter in the full
  window (DROP); and any edition offset between the runs, if each run's own span matches its arm.
- **Not covered:**
  - other texts, other editions with more than one difference inside a run, or text with letters kept that this
    normalisation drops (digits, accented letters);
  - keys that skip letters inside a run (null-skipping), or take every n-th letter, or start mid-word by another
    rule;
  - other alphabets than AZ and KRY, autokey or other key derivations, and any transposition or further layer;
  - masks that move or merge published letters (F1's masking scope);
  - two or more wrong published letters inside one run.

**Relation to earlier work.**
- **R59 (L149; STAT):** a blind solver found no sign of an English running key from an *unknown* text. Its
  power was about 80% and it is a statistical result. R132 instead asks an exact question about *named* texts.
- **L109, L111, L114 (EXACT):** Carter vol. I (OCR text), with 12 conventions and two key numberings, was excluded at
  24/24 and searched blind. R132 adds Carter only as one of 666 documents, with DROP and run arms.
- No earlier round checked the KJV, Shakespeare, Milton, the inaugural or State of the Union addresses, Brown,
  webtext or these novels as an in-place running key exactly.

## 4. Implementations
- **Primary, `r132/rk132.py`.** The corpus as one numpy array of letter codes per direction (each document reversed
  where it stands for the backward direction). For each pattern, run counts at every start by 13 or 11 vectorised
  comparisons; the window count is r1[o + 21] + r2[o + 63], masked where the window crosses a document end.
- **Reference, `r132/ref132.py`,** written separately:
  - implied letters by brute force over 26 key letters with a tableau lookup, asserting uniqueness;
  - the corpus as Python strings with `|` between documents;
  - run hits by the pigeonhole rule (a span with at most one mismatch contains one half of the run exactly), found
    with `str.find` and verified letter by letter;
  - window hits as pairs of run hits 42 apart whose window lies inside the document.
- **Corpus loader, `r132/corpus132.py`,** shared by both. It is checked against the registered manifest (G0) and by
  hash on every run.

## 5. Gate (synthetic only)
The gate reads no K4 file and no published letter. Its plaintexts are random letters. Its keys are corpus windows.
Seed **1320901**.

| Check | Requirement |
|---|---|
| **G0 corpus** | `corpus132.documents` on the raw files reproduces `CORPUS_MANIFEST.json` exactly (every row, total and corpus sha256) |
| **G1 conventions** | For all 24 conventions and all 26 × 26 (plaintext, key) pairs: the primary's encipherment equals the reference's tableau lookup; the primary's and the reference's implied letters both return the key letter. K1 (63 letters, key PALIMPSEST) is reproduced by VIG_KRY_KRY_KRY and by no other convention, in both implementations |
| **G2 plants** | 300 plants, each scanned by the primary over the full corpus with its true convention and direction. Documents: half chosen uniformly among documents, half by letter count. (a) 100 EXACT: window at the true (document, offset) with count 24, and both run hits (13, 11). (b) 100 DROP: one published letter changed at a random index j; window at the true place with count 23 and mismatched indices exactly [j]; the run containing j at 12 or 10 and the other run complete. (c) 100 SHIFT: key positions 34–96 taken d letters later in the text, d uniform in {−3, −2, −1, 1, 2, 3}; run 1 complete at o + 21 and run 2 complete at o + d + 63. Requires **300/300**; the true convention must be among the hit's conventions |
| **G3 end-to-end** | 6 plants (2 of each type) scanned with all 24 conventions and both directions. Each true hit is found as in G2. Other hits are recorded |
| **G4 implementations** | Primary and reference full scans (24 conventions, both directions) on 13 inputs: 4 random, 2 EXACT, 2 DROP, 2 SHIFT plants, 2 edge plants (offset 0 of a document read forward; the last valid offset of a document read backward) and 1 straddle plant (a key window that crosses a document end, which must give no window hit). Identical window lists and run-hit lists. Also, per input, 2,000 sampled window counts (500 at each of 4 random pattern-directions; the plant's true window included) from the primary's vectorised count equal the reference's letter-by-letter count. Requires **0 disagreements** |
| **G5 random inputs** (descriptive) | Full primary scans of 3 random inputs: window-count histograms, maximum window count, run-hit counts and time per scan |

**Verdict.** GO if G0–G4 pass. Any disagreement or missed plant is stop condition 1.

## 6. Target (once, only after the gate's GO and freeze are committed and pushed)
**Inputs.** K4, with the 24 published letters read from the `CLUES` literal.

**What runs.**
1. A full primary scan of K4: 24 conventions, both directions.
2. A matched null: 20 shuffles of K4's letters (seed **1320400**), each fully scanned by the primary.
3. A full reference scan of K4, compared with the primary's windows and run hits; and 2,000 sampled window counts
   (seed **1320500**) compared as in G4.

**Output.**
- K4's implied patterns and the conventions merged into each;
- every K4 window hit and run hit (document, direction, offset or start, count, conventions, mismatched indices);
- K4's window-count histogram and maximum;
- per shuffle: the histogram, maximum, and number of window and run hits;
- the reference comparison.

No decryption is produced. If a hit occurs, the round stops there (§7).

## 7. Evaluation (deterministic; reads only the frozen output and the frozen gate)
- **NO_VERDICT** if the primary and the reference disagree anywhere on K4 (stop condition 1).
- **SURVIVORS** if K4 has any EXACT, DROP, RUN1 or RUN2 hit: **stop condition 3.** The hit records go to Tyler and
  the independent reviewer. Nothing is decrypted, merged as a result or submitted until Tyler decides.
- **EXCLUDED** otherwise, for the scope in §3.
- **Descriptive only:** K4's maximum window count and histogram beside the shuffles' median and maximum.

## 8. Budgets (`audit/run_bounded_agg.py`; one process per job; zero retries)
| Job | Wall | CPU | Memory |
|---|---|---|---|
| Gate | 1,800 s | 3,600 s | 2,048 MiB |
| Target | 1,800 s | 3,600 s | 2,048 MiB |
| Evaluation | 300 s | 600 s | 2,048 MiB |
| **Total** | **3,900 s** | **7,800 s** | |

## 9. Disclosure
Before this registration, I built the corpus manifest and prototyped both implementations on synthetic data only:
- loading the corpus takes about 3 s;
- a full primary scan takes about 25 s and a full reference scan about 4 s;
- two synthetic plants were found at 24/24 by both, with identical window and run-hit lists;
- on random inputs the largest window count was 12/24;
- peak memory was about 600 MB.

No K4 file or published letter was read. The K1 worked example uses K1's published ciphertext and plaintext, which are
not K4 data.
