# Cipher types tested on K4 so far (Claude Code and ChatGPT, rounds 1–57)

Created 1 Nov 2026 by Claude Code; independently reviewed and extended. The canonical record is `LEDGER.md`: rows L01–L146 on `main`.

**Where the newer rounds live:**
- **L143** records Claude's historical **crib-conditioned** R52 findings on `main` as an archival ledger row; its solver/code remains on **unmerged PR #12** and cannot seed blind K4 candidate generation.
- **ChatGPT's R49, R53, R54, R55, R56 and R57** are on `main`.
- **ChatGPT's R45–R48 and R50–R52** are on their own branches and PRs.

This page explains, in plain words:
- what each cipher family is;
- why it was worth testing on Kryptos;
- what we found.

Status words are the ledger's:

| Word | Meaning |
|---|---|
| **EXCL** | Mathematically impossible for K4 within the stated scope. |
| **FEAS** | A full witness exists. It is usually gibberish, so it is not evidence. |
| **STAT** | Statistically unremarkable. |
| **WEAK** | Too few constraints to decide. |
| **OPEN** | Not settled. |

**Bottom line: no K4 solution. Every family below either cannot produce K4 (EXCL) or produced nothing better than
chance.** The most important open items are in §17.

> **Two kinds of test.**
> - **Crib-assisted exact checks** use the 24 published letters (EASTNORTHEAST at 22–34, BERLINCLOCK at 64–74) to
>   prove a family impossible.
> - **Strict-blind searches** decrypt from the ciphertext alone and compare with the 24 letters only after
>   freezing.
>
> Since **R53 (owner rule, 31 Oct 2026)**, only the blind kind can produce a candidate. The crib-assisted exclusions
> remain valid as negative results, labelled as such.

---

## 0. Notation used everywhere

| Symbol | Meaning |
|---|---|
| `p`, `c` | plaintext and ciphertext letter |
| `k` | key value at that position |
| PA | plaintext alphabet (a permutation of A–Z) |
| CA | cipher alphabet (a permutation of A–Z) |
| `PA⁻¹(p)` | the position of `p` in PA |

**The general "tableau" cipher** (covers Vigenère, Beaufort and Quagmire I–IV):

`c = CA[ PA⁻¹(p) + k mod 26 ]` (VIG) or `c = CA[ k − PA⁻¹(p) mod 26 ]` (BEAU) or `c = CA[ PA⁻¹(p) − k mod 26 ]` (VARB).

| Name | Plaintext alphabet | Cipher alphabet |
|---|---|---|
| Vigenère | A–Z | A–Z |
| Quagmire I | keyed | A–Z |
| Quagmire II | A–Z | keyed |
| Quagmire III | the same keyed alphabet on both sides | (same) |
| Quagmire IV | keyed | a different keyed alphabet |

- **K1 and K2 are Quagmire III,** with the KRYPTOS alphabet `KRYPTOSABCDEFGHIJLMNQUVWXZ` and keys PALIMPSEST and
  ABSCISSA. That is why this family dominates our work.
- **Keyword alphabet:** the keyword with repeated letters dropped, then the unused letters in A–Z order.
- **ACA "columnar-keyed" alphabet:** write the keyword as a row, fill A–Z underneath, then read the columns in
  alphabetical order of the keyword letters (`r38/RESEARCH_NOTES.md`).
- **Free alphabet:** any of the 26! permutations. The search must find it.

---

## 1. Pure transposition (letters rearranged, not changed)
- **What it is:** the plaintext letters are reordered by a rule: columns, routes, a rail fence, grilles.
- **Why test it:** K3 is a transposition.
- **Result: EXCL (L01).** K4 contains only 2 E's, but the known plaintext needs 3 (two in EASTNORTHEAST and one in
  BERLINCLOCK). A rearrangement cannot create letters. This holds for **every** pure transposition, including any
  grille.

## 2. Monoalphabetic substitution (one fixed alphabet): Caesar, Atbash, affine, keyword substitution
- **What it is:** each plaintext letter is always replaced by the same cipher letter.
- **Result: EXCL (L02).** Ciphertext `QQ` at positions 26–27 decrypts to `NO`. One letter cannot stand for two
  letters.
