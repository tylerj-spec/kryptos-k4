# P31: Sanborn/Scheidt construction evidence atlas (Claude Code, 7 Dec 2026)

**Work package:** P31 of `audit/reviews/CONSTRUCTION_FIRST_STRATEGY_REVIEW_20261206.md` (desk research, no K4 solver).
**Mode:** documentation plus executable checks on K1–K3 only. No K4 search was run. No published K4 plaintext letter,
position or mask was used to choose, rank or shape anything here. No archive, auction or Smithsonian image was opened.
**Affected ledger IDs:** none. This note changes no status.
**Independent review: NONE** (one model). The strategy review asks a second reviewer to try to falsify every K4
implication below (§5 is the starting list).

**Files:**
- `audit/p31/SOURCES.json`: every source, its date, how it was accessed and its verification status; sha256 of each page read.
- `audit/p31/verify_p31.py`: six executable witnesses re-derived from the pinned K1–K3 texts
  (`python3 -I audit/p31/verify_p31.py`; all PASS on 7 Dec 2026).

**Disclosure.** To confirm the CIA page's panel layout I computed the character count of each transcribed row of the
left panel, including the four K4 rows. Only lengths were computed. No K4 letter was analysed.

## 1. Plain-words summary
1. **Sanborn's documented workflow for K1–K3 is short and concrete.**
   - Write the English text, with X as a full stop and `?` left as a symbol.
   - Encipher it by one of two hand operations:
     - K1/K2: look each letter up on the KRYPTOS tableau, with a keyword written repeatedly beneath it on a coding chart;
     - K3: write it on a sheet in rows, turn the sheet a quarter turn, rewrite, and turn again.
   - Copy the result onto an output layout, adjusting it for looks.
   - Carve.

   Every step is reproduced exactly here from the K1–K3 texts, except the layout step, which is documented only in
   photographs and statements.
2. **Errors are part of the process, not exceptions.**
   - Every documented section carries at least one irregularity: K1 a slipped key letter or a deliberate misspelling (the
     ciphertext cannot tell which), K2 a misspelling and a ciphertext letter left out at carving, K3 a misspelling, the
     tableau an extra L, the Morse plates misspellings and filler E's.
   - Sanborn has said he leaves mistakes on purpose.
3. **What K4 itself is documented to share with K1–K3:**
   - the same copper screen and output layout (K4 follows K3 and a `?` on the same carved rows);
   - the same pair of creators;
   - and, per the CIA, "a more difficult cryptographic code". Scheidt calls it a masking technique, a "change in the
     methodology".

   **No source documents a K4 operation.**
4. **The compositions of documented operations that look most natural have already been run.** That is, keyword
   tableau plus sheet routes, in either role (text or key).
   - R74/L164: K1 → K3 → K2 sandwich.
   - R76/L166: keyword keys scrambled by 64,782 routes; sheet-routed text with repeating keys.
   - L47/L48: K3's double turn at every grid size with periodic keys.
   - R72: K3's sheet arithmetic.

   None produced K4.
5. **GO criterion: NOT MET.** P31's GO needs at least two sourced construction families with a fully specified
   reversible procedure and distinct testable predictions, *not already tested*. The sources available here give one
   documented operation vocabulary and one documented error model (§4). They do not give a K4-specific family. This is
   reported as an absence, as the strategy review requires. The vocabulary and error model are, however, enough to
   define the synthetic grammar (P32) and the blind laboratory (P33). Two of its items are new and actionable (§6).

