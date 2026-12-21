# Standing procedure: entropy budget, pinning framework and SAT backend (from 20 Dec 2026)

Tyler, 20 Dec 2026, 17:28 CST: "Here are some changes I want you to make going forward. After you make these, please
proceed with the next rounds until you solve k4." The changes came from an outside review he relayed. This file records
how they are applied. It adds to the charter, `r53/BLIND_RULES.md`, G3 and G3a, and replaces none of them.

## 1. Entropy budget filter (before any readiness is written)
The 24 published letters carry about 113 bits of direct constraint. Estimate a family's effective free-key entropy
with `k4kit/pinning/pinning_solver.entropy_bits` (structural labels plus the free parameter; one free alphabet = 88.4 bits).

| Zone | Bits | Rule |
|---|---|---|
| TARGET | ≤ ~100 | Exact or SAT methods can settle it from the published letters |
| PINNING_AND_SOLVER_REQUIRED | ~100–180 | Register only with a pinning argument and an exact solver; hill-climbing alone is not enough |
| STOP | > ~180 | Do not register |

Examples:
- R142 is 106 bits (pinning plus an exact check).
- Two free alphabets are 176 bits; R140 showed them not blind-recoverable, and SAT does not rescue them.
- Long-lag autokey and periodic keys with m 53–96 are not registered.

## 2. Pinning framework (`k4kit/pinning/pinning_solver.py`)
A family is declared as a pin function: per setting, which entry of the free parameter each published letter
addresses, and the value it forces there.
- **Feasibility.** A setting is feasible iff its pins are consistent and injective. DROP and the carving-slip modes
  are shared helpers.
- **Regression tests.** `k4kit/pinning/test_pinning_solver.py` reproduces R142's check and R141's plain-rank autokey
  check.
- **Pinning invariant.** The free parameter's evolution must be driven by the structured half or by position, never
  by its own output. A family that breaks the invariant is not a pin family; it is the R140 case.
- **Design-time requirements:**
  - a small expected chance rate. At least 20 distinct pinned entries out of 24 is a sufficient guide, not a required
    one: a repeated pin is an exact consistency check (1/26) and makes the check stronger. Report distinct pins, repeated
    pins and the implied chance rate (clarified 20 Dec for R143);
  - the completion count recorded;
  - the expected chance survivors (`expected_chance`) small against a 200-shuffle null.
- **Solver selection:**
  - a small completion space → exact enumeration of counts;
  - a combinatorial free parameter (plugboard, restricted permutation) → the SAT backend (`PermSAT`, python-sat
    CaDiCaL);
  - otherwise → do not register.

## 3. Outcome semantics (all type B rounds)
| Outcome | Verdict |
|---|---|
| UNSAT, or zero feasible settings | EXCLUSION_STANDS |
| Feasible settings at or below the shuffle maximum | EXCLUSION_WEAKENED; reopens nothing |
| Feasible settings above every shuffle, or a unique or small model set where the null has none | ABOVE_CHANCE: a lead only, reported as counts with permutation p = (1 + #shuffles ≥ K4)/201 |
| No answer within the budget or search cap | UNDECIDED, never an exclusion |

**From a lead to text.** A lead needs a separate settings-extraction readiness, approved by Tyler. Its blind round
then needs planted controls, a freeze, the post-freeze 24/24 check (G3a) and a whole-text English review. A count-1
survivor is weak by construction. **Cross-implementation agreement** (a second, independent checker) is required for
any result that closes a family or produces a survivor.

## 4. Where the relayed plan conflicts with existing rules (kept as is until Tyler changes them)
- **Ranking crib-pinned completions with a language model.** That decodes plaintexts from keys completed with the
  published letters. G3's last bullet forbids it: "Crib-assisted experiments must not emit decoded plaintexts or
  complete missing key letters…". So the language model is used only inside blind rounds. Changing this is Tyler's
  call.
- **"m 27–29 exhaustive enumeration."**
  - Counts-only feasibility has no power there: every setting fits the 24 letters.
  - Enumerating completions and scoring them is the G3 case above.
  - The crib-free L89 statistic already disfavours m 27 (and is compatible with 28 and 29).

  Not run. Periods 28–29 stay OPEN (L03).
- **"Confirmed by the Paradigm oracle."** It is never used during search (charter §12). Only Tyler submits, and only a
  promoted candidate.

## 5. Priority list (as relayed) and current disposition
| # | Item | Disposition |
|---|---|---|
| 1 | Pinning framework and SAT backend | Done: `k4kit/pinning/pinning_solver.py`, tests pass |
| 2 | Periodic m 27–29 | Not run (§4) |
| 3 | K3 double rotation + keyed substitution | Fixed-alphabet versions are covered (L115, L124, L126, L127, L135, L150). **R143 done: EXCLUSION_STANDS (L232)** |
| 4 | Rotor machine without reflector + plugboard ≤ 6 pairs (SAT) | Deferred: ~66 bits but about 7 × 10⁸ rotor settings, each needing a bombe-style plugboard search (~10¹² operations per ciphertext × 201). Reopen only in a narrower form (historical rotor sets, fixed rings). Historical note: the reflectorless Enigma A/B had no plugboard and unpublished wirings, so a plugboard with published (military) wirings and no reflector is a constructed combination. It gets a weak rating, stated in its registration |
| 5 | Keyword-derived masking + keyed substitution | Queued; check R135 and L26 first |
| 6 | Homophonic + transposition | Queued; check R66 first |
| 7 | Carving-slip re-runs over `audit/ERROR_TOLERANCE_MAP.md` | Continuing (R141 done) |
| — | R142 (keyed + free two-rotor) | Done: EXCLUSION_STANDS in every mode (L231) |
