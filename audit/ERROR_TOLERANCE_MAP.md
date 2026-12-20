# Error-tolerance map, first pass (charter Phase 3)

Claude (Opus 5.5), 20 Dec 2026, for Tyler McGovern. Desk work on `LEDGER.md` only: no K4 computation, no new
exclusion, and no existing row edited.

## Why it matters
Most exact exclusions assume that the carved ciphertext and the 24 published letters are exactly right (class E0).
Sanborn has said the coded text contains errors, and K2 needed a carving correction. One error of the wrong kind can
falsely exclude the true method. In the R82 review, one wrong published letter excluded a true plant 3,982 times in
4,000.

The charter's classes (§8) are:

| Class | Error |
|---|---|
| E1-crib | One wrong published letter (tested as DROP: each of the 24 set aside in turn) |
| E1-shift | The second published run moved by ±1 or ±2 relative to the first |
| E1-indel | One ciphertext letter dropped or inserted between or before the runs |
| E1-state | One lost or doubled key-state update |

Under E1-shift and E1-indel there are two sub-cases. Either the key index stays with the intended position while
the carved letters move, or the carved positions are right and the key index moves. In-place keys that depend on
position (progressive, running, Gromark, autokey) behave differently in the two.

## The major families, hand-checked
"Crib-free evidence" is evidence that does not use the published letters at all, so a wrong or shifted letter cannot
weaken it.

| Family (rows) | E1-crib | E1-shift / indel | Crib-free evidence | Re-check priority |
|---|---|---|---|---|
| Periodic in place, any alphabets (L03, L04, L21, L89) | Yes: L35 keeps m 1–25 with any one letter wrong, m 1–24 with two; per-slot bijections reopen only m 10 and 25 | Untested | **Yes:** L89's same-column repeat statistic disfavours m 1–9, 11–19, 22–24, 26… whatever the published letters | Low |
| Progressive key (L13) | Yes (L35; R141) | **Yes (R141, L230):** ±1, ±2 slips and a key-stream slip, settings with ≥3 checks | Partial (blind rounds of related keys) | Done |
| Gromark / any decimal stream (L14, L141) | Yes (L35; R141) | **Yes for L14 (R141, L230):** ±1, ±2 slips; L141 untested | Yes: several strict-blind Gromark runs (L111, L122, L129–L131), no signal | Done for L14 |
| Linear recurrences (L15, L49, L203–L209) | Yes for R115–R121 (DROP) | Untested | Partial | Medium |
| Ciphertext autokey (L17) | Yes (R141) | **Yes (R141, L230):** one slip at every position 34–63; stands at short and middle lags only (plain-alphabet rank 1–40 and most of 42–65; cipher-alphabet rank 1–26) | No | Done; long lags undecidable |
| Plaintext autoclave (L27, L58) | Not recorded | Untested | Partial (L144 affine feedback, blind) | Medium |
| Given running keys and dates, two free alphabets (L16, L19, L90) | Not recorded | Untested | No | Medium: L90's chance pass rate (4.7e-4) limits power at scale |
| Unknown English running key (L31) | n/a (STAT only) | Untested | No | Low: not an exclusion |
| Multi-clock keys (L36) | Yes for pairs | Untested | No | Medium |
| Keyword families without a period (L172, R83a) | Yes | **Yes** (SHIFT) | No | Done |
| K1/K2 method with new keywords (L166, R76) | Yes | **Yes** (H6, ±1 and ±2) | Yes (blind) | Done |
| Stepping rotor and stepped Quagmire (L176, L177, L181, L182) | Yes | Omission tested in R93 only | Yes (blind, R87/R88) | Medium for L176–L177 |
| Construction-lane checks (L187–L190, L196–L197, L216–L223) | Yes | Mostly untested | Some | Medium |

## First re-check (done: R141, L230)
Progressive key, decimal Gromark and ciphertext autokey, in place, under E1-shift (±1, ±2, both sub-cases) and
E1-indel (one dropped or inserted ciphertext letter at every position between the runs). These are the simplest hand
methods with strong exact checks that have never been tested against a carving slip.

The round would be type B: exact, crib-assisted, counts only. It would emit no plaintext, have a correctness gate on
planted errors first, and run K4 plus shuffles for the chance rate.
- **A family that stays excluded** gains an E1 tolerance tag.
- **A family that becomes feasible for K4 but not for the shuffles** is a lead. It could only be followed by a
  separately registered blind run.

