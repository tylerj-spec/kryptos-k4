# P32: reversible hand-workflow grammar and novelty audit (Claude Code, 7 Dec 2026)

**Work package:** P32 of `audit/reviews/CONSTRUCTION_FIRST_STRATEGY_REVIEW_20261206.md`. **Synthetic only.** No K4
ciphertext, published letter or position is read by any file here.
**Affected ledger IDs:** none.
**Independent review: NONE** (one model).

**Files:**
- `grammar.py`: stages with forward and inverse, and workflows.
- `test_p32.py`: anchors, exhaustive toys and random round trips (`python3 -I audit/p32/test_p32.py`, ALL PASS).

## 1. The grammar
Every stage comes from the operation vocabulary that P31 documented (`audit/p31/ATLAS.md` §4) and carries a tier tag.

| Stage | Operation | Tier | Inverse |
|---|---|---|---|
| `keyed_alphabet` (prefix, ACA columnar) | Keyword alphabets, e.g. KRYPTOS → `KRYPTOSABCDEFGHIJLMNQUVWXZ` | DOC (O2); ACA form INF | n/a |
| `Tableau` (VIG, VARB, BEAU; PA, CA, KN) | Chart lookup with a written key (O2, O3) | DOC | Exact |
| `Periodic` schedule | Keyword written repeatedly (K1, K2) | DOC | n/a |
| `Routed` schedule | Keyword read off a sheet along a route | INF (R76 H2 family) | n/a |
| `Running` schedule | Key letters from a text | SPEC (K-e, K-f) | n/a |
| `Autokey` schedule (pt or ct) | Content-keyed key | RIVAL | Exact, sequential |
| `Explicit` schedule | Arbitrary letters (pad) | RIVAL; ABSTAIN control | n/a |
| `Tableau(slips=…)` | Key letter mis-written at lookup (K1 type) | DOC (O8) | Exact, from the workflow |
| `SheetTurns` (widths, cw/ccw, registered filler) | Quarter turns of complete sheets (K3); filler cells (O9) | DOC; padding INF | Exact |
| `Columnar` | Keyed complete columnar | RIVAL | Exact |
| `Omit` | Ciphertext letter deleted at carving (K2) | DOC (O7) | From the witness record only |
| `Respell` | Plaintext misspelling (K2, K3) | DOC (O8) | From the witness record only |

**Description length** (`Workflow.description_length`) counts free parameters: keyword letters, phase, widths, slips,
edits, plus one per stage. It is the complexity cap that P33 registers. A workflow cannot memorise a ciphertext
without paying for it here. An `Explicit` key costs one parameter per letter.

## 2. Tests (`test_p32.py`)
- **Real-construction anchors:**
  - the grammar reproduces K1 (PALIMPSEST), K2 (ABSCISSA plus the carving omission of S at K2 position 362, with the
    inverse restoring the plaintext) and K3 (rows of 42, turn, rows of 14, turn) letter for letter;
  - K1 is also reproduced from the intended spelling ILLUSION with the key slip C at index 56 (P31 W2);
  - the K3 double turn equals R72's arithmetic: plaintext position = 251 × ciphertext position (mod 337), i.e. "take
    every 251st letter".
- **Exhaustive toys:**
  - each tableau mode is a bijection with exact inverse, over 3 modes × 20 random alphabet triples × 26 keys;
  - every quarter turn of every complete sheet up to 120 cells, in both directions, is a permutation.
- **Random round trips:** 3,000 random workflows decrypt exactly. They use lengths 63–120, misspellings, two-turn
  sheets with filler, all schedules, slips, all three modes and omissions.
- **Independent code path:** `audit/p31/verify_p31.py` implements the tableau and the sheet turn separately, and it
  agrees on the same anchors.

## 3. Novelty audit: grammar families against the ledger
"K4 status" is what the ledger records for the family on K4. Rows were read in `LEDGER.md` on 7 Dec 2026.

| Grammar family | Nearest tested equivalents | K4 status |
|---|---|---|
| Tableau + Periodic, KRYPTOS or AZ alphabets | L03, L04, L05; one-error robustness L35 | EXCL (periods 1–26 and more) |
| Tableau + Periodic, keyword alphabets | R76 H1X / L166 (77,229 alphabets, periods 2–24, 34–48) | NO_SOLUTION, including ±1, ±2 shifts between the published strings (R76 H6) |
| Tableau + Routed keyword | R76 H2X / L166 (64,782 routes, periods 2–24, shifts) | NO_SOLUTION |
| SheetTurns (text) + Tableau | L47, L48 (K3 double turns at every grid size 2–48 + periodic); R76 H2bX; L161 | EXCL / NO_SOLUTION. Text transposition must also fix the 24 published positions (ATLAS K-j) |
| Two Tableau stages | L36 (summed periodic), R75 F1 (L165), R80a (L171), R84 (L173) | EXCL (periodic) / NO_SIGNAL (blind) |
| Tableau + Running | L16, L19 (K1–K3 texts), L149/L150 (unknown English, STAT), R132/R134/R135 (690 documents, fixed alphabets and one free alphabet) | EXCL for the named texts; STAT for unknown English |
| Tableau + Autokey | L17, L27, L58, L169, L188 (R99), L189 (R100), L190 (R101), L197 (R109) | EXCL / FEAS by lag; some OPEN |
| Tableau + Explicit (pad) | F5 review | No unique solution exists (ABSTAIN class) |
| Columnar + Tableau | L06 | EXCL (w 2–10 + periodic) |
| Any family + Omit between the published blocks | R76 H6 (its own families); R135 lists it as not excluded | **Not stated for most families** (see §4) |

## 4. P32 decision
**GO criterion** (strategy review): a shortlist of at most 3 distinct families with a real source or strong
construction rationale, nontrivial synthetic distinguishability, and no previously tested equivalent.

**Result: NOT MET for new K4 candidate families.**
- Every family the documented vocabulary generates has a tested K4 equivalent (§3).
- Going beyond the vocabulary needs a SPECULATIVE stage resting on K-b/K-c/K-d/K-g. The P31 GO rule forbids treating
  those as sourced, and the strategy review forbids inventing a 97-position chart to force compatibility.

**What P32 does provide:**
1. **A registered grammar for P33.** P33's laboratory tests recognition capability, not novelty on K4. Its menu is
   drawn from the grammar's DOC, INF and RIVAL families, so that a recogniser is tested on constructions Sanborn
   demonstrably used, and on the rivals it must reject.
2. **One audit item.** This is the carving-omission robustness of the existing exact exclusions (ATLAS §6 item 1). For
   each position-keyed family not covered by R76 H6, it asks whether the exclusion survives a ±1 key-phase shift
   between carved positions 34 and 64.
   - It is a robustness statement about existing claims, not a new family.
   - It belongs to the C7 kernel audit queue.
