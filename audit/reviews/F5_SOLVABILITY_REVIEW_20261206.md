# F5: where can a reproducible K4 plaintext still come from? Solvability review and ranked next steps (Claude Code, 6 Dec 2026; desk only)

Affected ledger IDs: none. It is a desk review; no experiment was run and no K4 file was read for it.

Validation: the coverage summary was checked against `LEDGER.md` (L01–L220) and the queue. The information-budget
figures in §2 are desk arithmetic with the formulas shown. The odds in §5 are judgement, labelled as such.

Independent review: NONE (one model).

**Why now.** Tyler, 6 Dec 2026: "The priority remains finding a reproducible K4 plaintext, not simply completing more
experiments." The queue (P1–P25) is exhausted. This note asks whether continuing in the present style can plausibly
produce that plaintext, and what would most raise the odds.

## 1. Position
- **No verified K4 plaintext.** The confirmed position is 5/24 known-letter agreement, of inconclusive significance
  (R127–R129; the lead is closed).
- **Solver reliability is limited** and independent verification is incomplete (Tyler's qualifications, 5 Dec).
- **Coverage:** about 220 ledger rows. The decisive ones are exact crib checks on fixed families; the blind solver
  rounds are statistical and solver-limited.
- **Latest exact rounds:** R130 (M-94 cylinder), R131 (AMSCO with periodic substitution) and R132 (in-place running
  keys from 666 pinned documents, 24 conventions) are all EXCLUDED (L218–L220).

## 2. What 97 letters and 24 published letters can decide
**Exact crib checks.** A family with N settings, each fixing the key letter at every published position, gives an
expected N × 26^−24 ≈ N × 1.1 × 10^−34 chance passes. Such a family is decided at N up to about 10^32. Each free
key letter, free alphabet entry or unknown offset at a published position removes one factor of 26.
- **Decidable:** fixed-tableau periodic keys, keyed transpositions with fixed-tableau substitutions, named running
  keys (R132), structured generators (recurrences, Gromark chains, rotors with fixed wirings).
- **Marginal:** one free alphabet (26! ≈ 2^88 ≈ 4 × 10^26), with power only when the rest is small (R87, R88, R92).
- **Undecidable by the published letters alone:** two free alphabets with an unknown key stream, per-position
  arbitrary key letters (one-time pad, hand-made "coding charts"), or a running key from an unknown text. The
  published letters then only *confirm* a candidate; they cannot generate one.

**Blind recovery from the other 73 letters.** English carries about 1.0–1.5 bits per letter of information, so
about 3.2–3.7 bits of every 4.7 are redundancy. A blind solution exists in principle when the key's entropy per
letter is below that redundancy:
- **English running key:** plaintext and key together carry about 2.6 bits per letter, below 4.7, so a unique
  solution exists in principle. R59 had ~80% power and found no sign of one (L149, STAT).
- **Per-position arbitrary key** (4.7 bits per letter): every 97-letter English text fits. There is no unique
  solution, by any method, without the key material.

**Consequence.** If K4's final stage uses a key that is not derivable from a short rule or a known text (Sanborn's
"coding charts"; "Who says it is even a math solution?"), no amount of cryptanalysis of 97 letters will give a
reproducible plaintext. The project's exact checks can still exclude the derivable alternatives.

## 3. Coverage map (what is excluded, what is statistical, what is open)
| Class | Status | Ledger |
|---|---|---|
| Pure transposition; monoalphabetic in place; square ciphers (25 symbols); Hill direct | EXCL | L01, L02, L88, L11 |
| Periodic in place, fixed alphabets (8 variants, 16 pairs) | EXCL m 1–26 | L03, L04, L35 |
| Periodic with one fixed bijection per column (any alphabets) | EXCL at some m (L21); STAT at m 1–9, 11–19, 22–24, 26, 27, 35–37, 39 (K4 repeats like a non-repeating key); OPEN at others | L21, L53, L89 |
| Transposition (columnar, routes, double rotations, AMSCO, keyed irregular) + periodic or running key | EXCL for the listed families | L06–L09, L114, L115, L118, L121–L127, L219 |
| Running keys: K1–K3 texts, Carter vol. I, five named travel texts, 666 corpus documents | EXCL (fixed conventions) | L16, L19, L90, L109, L111, L159, L220 |
| Running key from an unknown English text (direct; then transposed) | STAT, no signal (~80% power) | L149, L150 |
| Autokey and feedback (plaintext, ciphertext; one and two free alphabets) | EXCL / FEAS by lag; some OPEN | L17, L27, L58, L188–L190, L197 |
| Gromark / chain addition, decimal streams, recurrences | EXCL for the listed bases and orders; 8 order-2 vectors OPEN | L14, L22, L102, L111, L122, L129–L131, L141, L204, L209 |
| Rotors (one stepping rotor, any wiring; phases) | EXCL in scope | L176, L181, L182 |
| Slidefair (fixed and free alphabets), route + Slidefair | EXCL in scope | L187, L196, L205, L207, L216 |
| Devices: M-94 cylinder; Bazeries 1891 cylinder; turning grille | EXCL; incompatible (W); parked (power yes, search too large) | L218, P23, P24 |
| World Clock keys and routes | EXCL in the stated scopes | L37–L41, L75–L79 |
| Masking / pre-encoding layer; nulls; language other than English | OPEN in general; F1 found no mechanism that is both decidable and uncovered | L26, L33, L61, L81, F1 |
| Hand-made charts / one-time key | Undecidable from K4 alone (§2); decidable with a second text in depth (K5, §6) | L26, L34 |

