# R121 Erratum 1 (Claude Code, 29 Nov 2026): the suggested "possible next step" is withdrawn

Affected ledger IDs: L209 (interpretation only; no count or verdict changes)

Validation: prompted by the 29 Nov 2026 preliminary review of R120–R121, relayed by Tyler. It notes that the 8
FEASIBLE vectors were selected by the published letters, and that crib-selected survivors must not seed blind K4
candidate generation. That is the project's separation of exact exclusions from blind recovery (`r53/BLIND_RULES.md`,
`audit/PLAINTEXT_PROGRESS.md`).

Independent review: NONE (one model).

## Correction
**What was wrong.** The last bullet of `r121/RESULT.md` under "What this means" proposed fixing a FEASIBLE vector and
its state class, and then attempting recovery with the key given. That would use crib-selected information to
construct candidates, which the blind rules forbid. **The suggestion is withdrawn.**

**The supported reading:**
- The 8 FEASIBLE vectors stay documented as *not excluded* by the published letters.
- They are **not** targets or seeds for any blind K4 search.
- A future blind run may cover this family only through its own independently justified registration. That run must
  generate candidates without reference to R121's survivor list, and evaluate the published letters only after its
  outputs are frozen.

The frozen R121 files, verdicts and counts are unchanged.
