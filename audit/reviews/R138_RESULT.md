# R138 result note: word-model solver for two unknown permutations (development)

Affected ledger IDs: L227 (new).
Validation:
- **Run:** one bounded run COMPLETE (`r138/RESOURCE_LOG.json`). Every stage bar is recomputed in `r138/RESULTS.json`
  from saved outputs.
- **Encoding:** the panel encoding reproduces all 68 true plaintexts exactly before any search.
- **Objective:** computed in the same frozen binary.
Independent review: NONE. This is same-model development work on spent panels, and no ledger promotion is made.

Result: the objective passes on both lines. Conditional recovery passes with true A (47/48 two-rotor, 19/20
two-alphabet) and fails with true B (two-rotor 45/48 with one cell at 4/6; two-alphabet 15/20). The joint stage was not
run, as registered. No exclusion; no K4. Details: `r138/RESULT.md`.