- **The in-place contradiction does NOT extend to substitution followed by transposition.** The latter changes position alignment. Toy counterexample: plaintext `ABCA` -> fixed substitution `QRSQ` -> transpose `QQRS`; adjacent final `QQ` now occupies positions corresponding to *different* plaintext letters. A fixed substitution also relabels letter frequencies. Every layered hypothesis needs its own scoped proof or blind solver.

## 3. Periodic polyalphabetic: Vigenère, Beaufort, variant Beaufort, Quagmire I–IV, Gronsfeld, Porta
- **What it is:** the key repeats with period *m*, so every *m*-th letter uses the same alphabet.
- **Results:**
  - **EXCL** for periods 1–26 and 30–52 in the eight standard variants (L03).
  - 16 alphabet pairs, both operations: **EXCL** to period 25–26 (L04).
  - Multiplied key `c = a·p + k`: **EXCL** where testable (L05).
  - Per-slot arbitrary alphabets (any 26! alphabet in each column): **EXCL** at many periods; the rest are **OPEN**
    but underdetermined (L21, L53).
  - A repetition statistic shows K4 behaves like a **non-repeating** key at most small periods (L89).
  - The result survives one or two mis-carved clue letters (L35).
  - **Porta:** EXCL (L88).
  - **Gronsfeld** (Vigenère with digit keys) is a special case of the decimal keys in §5.
- **"Multi-clock" sums of 2–4 periodic keys** (stacked Vigenère stages): **EXCL/WEAK** (L36).

## 4. Progressive and generated keys
- **What it is:** the key changes by a rule, for example +1 each letter, or a linear recurrence
  `k_n = c1·k_{n−1} + … + d (mod 26)`. This covers LFSR-style and Fibonacci-style generators.
- **Results:**
  - Progressive key **EXCL** at m 1–25 (L13).
  - **Every** affine linear recurrence of order 1–6 mod 26, in place: **EXCL**, 0 fits (L49).
  - Base-26 lagged Fibonacci with any cipher alphabet: **EXCL** (L15).

## 5. Gromark and chain-addition keys (the most-tested family)
- **What it is:** the Gronsfeld-with-mixed-alphabet-and-running-key cipher of the American Cryptogram Association
  (ACA).
  - A short numeric **primer** (e.g. 5 digits) is extended by `k_i = k_{i−b} + k_{i−b+1} mod B` (lagged Fibonacci).
  - The digits are then used as Vigenère shifts, usually with a keyed cipher alphabet.
- **Why test it:**
  - It is a classic ACA type.
  - Ed Scheidt, who designed Kryptos's systems with Sanborn, was chairman of the CIA's Cryptographic Center. A key
    generator of this kind is a natural professional choice; that is our guess, not his statement.
  - Scheidt spoke of a "masking" technique for K4 (WIRED, 2005).
- **What was covered:**

  | Variable | Range covered |
  |---|---|
  | Primer length | 4–8 digits |
  | Base | 3–26 |
  | Alphabets | fixed AZ/KRYPTOS/PALIMPSEST/ABSCISSA (keyword and ACA forms), keyword alphabets (4,761), or fully free |
  | Placement | in place, or with K3-style transpositions before or after |