## 2. Sources and status (detail in `SOURCES.json`)
| Id | What | Status on 7 Dec 2026 |
|---|---|---|
| S-CIA | CIA official overview page (US government work) | **Read in full**, sha256 recorded |
| S-SCIAM-2025 | Scientific American, 12 Nov 2025 (Sanborn's talk and open letter) | **Read in full**, sha256 recorded |
| S-PARADIGM-2026 | Paradigm, "Project Kryptos", 12 Jun 2026 | **Read in full** (fetch tool) |
| S-WIKI | Wikipedia "Kryptos" raw text | Read in full; **secondary**, used only to locate primary items |
| S-K1K3-DATA | Pinned K1–K3 plaintext and CIA ciphertext transcription | **Executable witnesses** (§3) |
| S-NYT-2010-CHARTS | Sanborn's original K1/K2 coding charts, published by the NYT, 20 Nov 2010 | **Not accessible** (host rejected by the environment service). Highest-priority manual acquisition |
| S-WIRED-2005 (Sanborn, Scheidt), S-AP-1991, S-PBS-2007, S-NPR-2006, S-NOVA-FRAMES | Interviews, transcript, photographs | **Repo-recorded only.** The fetch tool refuses wired.com and latimes.com; pbs.org's own CDN returns 403 to automated clients. None was bypassed |
| S-AUCTION-2025 | RR Auction listings | **Deliberately not opened** (possible images of K4 archive material) |

## 3. Executable witnesses (K1–K3 only; `verify_p31.py`)
| # | Claim | Result |
|---|---|---|
| W1 | K1 = KRYPTOS-tableau Vigenère (row = key letter, column = plaintext letter), key PALIMPSEST repeated from phase 0, reproduces all 63 carved letters | PASS |
| W2 | At K1 position 57 (IQLUSION's Q) the key letter is S. Q+S, L+C both give the carved K; L+S would give W | PASS. The carved text cannot distinguish a deliberate Q from a slipped key letter C. S-WIKI reports that the published chart shows ILLUSION over "PALIMPCEST" at that cell (not verified by us; S-NYT-2010-CHARTS) |
| W3 | K2 = same tableau, key ABSCISSA. The 370-letter plaintext gives 370 cipher letters. The carving has 369: exactly one is missing, the encryption of the X before LAYERTWO (K2 position 362), and it is S | PASS. Matches Sanborn's 2006 statement that a letter was omitted (S-WIKI, quoting S-WIRED-2006-TYPO) |
| W4 | UNDERGRUUND: the carved letter (R) is the encryption of the written U with key S. A written O would need key V, not a letter of ABSCISSA | PASS. K2's misspelling was in the text that was enciphered |
| W5 | K3 = write in rows of 42 (8 rows), quarter turn clockwise, rewrite in rows of 14 (24 rows), quarter turn clockwise; read rows | PASS, all 336 letters. Independent of `r72/reconstruct.py` (same conclusion as R72/L161) |
| W6 | K3's letters are a rearrangement of its plaintext | PASS. DESPARATLY was in the text written on the sheet |

## 4. Evidence table: operations
Tier: **DIRECT** = shown by the artifact or a primary source read here; **DIRECT-R** = primary, repo-recorded and not
re-read; **SECONDARY** = only through S-WIKI; **INFERRED** = follows from DIRECT items by a stated argument;
**SPECULATIVE** = an analogy or reading with no direct support.

| # | Operation | Evidence (source; verbatim where quoted) | On K1/K2/K3? | Mechanical constraints | Tier |
|---|---|---|---|---|---|
| O1 | Prepare English text; X as full stop; `?` carved as a symbol, not enciphered | K2/K3 plaintext (W3); four `?` on the left panel (S-CIA transcription) | K2, K3 | Length-preserving except separators; `?` occupies a carved cell | DIRECT |
| O2 | Keyed tableau: KRYPTOS alphabet rows, each shifted one place | S-CIA panel 2 transcription; W1, W3 | K1, K2 | 26 × 26 lookup by hand; S-CIA: the chart "has been intentionally flipped so it can only be read from the back of the sculpture" | DIRECT |
| O3 | Coding chart: keyword written repeatedly under the text, cipher letter looked up per cell | W1, W3; S-NYT-2010-CHARTS via S-WIKI ("line 7, column 26 of the original coding chart") | K1, K2 | Key is periodic in K1/K2; phase continuous through `?` (W3) | DIRECT (process); chart layout SECONDARY |
| O4 | "Matrix coding systems" with the chart | S-CIA: "The artist used this "chart" system, in combination with matrix coding systems, to encipher the first three encoded texts on the left side of the screen." | K1–K3 | In the CIA's wording the matrix systems belong to K1–K3, whose only non-tableau operation is K3's grid | DIRECT (wording); meaning INFERRED |
| O5 | Sheet transposition by quarter turns of complete rectangles | W5; S-NOVA-FRAMES (sheets 42 × 8 and 14 × 24); S-PBS-2007 (Sanborn demonstrates grid transposition) | K3 | Needs a complete rectangle. 97 is prime: K4 alone fills none without an extra cell (R72) | DIRECT |
| O6 | Output layout and transcription: K3 + `?` + K4 = 434 = 14 × 31; line lengths adjusted | S-NOVA-FRAMES (14 × 31 sheet, "differs slightly from the sculpture"); S-NPR-2006; S-CIA rows: K4 = 4 + 31 + 31 + 31 | K3/K4 boundary | Visual criteria can change the carved text (O7) | DIRECT-R (sheet); INFERRED (that it is an output sheet, R72) |
| O7 | Omit a ciphertext letter at carving for looks | W3; Sanborn 2006: a letter omitted "for aesthetic reasons, to keep the sculpture visually balanced" (S-WIKI quoting S-WIRED-2006-TYPO) | K2 | Shifts every later carved position by one against the key | DIRECT (artifact) + SECONDARY (reason) |
| O8 | Slips and deliberate misspellings | W2, W4, W6; Morse plates "DIGETAL", "INTERPRETATIT" (S-WIKI transcription); Sanborn 2005: "most of my things are rife with mistakes on purpose" and 2025: "You could not make any mistake with 1,800 letters. It could not be repaired." (both S-WIKI) | K1, K2, K3, K0 | At least one irregularity per section; channels: key letter, plaintext, carving omission | DIRECT (artifact); quotes SECONDARY |
| O9 | Filler characters | Morse plates padded with E's ("E E VIRTUALLY E", S-WIKI transcription) | K0 | Nulls used for layout in K0 | SECONDARY (transcription) |
| O10 | Tableau irregularity: row N has 31 letters after its label, ending in an extra L | S-CIA panel 2: `NGHIJLMNQUVWXZKRYPTOSABCDEFGHIJL` (all other keyed rows 30); S-WIKI: "Sanborn omitted the extra letter from the small Kryptos models that he sold." | tableau | Meaning unknown. The "HILL" column reading (Bauer, Link and Molle 2016) is a conjecture; Hill direct and Hill-plus-rearrangement are closed (L11, L61, L88) | DIRECT (artifact); meaning SPECULATIVE |
| O11 | Letter count statement | S-CIA: "The copperplate screen has exactly 1,735 alphabetic letters cut into it." S-CIA's own transcription has 865 + 867 = **1,732** letters (plus 4 `?`) | both panels | **Unresolved 3-letter discrepancy**; recorded, not explained | DIRECT (both numbers) |
| O12 | Superscript YAR | S-WIKI: three letters "YAR" "are the only characters on the sculpture in superscript" | K3 region | Physical anomaly; no documented role | SECONDARY |
| O13 | Collaboration and duration | S-CIA: "Mr. Sanborn worked for four months with a retired CIA cryptographer to devise the codes used in the sculpture." | all | Scheidt designed or taught; Sanborn executed by hand | DIRECT |

## 5. Evidence table: statements about K4, with the implication each supports and a falsification attempt
| # | Statement (verbatim, source) | Supported K4 implication | Tier of implication | Falsification attempt (the strongest counter-reading found) |
|---|---|---|---|---|
| K-a | "No one has yet to break the code for the remaining 97-character message which utilizes a more difficult cryptographic code." (S-CIA) | K4 uses a method different from, and harder than, K1–K3's | DIRECT (that it differs); nature unknown | "More difficult" could mean only a longer or nonperiodic key on the same tableau. Not falsified, but uninformative about form |
| K-b | Scheidt: "the last process, I masked the English language… with this other technique (in the fourth part)… you need to solve the technique first and then go for the puzzle"; "once it is readable, it may have other encoding." (S-WIRED-2005-SCHEIDT, repo-recorded) | A pre-encoding or masking layer exists; the readable result may hide a further meaning | DIRECT-R (that masking exists); form SPECULATIVE | Theorem M1 (`r78/FABLE_MASKING.md`): any letter-in-place mask plus a cipher is one polyalphabetic cipher, so "masking" names no separable object. Survives only as a statement about statistics |
| K-c | Scheidt: intentional "change in the methodology" (S-WIKI; primary not read) | K4's procedure differs in kind, not only in key | SECONDARY | Could describe K3 versus K1/K2 rather than K4. Ambiguous |
| K-d | Sanborn: "I did use some matrix codes Ed gave me" (S-WIRED-2005-SANBORN, repo-recorded) | A matrix operation was used somewhere | DIRECT-R | **Weakened for K4:** the CIA applies "matrix coding systems" to K1–K3 (O4), whose only matrix is K3's grid. Reading it as a Hill cipher for K4 is SPECULATIVE |
| K-e | Sanborn: "I have left instructions in the earlier text that refer to later text" (S-WIRED-2005-SANBORN, repo-recorded); 2006: the answers to K1–K3 contain clues to K4 (S-WIKI) | K1–K3 plaintext carries K4 guidance | DIRECT-R / SECONDARY | Candidate readings (LAYER TWO, the coordinates, the misspelled letters, Carter's text) were tested as keys and cribs: L16, L19, L45, L46, L164, R74. "Instruction" may be semantic, not a key |
| K-f | AP 1991: Sanborn gave Webster sealed envelopes, one with "key words required to break the code" (S-AP-1991 via `r60/SOURCE_ADDENDUM.md`, repo-recorded) | Keys are words, at least for some sections | DIRECT-R (envelope description); K4 scope unknown | Could cover K1–K3 only. Does not rule out a non-word K4 key |
| K-g | "Who says it is even a math solution?" and "I was fortunate not to understand mathematics, probably in my ability to make the code." (S-SCIAM-2025) | The construction is procedural (hand, visual or physical), not designed from algebra | DIRECT (statement); implication INFERRED | A hand procedure is still a function and can be modelled. It argues against algebraic families chosen for elegance, not against exact modelling |
| K-h | "Both 97-letter messages will share some of the same coded words in the same position." and K5 "will involve elements of the other puzzles" (S-SCIAM-2025, article text reporting Sanborn); K5 is "another 97-character puzzle … that he created at the same time" (S-PARADIGM-2026) | K4's final stage is **position-keyed**: the same plaintext at the same position gives the same ciphertext in both messages, with no dependence on earlier message content | **INFERRED (moderate)**. Supports R133's premise | "Coded words" may mean plaintext words only, and identical ciphertext would also follow from a content-dependent cipher if the shared words' preceding context also matched. A journalist's paraphrase. Not falsified |
| K-i | "creativity"; World Clock; Egypt 1986; Berlin Wall 1989; "delivering a message" (S-SCIAM-2025) | Semantic content of the plaintext | DIRECT (clues) | **Validation-only** under the charter. Not a generator input |
| K-j | Published letters given as ciphertext positions that "become" plaintext words (S-NYT-2010-2014-2020, repo-recorded) | The final step is letter-aligned in place at those positions (`r85/DESIGN.md` §1) | DIRECT-R + INFERRED | A transposition fixing those 24 positions would survive. So would an omission (O7) *after* encryption at a position outside the clue blocks, which would leave the clue alignment intact but shift the key phase. See §6, item 1 |

## 6. What follows (derived requirements; none uses K4 data)
1. **Carving-omission robustness (new, from O7 and W3).** K2 shows Sanborn deleted a *ciphertext* letter after
   encryption. The same act in K4 between the two clue blocks (carved positions 35–63) would shift the key phase of
   BERLINCLOCK by one against EASTNORTHEAST. The 24 published positions would still be correct as carved.
   - Every position-keyed exact exclusion should therefore state whether it survives a ±1 phase shift between the blocks.
   - R76 checked shifts ±1, ±2 between the published strings for its own families (H6, L166). Most other exact
     exclusions do not state this tolerance. R135 lists an indel between 21 and 73 as not excluded.
   - This is an **audit item** for the C7 kernel review, not a new K4 sweep. Its cost is one extra phase parameter per
     check.
2. **An error model for synthetic tests (from O7, O8).** The P33 builder should inject, at registered rates:
   - key-letter slips at lookup (K1 type);
   - plaintext misspellings (K2/K3 type);
   - one carving omission (K2 type);
   - filler letters (K0 type, only where the family keeps the clue alignment).

   A recogniser that fails under one slip per section would have failed on Sanborn's own K1–K3.
3. **Real-construction anchors for P33 (new).** K1, K2 and K3 are ciphertexts made by Sanborn's own hand process.
   - Every 97-letter window of K2 (Quagmire III, period 8, one omission) and of K3 (double rotation) is a real-world
     item with known construction.
   - A method recogniser should label them correctly without being told. These anchors are public, so they test the
     recogniser, not blindness. They must be reported as a separate stratum from the concealed synthetic set.
4. **The documented operation vocabulary for P32:**
   - O1 text preparation;
   - O2/O3 tableau lookup with a written key;
   - O5 complete-sheet quarter turns;
   - O6/O7 layout and omission;
   - O8 slips;
   - O9 fillers.

   Any K4 family that P32 proposes beyond these must be labelled SPECULATIVE and say which statement (K-b, K-c, K-d,
   K-g) it rests on.
5. **The position-keyed constraint (K-h) as a discriminator for P34.** Position-keyed final stages (any key that
   depends only on position) and content-keyed ones (autokey, feedback, evolving state) make different predictions
   for a K4/K5 pair. They do not differ for K4 alone. Until K5 is released this stays an R133 item, not a K4 test.

## 7. Next acquisitions (manual; for Tyler or the ChatGPT historical reviewer)
1. **S-NYT-2010-CHARTS:** a legible copy of Sanborn's K1/K2 coding charts. It would settle W2 (slip or deliberate Q) and
   show the chart layout Sanborn actually used.
2. **S-WIRED-2005 (both), S-PBS-2007 transcript, S-AP-1991:** confirm the repo-recorded quotes verbatim.
3. **The 14 × 31 sheet at legible resolution** (S-NOVA-FRAMES), for a cell-by-cell comparison with the carving (O6, O11).
4. **The source of the "scrambled plain text… without the coding method or the key" quote** (`k4kit/HANDOFF_CLAUDE_CODE.md`):
   no primary citation is recorded. It is excluded from the tables above until one is found.

Do not acquire anything that shows K4 archive material (charter §12).