## Appendix: keyword scan of all 100 exclusion rows
Automatic, from each row's text (regular expressions for DROP / one wrong letter, shift and omission wording). It
misses coverage recorded elsewhere (for example L35 for L03, L04 and L13) and may count a mention that is not a
test. Use the hand-checked table above for decisions.

| ID | Scope (first words) | DROP / one wrong letter | Shift between the cribs | Indel / omission |
|---|---|---|---|---|
| L01 | Any pure permutation of the 97 letters | — | — | — |
| L02 | In-place fixed monoalphabetic (incl. Atbash, affine) | — | — | — |
| L03 | In place, periodic, 8 variants | — | — | — |
| L04 | In place, periodic, 16 pairs, additive / Beaufort | — | — | — |
| L05 | Multiplied periodic c = a·p + k | — | — | — |
| L06 | Complete columnar, w 2–10 (all orders) + periodic 1–14, 8 variants | — | — | — |
| L07 | Circular routes (9,312) + periodic | — | — | — |
| L08 | Padded double grids (242) + periodic | — | — | — |
| L09 | Fold (946) and back (6) maps + periodic | — | — | — |
| L11 | Direct Hill 2×2–5×5, all alignments, AZ or KRYPTOS | — | — | — |
| L12 | Trifid: 4 arrays, periods 1–97, 6 orders | — | — | — |
| L13 | Progressive key (v4 spec) | — | — | — |
| L14 | Gromark / any decimal stream, any cipher alphabet, plain AZ or KRYPTOS | — | — | — |
| L15 | Base-26 lagged-Fibonacci, L 2–8, both taps, any cipher alphabet | — | — | — |
| L16 | Free-alphabet keystreams: K1–K3 running keys (both directions, both ranks), K2 coordinates | — | — | — |
| L17 | Ciphertext autokey, free alphabet, free seed | — | — | — |
| L19 | K1–K3 running key, fixed alphabets; physical overlays; self-fold | — | — | — |
| L20 | Tableau stepping (homogeneous arithmetic only) | — | — | — |
| L21 | Per-slot arbitrary bijections, in place | — | — | — |
| L27 | Plaintext autoclave: free cipher alphabet, fixed plain/feedback AZ or KRYPTOS ranks, both | — | — | — |
| L31 | Unknown English running key, direct alignment; 16 alphabet pairs x 3 operations x 4 key al | — | — | — |
| L35 | Robustness of exact exclusions to carving errors (K2 precedent) | yes | — | — |
| L36 | "Multi-clock" key in place: key = sum of 2–4 periodic keys (= stacked chained-alphabet Vig | yes | — | — |
| L37 | World Clock text as running key | — | — | — |
| L38 | 24-face drum transposition (write in rows of 24, read by faces: 24 starts × 2 directions × | — | — | — |
| L39 | Clock as lookup table. (a) Each face has its own keyed alphabet built from its text (full/ | — | — | — |
| L40 | Tyler's hour-index keys: each face's hour number selects a letter from its text, giving 24 | — | — | — |
| L41 | Clock-keyword columnar transposition (BERLINCLOCK, WELTZEITUHR, EASTNORTHEAST, ALEXANDERPL | — | — | — |
| L42 | Clock orientation (orientation.py; 1972 photo L0328-0018, tower and clock coordinates, cro | — | yes | — |
| L49 | Legacy keystream generator, in place (lin_recur.py; Tyler: identify the algorithm): key = | — | — | — |
| L50 | Tableau-path masks, in place (tableau_paths.py): the key read off the physical KRYPTOS tab | — | — | — |
| L53 | Decidability of per-slot arbitrary alphabets at the open periods (L21: m 8, 11, 12, 13, 16 | — | — | — |
| L58 | In-place plaintext-feedback autoclave with different plaintext/feedback alphabets AZ/KRYPT | — | — | — |
| L61 | Pre-registered masking rule (protocols/L61_PREREGISTRATION.md, sha256 fa3f9a2d…6e3118; hil | — | — | — |
| L75 | R23 clock/world-rose 48-state cycle (24 hours, 16 winds), 97=48+1+48 speculative route plu | — | — | — |
| L77 | R23 historically transcribed 1969-72 and 1980s/mixed city-name face strings, clock face st | — | — | — |
| L78 | R23 conditional 42-character anchor gap / 7 world-clock faces = 6 ciphertext positions per | — | — | — |
| L79 | R23 speculative 97 = 424 + 1: four 24-face row passes, one fixed character, constrained re | — | — | — |
| L88 | Square/half-alphabet families, in place: Playfair, two-square, four-square, Bifid 5×5, Pol | — | — | — |
| L89 | Per-column repetition invariant, every period 1–48 (period_repeats.py). For any in-place c | — | — | yes |
| L90 | Keystream oracle (key_oracle.py): c = CA[PA⁻¹(p) ± k] with BOTH alphabets arbitrary and a | — | — | — |
| L91 | Trifid with an ARBITRARY 27-symbol cube (26 letters + one extra), every period 1–97 and ev | — | — | — |
| L95 | Independent necessary-constraint Trifid audit of R26 L91 (arbitrary 27-symbol cube; all p= | — | — | — |
| L96 | R28 K0 Morse plaintext-letter key (all isolated E kept), 3 provisional inscription orders, | — | — | — |
| L97 | R28 K0 Morse dots/dashes re-encoded from photo-derived letter transcripts; dot=0/dash=1 an | — | — | — |
| L109 | R30 follow-up (Tyler: "you must start with K4's original ciphertext; the known words shoul | — | — | — |
| L111 | R31 STRICT BLIND original K4 ciphertext, 5-digit Gromark (all 100,000 primers × four fully | — | — | — |
| L114 | R32 STRICT BLIND F1 (k4kit/r32/PREREGISTRATION_R32.md; original protocol hash 7e8103d7…). | — | — | — |
| L115 | R32 STRICT BLIND F2: double rotations at every w1,w2 in 4…28, CW/CCW, forward/inverse, bot | — | — | — |
| L118 | R33 STRICT BLIND keyed irregular columnar transposition with sculpture words KRYPTOS / PAL | — | — | — |
| L121 | R34 E1 STRICT BLIND (r34/PREREGISTRATION.md, harness L120): Carter vol. I × keyword irregu | — | — | — |
| L122 | R34 E2 STRICT BLIND: 7-digit chain addition (all 10⁷ primers) × 41 K3-style route-orders ( | — | — | — |
| L124 | R34 E3 STRICT BLIND: Carter vol. I × all 5,000 double rotations (w1, w2 ∈ 4..28, CW/CCW, f | — | — | — |
| L126 | R35 P0 STRICT BLIND: K1–K3 plaintext as 97-letter running-key window, 5,000 opposite-direc | — | — | — |
| L127 | R35 P1 STRICT BLIND: Carter & Mace running key, opposite-direction K3-shaped double rotati | — | — | — |
| L129 | R36 P2 STRICT BLIND: direct Gromark 5-primer chain addition, bases 3..12, 16, 20 and 26, 1 | — | — | — |
| L130 | R37 P3 STRICT BLIND: direct Gromark 5-primer bases 5,10,12,26 and 48 fixed combinations of | — | — | — |
| L131 | R38 P4 STRICT BLIND (ChatGPT): direct Gromark 5-primer, bases 5, 10, 12, 26, with the ACA | — | — | — |
| L134 | R40 STRICT BLIND, FREE PLAINTEXT ALPHABET (r40/PREREGISTRATION.md, sha256 5f2f233f…): ciph | — | — | — |
| L135 | R41 STRICT BLIND, FREE PLAINTEXT ALPHABET, SUBSTITUTION THEN TRANSPOSITION (r41/PREREGISTR | — | — | — |
| L136 | R42 STRICT BLIND, FREE CIPHER ALPHABET (r42/PREREGISTRATION.md, sha256 956c59f5…): plainte | — | — | — |
| L141 | Sealed crib-assisted check (after freeze): in-place decimal Gromark × keyword alphabet on | — | — | — |
| L143 | Claude R52/R52b HISTORICAL CRIB-CONDITIONED SCREEN (unmerged PR #12): 47 chain-addition fa | — | — | — |
| L144 | R55 STRICT BLIND affine feedback, reversible plaintext/ciphertext feedback lags 1–8, 29,95 | — | — | — |
| L145 | R56 STRICT BLIND evolving two-wheel substitution (Chaocipher update), 987 generic word-key | — | — | — |
| L146 | R57 STRICT BLIND Hill 2x2 mod 26 with invertible first coefficient, 97,344 keys and nonsta | — | — | — |
| L152 | R63 STRICT BLIND (Claude Code): running keys that are NOT English, plaintext ordinary Engl | — | — | — |
| L154 | R65 (Claude Code): fresh-null retest of R64's GERMAN stage-1 route gap, plus R65b implied- | — | — | — |
| L155 | R66 STRICT BLIND (Claude Code): homophonic substitution (frequency masking) with a transpo | — | yes | — |
| L157 | R68 STRICT BLIND (Claude Code): classic keyed ciphers whose key advances along a carved pa | — | — | — |
| L163 | R73b (Claude Code): R26 retry with letter-model scoring of unknown words, then K4. R26 as | — | — | — |
| L164 | R74 (Claude Code): K1 → K3 → K2 substitution–transposition–substitution, from ChatGPT's PR | — | — | — |
| L165 | R75 (Claude Code): identify K4's method class. Fixed-method families, blind: F1 two keywor | — | — | — |
| L167 | R78 (Claude Code, Fable): the self-keyed cipher of r77 H11, decided for every rearrangemen | — | — | — |
| L169 | R79 (Claude Code): r77 H7 (keyword + ciphertext feedback; keyword + K1–K3 text streams), r | — | — | — |
| L170 | R81a (Claude Code): R79's keyword families on the PALIMPSEST and ABSCISSA alphabets (G5), | yes | yes | — |
| L172 | R83a (Claude Code): exact checks, for every key, of four keyword families with no fixed pe | yes | yes | — |
| L176 | R87 (Claude Code): one stepping rotor (RX, Hebern type) with an unknown wiring (any of 26! | yes | yes | — |
| L177 | R88 (Claude Code): stepped progressive Quagmire with ONE free alphabet (RQ): fixed alphabe | yes | yes | — |
| L178 | R89 (Claude Code; design by ChatGPT): F26/F26L using the actual PR #99 list of 20 alphabet | — | — | — |
| L179 | R90 (Claude Code): F26/F26L over the 15 original-design alphabet classes omitted by R89: O | yes | — | — |
| L181 | R92 (Claude Code): R87's single stepping rotor with a step-boundary phase (RXP): s_i = dfl | yes | yes | — |
| L182 | R93 (ChatGPT): exact-only wider nonzero-phase single rotor, arbitrary 26-contact wiring; i | yes | — | yes |
| L187 | R98 (Claude Code; Tyler 24 Nov "Go for it & all necessary follow on actions..."; construct | yes | — | — |
| L188 | R99 (Claude Code; Tyler 24 Nov "Go for it & all necessary follow on actions..."; construct | yes | — | — |
| L189 | R100 (Claude Code; Tyler 24 Nov "continue with the plan", PR #113 plan; construction-disco | yes | — | — |
| L190 | R101 (Claude Code; Tyler 25 Nov "Stick with the plan developed that is in git, we are good | yes | — | — |
| L196 | R108 (Claude Code; Tyler 27 Nov 'Do the 4 proposals then we'll do the audit'; proposal P4) | yes | — | — |
| L197 | R109 (Claude Code; Tyler 27 Nov; proposal P1; amendments 1-2 approved by Tyler before the | yes | — | — |
| L203 | R115 (Claude Code; Tyler 27 Nov 'continue on along with any logical next steps'; fallback | yes | — | — |
| L204 | R116 (Claude Code; Tyler 28 Nov 'I approve all of them'; proposal P8): CRIB-ASSISTED exact | yes | — | — |
| L205 | R117 (Claude Code; Tyler 28 Nov 'I approve all of them'; proposal P6): CRIB-ASSISTED exact | yes | — | — |
| L207 | R119 (Claude Code; Tyler 28 Nov 'I approve all of them'; F2 rank 1; R73-class, EXPLORATORY | yes | — | — |
| L209 | R121 (Claude Code; Tyler 29 Nov 'Yes, start'; proposal P10; Amendment 1 under Tyler's stan | yes | — | — |
| L216 | R128 (Claude Code; Tyler 30 Nov 'Do all of them', R126 option 3; P12; F2 ranks 2-3 in the | yes | — | — |
| L218 | R130 (Claude Code; P21, F4 rank 1; 5 Dec 2026 workflow: independent construction research, | yes | — | — |
| L219 | R131 (Claude Code; P22, F4 rank 2; 5 Dec 2026 workflow: independent construction research, | yes | — | — |
| L220 | R132 (Claude Code; P25; Tyler 6 Dec standing authorization, 'The priority remains finding | yes | yes | — |
| L222 | R134 (Claude Code; P29; Tyler 6 Dec 'Do all 3', choice of texts delegated to Claude Code; | yes | yes | — |
| L223 | R135 (Claude Code; P30; Tyler 6 Dec 'I need you to solve it & get a good legit guess with | yes | — | — |