- **Results:**
  - Fixed alphabets: **EXCL** (L14, L111, L114, L115, L122, L129–L131).
  - Two free alphabets: 39 primers are mathematically feasible. Searched for English, none readable (L22, L72,
    L102, L105).
  - Ciphertext-only IC ranker: no Gromark signature in K4 (L132, L137).
  - Keyword × free alphabet:
    - **EXCL** (crib-assisted) for base-10 5-digit keys, in place and with K3 rotations (R45 = L141; R46 = L142; R50).
    - **EXCL only within the 46 of 47 explicitly crib-assisted finite R52 families** (L143 historical record; solver on unmerged PR #12).
    - R52's B26/b5 family keeps one crib-selected setting. A single known-key heuristic solve of it gave gibberish,
      which is negative evidence, not an exclusion (**WEAK/OPEN**).
    - R52 as a whole is crib-conditioned exploratory work.

## 6. Running keys (the key is a long text)
- **What it is:** a book or passage supplies one key letter per plaintext letter (Vigenère with a non-repeating
  key).
- **Why test it:**
  - K3 quotes Howard Carter.
  - Sanborn cites Egypt.
  - K1–K3 are the obvious in-sculpture text.
- **Sources tried:**
  - K1–K3 plaintext and ciphertext;
  - Carter's diary and lecture excerpts;
  - all of Carter & Mace, *The Tomb of Tut·ankh·Amen*, vol. I (1923), with 282,924 letters;
  - K2 coordinates, dates, the World Clock city text (§11), and the Morse-panel text.
- **Results:**
  - **EXCL** with fixed alphabets (L16, L19, L109, L111, L114, L124, L126, L127).
  - **EXCL** with K1–K3 as key and two free alphabets (L90).
  - Carter with two free alphabets: 585 feasible windows, none readable (L106).
  - Keyword alphabet × free alphabet: **EXCL** (R47, replicated in L142).
  - An *unknown* English running key was only **STAT** (L31) until **R59** (L149).
    - **R59 setup:** a pre-registered blind solver (gate passed: 16/20 detected, 20/20 tableau identified, median 72/97
      letter pairs correct), under AZ or KRYPTOS × Vigenère / Beaufort, in place.
    - **R59 result:** K4 scored like its own shuffled copies (46/100 as high; below all 20 test messages). **STAT, no
      signal**, with about 80% power.
    - **R61** (L150) added K3's 24×8 rotations and the R58 engraving routes **after** the substitution. Gate passed
      (18/20 detected, 15/20 route identified). K4: 5/100 shuffled copies score as high, 2/24 letters. **STAT, no
      signal** (about 65% power).
    - **R63** (L152) tested **non-English keys** with English plaintext: World Clock city-name sequences and German
      prose (gate 20/20 detected; K4 81/100 and 27/100 nulls as high: **no signal**), and π, e, √2, φ, the K2
      coordinates and dates as number keys (**EXCL**, 0 of 92.9M settings).
    - **R64** (L153) combined the two: a World Clock or German key, **then** one of the same 10 routes. Gate passed
      (clock keys 12/12 including walks around the clock ring, modern German 6/6; 1910s literary German only 2/6, low
      power). K4: 35/100 and 6/100 shuffled copies score as high, 3/24 letters each: **STAT, no signal** (literary
      German **WEAK**).
    - **R65** (L154): R64's after-the-fact German route gap (SNAKE_L) **replicated** on 300 fresh shuffles
      (p 0.0033), but the key letters implied at the published positions on that route are not German (p 0.04; this
      check passes 100% of real German key fragments, modern or 1912 spelling), so a German running key on SNAKE_L is
      **rejected with high power** (STAT); the same check rejects an English key on R61's COL_LT (p 0.90).
    - **R69** (L158) attributed R65's SNAKE_L gap: over all 16 row-direction readings it is matched by 7/492 controls
      (pre-registered **ARTIFACT**; SNAKE_L retired). The residue is carved row 4 read backwards (+17.6, beyond all
      492 controls, reported only); row 2 contributes nothing.
    - **R70** (L159) tested **five named, archive.org-pinned texts** as the key: Baedeker *Berlin* 1912, Baedeker
      *Egypt* 1908, Murray *Egypt* 1907, Cook *Egypt* 1876 and Budge *Book of the Dead* 1898.
      - **Scope:** every offset, in place or along the 10 R61 routes, both alignment models (M1, M2), 6 tableau
        conventions; 5.7 × 10⁸ settings per ciphertext.
      - **Gate:** blind recovery 20/20 exact on clean plants and 5/5 with two corrupted key letters.
      - **K4:** −450, at the shuffles' level, 1/24 letters.
      - **Exhaustive post-freeze block check: EXCL for all five** (no setting reproduces EASTNORTHEAST or BERLINCLOCK
        exactly).
    - **Still open:** transposition before substitution, other routes, other alphabets, clock hour/UTC-offset keys,
      period (pre-1996) German key models, masking of the plaintext, other named texts and editions.

## 7. Autokey (the message keys itself)
- **Ciphertext autokey:** `k_i` comes from `c_{i−L}`.
  - Free alphabet: **EXCL** for lags 1–67; lags 73–96 are **OPEN** (L17).
  - K3 transposition first, keyword alphabets: **EXCL** for lags 1–24 (R51).
- **Plaintext autokey (autoclave):** `k_i` comes from `p_{i−L}`.
  - Exact partition: 127 EXCL and 257 FEAS, all with gibberish witnesses (L27, L52, L58, L59).
  - At long lags this model can turn *any* ciphertext into pseudo-English, so it cannot identify a solution (L52).
  - **One keyed alphabet for plain, cipher and feedback ranks** (K1/K2's tableau with an autokey; ACA Condi), any of
    R76's 77,229 keyword alphabets, all four sign pairs, any constant: **EXCL** at lags 1–23 and 34–47, and with one
    error allowed at lags 1–23 and 36–45 (L188, R99). Lags 24–33 and 48–52 are weak (chance-level feasible); lags
    27–29 and 53–96 cannot be decided from the published letters.
  - **Two keyword alphabets** (Quagmire I/II/IV-type autokey: plaintext ranks in A, cipher ranks in B, key letter
    numbered in A, B or A–Z), any two of the 77,229 tier alphabets: **EXCL** by necessary direct-link conditions at
    lags 1–7 and 39–43, and with one error allowed at lags 1–5 (L189, R100). Other lags have too few direct links.
  - **One ARBITRARY alphabet** (any of 26!, for plain, cipher and feedback ranks; ACA Condi with any keyed alphabet):
    **EXCL** at lags 1–5, every sign pair, any constant (L190, R101). Lags 6–96 are not decided.

## 8. Transposition combined with substitution (two layers)
- **What it is:** substitute, then rearrange (S_then_T), or the reverse (T_then_S).
  - K3 used a double quarter-turn rotation of a grid (write in rows of width *w1*, rotate, rewrite at *w2*, rotate
    again).
  - We call these routes `R{w1}x{w2}/CW|CCW/fwd|inv`.
- **Routes covered:**
  - complete columnar, widths 2–10 (L06);
  - 9,312 circular routes (L07);
  - double grids (L08);
  - fold and back maps (L09);
  - 41,502 routes: all K3-style rotations at grid sizes 2–48, decimations, every columnar of width 2–7, and 41
    keyword columnars (L47);
  - rail fence, spirals, diagonals, double columnar and Myszkowski (L48, with 46,621 routes);
  - a 24-face drum transposition (L38);
  - clock-keyword columnars (L41);
  - keyword irregular columnar with KRYPTOS/PALIMPSEST/ABSCISSA (L118, L121);
  - 5,000 double rotations with widths 4–28 (L115, L124, L126);
  - the four 24×8 K3 rotations in both orders with keyword alphabets (R46, R50, R51; R52 on PR #12).
- **Results:** **EXCL** or at chance **only within the declared routes, keys, and operation orders**; not an exclusion of all layered ciphers.
  - The after-order high-check count was not significant under the pre-registered null (L56, p ≈ 0.07).
  - Decimation plus a summed periodic key gives a FEAS witness that is not a candidate (L55).

- **Key advancing along a carved path (R68, L157).** Periodic, Gromark, ciphertext- and plaintext-autokey keys
  stepping along the carved order or one of the 10 R61 routes. Two alignments:
  - M1: substitute, then transpose;
  - M2: each letter enciphered in place, key following the path, as in Sanborn's letter-for-letter clues.

  Results across 12 conventions:
  - blind gate 21/24; K4 no signal, best letter match 6/24 (shuffles' median);
  - exactly **EXCL**: Gromark (all primers), periodic p ≤ 25 and ciphertext autokey L ≤ 71 on every path, model and
    convention.

## 9. Polygraphic substitution (letters enciphered in groups)
- **Hill cipher** (matrix multiplication mod 26):
  - direct, 2×2 to 5×5, with AZ or KRYPTOS numbering: **EXCL** (L11);
  - Hill as a masking layer before or after transposition: **EXCL** within enumerated scope (L61).
  - **R57:** a separate, explicitly *nonstandard* pad-X/truncate convention for odd 97-letter input: 97,344 invertible 2x2 matrices, 20/20 synthetic hidden-key controls; K4 top 0/24, best 2/24, no readable output. Not an exclusion of all Hill variants.
- **Slidefair** (ACA; a two-letter rectangle rule on a sliding Vigenère/Variant or Beaufort chart), any per-pair
  key, PA and CA any two of R76's 77,229 keyword alphabets, all 16 conventions: **EXCL**, with one dropped pair
  allowed (L187, R98); that round leaves alphabets outside its tier OPEN. R108 extends the test to free alphabets
  and periods 1–47 over pairs or any key: **all 768 labelled settings are excluded conditional on correct crib
  letters and no same-column crib pair** (L196). Allowing at most one erroneous or same-column pair, 372 settings
  remain excluded: every convention at p 1–5, 7, 19, 21, and 4–12 of the 16 elsewhere (4 with any key).
  **R117 / L205 supersedes that same-column limitation:** its exact check permits any number of same-column
  pairs under the specified one-column-advance rule, with free alphabets and the same 768 labelled settings.
  All 768 are excluded on the exact observations; 356 remain excluded with one bad pair. Two bad pairs,
  other same-column rules and additional layers remain outside this result. ChatGPT's 28 Nov review is PARTIAL,
  with independent synthetic equation checks but no full independent target replay.
  **R119 / L207** tests Slidefair **followed by** one of 26 routes, `C = route(Slidefair(P))`: eight routes are
  excluded in every cell, and periods 1, 2 and 4 for all routes. This corrects reversed verbal layer names in the
  original report; route **followed by** Slidefair remains a separate proposed experiment. See
  `audit/reviews/R115_R119_CHATGPT_REVIEW_20261128.md` for scope and review limits.
- **Playfair, two-square, four-square:** **EXCL** (L88).
  - These use 25-letter squares, but K4 has all 26 letters.
  - Playfair also cannot encrypt a doubled letter within a pair.

## 10. Fractionation (letters split into coordinates, mixed, rejoined)
- **Bifid 5×5 and Polybius:** **EXCL**, because of the 25-symbol alphabet (L88).
- **Trifid** (3×3×3 cube, 27 symbols):
  - fixed cubes: **EXCL** (L12);
  - **any** cube at every period 1–97 and every block phase: **EXCL**, 0/4,752 (L91), independently confirmed
    (L95).
- **Not tested:**
  - ADFGVX and ADFGX: their output alphabet is 5–6 letters, so it is excluded by the alphabet unless re-encoded;
  - Bifid 6×6 or 26-letter variants;
  - straddling-checkerboard systems (VIC, Nihilist): their output is digits.

## 11. Keys taken from physical objects or the sculpture itself
- **Berlin World Clock (Weltzeituhr)** at Alexanderplatz. Sanborn named it in 2025 as the clock in BERLINCLOCK.
  Tested as:
  - city-name running keys (L37);
  - per-face keyed alphabets and lookup tables (L39);
  - hour-index keys (L40);
  - clock-keyword columnars (L41);
  - the ENE-facing face (L42);
  - 48-state hour/wind cycles (L75, L76);
  - face strings (L77–L79).
  - **All EXCL or chance, within the source text we could reconstruct.**
  - The historical 1988–90 inscriptions are not fully verified (L25, `r49/`).
- **The KRYPTOS tableau** (the right-hand panel):
  - straight-line paths at every slope as key: **EXCL** (L50);
  - "tableau stepping": **EXCL** (L20);
  - a literal reverse-side stream from an unauthenticated website: 0/52 (R48, not replicated; its source is
    unverified).
- **Morse panel ("K0")** letters and dots/dashes as key: **EXCL narrowly** (L96–L98). The physical reading order is
  unverified.
- **Dates and coordinates** (9 Nov 1989, 3 Nov 1990, the K2 coordinates): **EXCL** (L16, L90).
- **Geography:** the WSW bearing, the CIA-to-KGB line, Tyler's ideas (L44, L44b). No crib signal.

## 12. Null letters and masking layers
- **What it is:** extra letters inserted, a pre-encoding step, or "salt".
- **Results:**
  - periodic null removal (L82);
  - nulls marked by key digits (L83);
  - bounded null deletion (L81).
  - **None gave a coherent text.**
  - The general masking layer is still **OPEN** (L26).

## 13. Plaintext not in standard English
- **What was tested:**
  - German, Dutch, Frisian, Low German, Swedish, French, Spanish, Italian, Latin and transliterated Russian word
    scans (L62–L64, L108);
  - English spelled in a Dutch- or German-looking way (L66–L69);
  - deliberate misspellings like K1–K3's (IQLUSION, UNDERGRUUND, DESPARATLY; L45, L51);
  - X/Q punctuation, where X is a full stop and Q a question mark, as in K2/K3 (L87, L104).
- **Result: no readable candidate in any language.**

## 14. "One free alphabet" families (R40–R44b, the method breakthrough)
- **What it is:** one alphabet is a known kind and the other is any of the 26! permutations.
  - With the key known, this becomes a simple-substitution-like problem.
- **Results:**
  - R40/R41, free plaintext alphabet: exact rule-outs of 3.4 × 10⁸ and 1.09 × 10¹⁰ settings (L134, L135).
  - R42, free cipher alphabet: L136.
  - **R44b recovers 20/20 fresh planted messages blind** when the key is given (L140).
  - **Two free alphabets at once are still unsolved blind.** At 97 letters the quadgram score cannot tell the
    true text from wrong ones; only the word score can (L138, L139).

## 15. Statistics of K4 itself (R54, L32, L89)
- **Index of coincidence:** 0.0361, close to random (0.0385) and far below English (about 0.066).
  - No 97-letter window of K1–K3's plaintext is that flat (minimum 0.053).
- **What that means:** a single substitution or pure transposition of *typical* English is unlikely. Such flattening can also arise from long-period keys, running keys, homophonic systems and layered masks. The IC alone **cannot identify the algorithm**.
- **Ruled-out key behaviour:** no significant periodicity at lags 1–48. The strongest, lag 7, has a family-wise
  p of about 0.15.

## 16. Summary table

| Family | Example names | K4 status | Main rows |
|---|---|---|---|
| Pure transposition | columnar, route, rail fence, grille | **EXCL (letter counts)** | L01 |
| Monoalphabetic | Caesar, Atbash, affine, keyword | **EXCL** | L02 |
| Periodic polyalphabetic | Vigenère, Beaufort, Quagmire I–IV, Porta | **EXCL** for short periods; per-slot bijections partly OPEN | L03–L05, L21, L88, L89 |
| Generated keys | progressive, linear recurrences, LFSR | **EXCL** (in place) | L13, L15, L49 |
| Chain addition | Gromark, 4–8 digits, bases 3–26 | **EXCL** (fixed alphabets; keyword alphabets except one B26/b5 setting, WEAK/OPEN); two free alphabets FEAS/unreadable | L14, L22, L72, L141, L143 |
| Running key | K1–K3, Carter 1923, coordinates; unknown English text (R59) | **EXCL** (fixed/keyword); two free alphabets unreadable; unknown English key in place **STAT, no signal** (R59) and after K3/engraving routes (R61); World Clock / German keys in place (R63) and after those routes (R64) **STAT, no signal**; other routes OPEN | L90, L106, L109, R47, L149, L150, L152, L153 |
| Autokey | ciphertext/plaintext feedback | partly EXCL; long lags OPEN; R55 narrow affine feedback negative | L17, L27, L58, R51, R55 |
| Two-layer | substitution plus K3-style rotation or columnar | **EXCL/chance only in enumerated scopes**, general combinations OPEN | L47, L48, L115, L124, R46, R50 |
| Polygraphic | Hill, Playfair, 2/4-square | **EXCL only within tested variants**; R57 bounded Hill negative | L11, L61, L88, R57 |
| Fractionation | Bifid, Trifid | **EXCL** | L12, L88, L91 |
| Physical keys | World Clock, tableau, Morse, dates | **EXCL**/chance within reconstructed sources | L37–L42, L50, L96 |
| Nulls/masking | periodic nulls, salt | no coherent result; general case OPEN | L26, L81–L83 |
| Other languages | German, Dutch and others | no candidate | L62–L64, L108 |

## 17. What remains insufficiently tested (candidates for future rounds)
1. **Two fully free alphabets with an unknown key**, solved blind. The capability is missing (L138); this is the
   main technical gap.
2. **Homophonic substitution** (several cipher letters per plaintext letter). It fits K4's flat letter counts.
   **Tested in R66 (L155):** in place EXCL (QQ → NO); with the 10 R61 routes, blind, no signal (gate 14/20); exactly
   EXCL on 2,538 explicit routes and all but 6 of 87.9M columnar orders (widths 2–11). Open: other transpositions,
   position-dependent homophonic tables.
3. **More general evolving alphabets.** R56 did test standard Chaocipher wheel updates with one word-keyed wheel, one standard wheel, and 26 phases: 51,324 states, 20/20 synthetic hidden-key controls; K4 top 0/24, best 3/24, no readable output. **Untested:** two arbitrary wheels, alternative mechanisms and transposition layers. The Chaocipher method was invented before 1990 but revealed publicly in 2010; this alone cannot prove whether Scheidt or Sanborn knew it.
4. **Cylinder/wheel ciphers** (Jefferson wheel, M-94, M-138 strip cipher). Hand devices of the US government.
   Not tested.
5. **Rotor-machine-style stepping** (alphabets that step like Enigma or Hebern). Only arithmetic "tableau stepping"
   was tested (L20).
6. **Interrupted or irregular keys** (the key restarts at markers). Not tested.
7. **Running keys from other named texts** (Bible passages, the Berlin Wall speeches of 1989, CIA documents,
   Sanborn's own texts), each with an edition hash. R70 (L159) excluded five: two Baedekers, Murray, Cook, and Budge's
   *Book of the Dead* (1898 translation).
8. **Long-lag autokeys** (lags 73–96) and plaintext autokey with free alphabets.
9. **Other transpositions combined with substitution:** turning grilles, AMSCO, Cadenus, and other grid sizes for
   double rotation with free alphabets.
10. **A masking step before encryption.** Scheidt has spoken of "masking"; the form is unknown (L26).
11. **ACA types with mixed alphabets that change during encryption:** Ragbaby, Slidefair, Portax, Alberti-style
    disk moves. Slidefair with keyword alphabets in R98's tier and any key is EXCL in that round's scope (L187).
    With free alphabets, R108's exclusions assume no same-column crib pair, or allow at most one such/error pair
    in the 372 DROP settings (L196); the general same-column case remains OPEN (see section 9).

See `CRYPTOGRAPHY_REFERENCE.md` for how each of these works and `CRYPTANALYSIS_METHODS.md` for how to test them.

## 18. Merged R55–R57 method experiments (strict blind, all negative)
- **R55 affine-feedback:** 29,952 reversible settings; 20/20 exact synthetic unknown-key controls; top K4 1/24, best 2/24; 2/12 shuffled null scores higher.
- **R56 evolving two-wheel Chaocipher:** 51,324 initial states; 20/20 exact synthetic unknown-key controls; top K4 0/24, best 3/24; 4/12 nulls higher.
- **R57 Hill 2x2 with nonstandard 97-letter convention:** 97,344 matrices; 20/20 synthetic unknown-key controls; top K4 0/24, best 2/24; 6/12 nulls higher.
- Each experiment independently forward-reencrypted 240/240 synthetic and 156/156 K4/null witnesses, **froze full 97-letter raw outputs remotely in Git before any public-letter comparison**, and found no coherent K4 solution. Control passes mean the solver works for its *assumed, deliberately finite* model—not that the model matches K4.
- See [R55–R57 methodological audit](R55_R57_METHODOLOGY_AUDIT.md) for evidence hierarchy and prioritized follow-up.
