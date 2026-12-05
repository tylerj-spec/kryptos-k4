# F4: historical cipher devices not yet in the ledger (Claude Code, 5 Dec 2026; G0, desk only)

Affected ledger IDs: none. It is a desk catalogue; no experiment was run.

Validation: ledger coverage was checked by searching `LEDGER.md`. None of M-94, Jefferson, Bazeries, M-209, Hagelin,
turning grille, Fleissner or AMSCO appears in it; rail fence and Myszkowski are covered by L48. The power estimates
below are desk arithmetic, to be confirmed by a synthetic gate before any K4 contact.

Independent review: NONE (one model).

**Why now.** On 5 Dec 2026, Tyler adopted the scoped audit's workflow: independent, newly justified construction
research may continue, but no K4 search may depend on S105, S123 or R102–R105. Every item below needs only its own
exact checker, gated on synthetic plants. "Historical cryptographic methods" is a standing high priority
(`audit/ROLLING_QUEUE.md`).

**Masking scope** (F1's rule). Every check below reads the published letters at their published positions. It is
silent on masks that move or merge clue letters.

## 1. Candidates
| Rank | Device | Encryption | Exact check | Expected power with 24 cribs | Prior |
|---|---|---|---|---|---|
| 1 | **M-94 / Jefferson–Bazeries cylinder with a documented disk set** (US Army M-94, 25 published disks; Bazeries 1891, 20 disks) | 25-letter lines; disk order σ is the key; the ciphertext is read from a row g lines from the plaintext row, g chosen per line: c_i = D_σ(i mod 25)[pos(p_i) + g_line(i)] | For each choice of g for the three lines that hold cribs (26³ = 17,576), find a matching of disks to the constrained slots in which each disk is compatible (bipartite matching, exact) | **High.** 24 constraints on 21 distinct slots; slots 21–23 are constrained twice. A random disk satisfies one constraint with probability 1/26, so a full matching at one g-triple has probability about 10⁻⁸, and about 10⁻⁴ over all triples. That assumes the message starts at the first slot; allowing any of the 25 starting slots raises it to about 4 × 10⁻³. A survivor would determine almost the whole decryption | Low. Classic US hand device of 1922–42 with no documented Kryptos link. It is listed because it is exact, high-powered and new |
| 2 | **AMSCO transposition, then a periodic substitution in place** | Keyed columnar with alternating 1- and 2-letter cells, widths 3–9, both starting cell sizes; then the 8 variants with period ≤ 26 | As L47: per rearrangement, the crib equations of the periodic stage (fixed alphabets) | Moderate to high at low periods, as in L47 | Low. An ACA classic, next to the families L47/L48 already exclude |
| 3 | **Turning grille (Fleissner), then a substitution** | 10×10 grille (4²⁵ grilles), 97 letters and 3 nulls, then periodic | Constraint search over grille cells | Unclear: a large key space, and an assumption about where the nulls go. A pure grille is already excluded (L01) | Low |
| — | **M-209 / Hagelin C-38** (pin-and-lug, Beaufort output) | c_i = k_i − p_i (mod 26, by convention), with k_i the number of lug bars whose wheels are active at i | Pins and lugs consistent with 24 implied key values | **Expected none.** Every crib position has at least one wheel pin that no other crib position shares, and the lug counts are free, so almost any 24 values fit. Ciphertext-only attacks need far more than 97 letters | Not proposed: untestable on K4 |
| — | **M-138-A strip cipher; wheel cipher with unknown disks** | as rank 1, with alphabets changed per period | — | None: free alphabets absorb the cribs | Not proposed |

## 2. Recommendation
**Rank 1 first, as an exact, crib-assisted round that depends on no solver result.**
1. **Source and pin the disk alphabets.** Two independent transcriptions each of the M-94 set and the Bazeries 1891
   set, compared letter by letter. A disagreement is a stop condition (an unverified dependency).
2. **Sealed synthetic gate.** Plants enciphered with those disks at random disk orders and line offsets are always
   found, including with one cipher letter wrong (at DROP). Random 97-letter strings give the false-match rate. A
   second implementation, brute force on small cases, must agree.
3. **K4, only after the gate's GO and freeze.** The verdict for each disk set is EXCLUDED, or SURVIVORS (listed with
   their decryptions).
   - A survivor is a possible K4 plaintext: **stop condition 3**, reported for independent review and not submitted
     anywhere.
   - Exclusions are conditional on the published letters and on the disk sets as sourced.

**Cost.** A few minutes of compute. The work is the sourcing and the gate.

Ranks 2 and 3 are kept for later. M-209 and the strip cipher are recorded as untestable at 97 letters, so that they
are not proposed again.