## 4. What the clues imply for the remaining space
- **Position-preserving final stage.** The released clues give plaintext at fixed positions (and NYPVTT → BERLIN).
  That favours a final substitution in place, or a transposition that is undone before the clues apply.
- **The per-column repetition test** (L89) disfavours any periodic in-place key, in any alphabets, at most periods
  up to 39: K4 repeats like a non-repeating key or a transposed text.
- **Non-periodic, in-place, derivable keys** are what remain decidable: running keys from specific texts (R132
  covered the large free corpora), generated streams (largely covered), and keys from the sculpture's own material
  (K1–K3, the tableau, Morse, the clock: covered in their stated scopes).
- **Sanborn's November 2025 clues** (a 1986 trip to Egypt, the 1989 fall of the Berlin Wall) point to *subject
  matter*, which a plaintext can carry under any method. They do not single out a method.

## 5. Honest odds (judgement, not a measurement)
- **The next fixed-family exact check finds K4:** about 1% or less per well-chosen family, and falling as the
  simple, derivable families are used up. Each still has value as a clean exclusion.
- **A blind solver finds K4 in a model the project has already searched statistically:** low. The best primary
  blind result is 5/24, of inconclusive significance against a matched null (R129: p ≈ 0.02, between the registered
  bars).
- **K4's key is not derivable from a rule or a public text** (hand-made charts, an arbitrary stage): in my judgement
  the most likely single explanation of more than three decades of failure by many people, and of this project's
  results. If so, K4 alone cannot yield a reproducible plaintext.
- **A second ciphertext in depth.** Paradigm holds the 97-character K5 ciphertext for future release (charter §1.4).
  If K5 shares K4's keystream and alignment (unknown; the equal length makes it worth preparing for), the key's
  derivability stops mattering. Two English texts under one key carry about 2.6 bits per position against 4.7
  observed, so both are recoverable in principle from 97 positions, and K4's 24 published letters give K5's letters
  at the same positions directly. This is the most promising route to a reproducible plaintext that the project can
  prepare for now without any exposure.
- **The method becomes public:** the charter defines this case. The goal becomes reconstructing and verifying the
  method, as a separately labelled claim.

## 6. Ranked next steps toward a reproducible plaintext
1. **Prepare the K5 depth attack (P26; synthetic only; no decision needed).** L34's kit has only the necessary
   tests; full two-text recovery is not implemented. Build and validate, on synthetic pairs only:
   - shared-key detection (does a pair share a keystream, under which tableau convention and alignment?);
   - two-plaintext recovery from the difference stream with an English model, with and without known letters at
     one text's positions;
   - planted-pair recall and false-detection rates on unrelated pairs.

   Then pre-register the joint K4 + K5 test, so it can run as soon as K5 is released and authenticated under the
   charter's K5 rule. No K4 or K5 data is used until then.
2. **A method-verification protocol (decision for Tyler).** How the project would test a publicly released *method
   and key* (not a plaintext) for exact re-encryption of the 97 letters and agreement with the 24 published letters,
   without anyone opening a claimed plaintext or the Smithsonian images first. This is a scope decision, so it is
   brought to Tyler and not started.
3. **Cheap exact checks chosen by prior.** Named texts tied to the 2025 clues (Berlin 1989, Egypt 1986) or the CIA
   setting, pinned from allowed hosts, can be scanned with R132's code at almost no cost, one registered round per
   corpus. Low prior.
4. **No new masking round.** F1 found no masking mechanism that is both decidable with 24 letters and not already
   covered (L61, L63, L81, L104, L108); this review agrees.
5. **Stop broad blind-solver investment on K4 alone** unless a new model has fresh, independently verified synthetic
   power. R112–R129 spent most of the recent budget for an inconclusive 5/24.

## 7. Decisions for Tyler
- Whether to start item 2 (method-verification protocol). It is a scope change.
- Whether to give item 3 a named-text list (Berlin 1989, Egypt 1986, CIA).
- K5's release status was not rechecked for this note, to avoid exposure to K4 plaintext claims in search results.
  Tyler may know whether it has been released; the charter's K5 rule applies either way.

Without a decision, Claude Code proceeds with item 1 (synthetic development only) under the standing authorization.
