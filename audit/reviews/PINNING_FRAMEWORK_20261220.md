# Pinning framework, SAT backend and CI step (standing procedure from Tyler, 20 Dec 2026)

Affected ledger IDs: none. This is tooling and procedure; no K4 contact.
Validation: `k4kit/pinning/test_pinning_solver.py` passes locally. It:
- reproduces R142's feasibility check on 8,000 random pin sets, with and without DROP;
- confirms 25 R142-style plants;
- reproduces R141's plain-rank autokey check on 300 random cases;
- matches the SAT backend against the pin check on 40 cases;
- recovers a planted 6-swap plugboard with SAT.

The guardrail workflow gains one step that installs numpy 2.2.6 and python-sat 1.9.dev27 and runs those tests. The
SAT tests skip if python-sat is missing.
Independent review: NONE (one model).

## What changed
- **`k4kit/pinning/pinning_solver.py`.** It has:
  - the generic pin feasibility check (consistency and injectivity, with DROP and carving-slip helpers);
  - the entropy budget filter, the chance-rate estimate and the completion count;
  - `PermSAT`, a python-sat (CaDiCaL) backend with one-hot permutations, pins, bounded involutions (plugboards) and
    model enumeration.
- **`audit/PINNING_PROCEDURE.md`.** It records Tyler's standing changes (17:28 CST): the budget filter, the pinning
  invariant, solver selection, outcome semantics and the priority list. It also records where the relayed plan
  conflicts with G3: crib-pinned completions are never decoded.

## Deviation
The first push (43312e5) put the code in a new top-level `tools/` directory. It also changed the workflow without a new
review note. CI failed on both counts: "tools/: new top-level directory" and "workflow changed without a NEW
audit/reviews/*.md evidence note". This commit moves the code under `k4kit/` (an allowed top-level directory) and adds
this note.
