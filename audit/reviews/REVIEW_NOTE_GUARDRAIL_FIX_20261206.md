# Review-note guardrail gap — prospective fix (6 Dec 2026)

Affected ledger IDs: none. This is a prospective policy/checker correction; no historical ledger promotion, no frozen evidence changed.

Validation:
- **Reproduced failure mode from P24 (PR #149):** `audit/reviews/P24_TURNING_GRILLE_FEASIBILITY_20261206.md` was introduced in commit `6857810d6e` without `Validation:` or `Independent review:` literal fields, while neither `LEDGER.md` nor a policy file was edited in that commit. The then-current `check_ledger()` returned immediately when neither a ledger/policy edit nor a review note requiring a ledger edit was considered. When `LEDGER.md` was edited later in the same PR, the accumulated diff exposed the malformed review note and its two fields were corrected in commit `3fbb472bee`. This is deterministic validation coverage, not evidence of intermittent nondeterminism.
- **Correction:** for any newly added `audit/reviews/*.md` evidence note, validate `Affected ledger IDs:`, `Validation:`, and `Independent review:` even if `LEDGER.md` and policy files are unchanged. Require literal unindented field labels rather than a matching substring embedded in Markdown headings or unrelated prose. Continue requiring a new note for ledger or policy edits and a genuinely independent reviewer for any promotion claim.
- **New synthetic regression fixtures** in `audit/tests/test_guardrails.py`: malformed note with no ledger/policy change must fail; heading-only labels must fail; complete note with no ledger/policy change must pass; a note claiming promotion without a named independent reviewer must fail even without a ledger edit.
- Run `python3 -I audit/tests/test_guardrails.py` and repository CI. The existing base-branch checker is also run on the PR in CI. This review is a scoped source fix and **not** an independent mathematics or cipher audit.
- No known K4 plaintext, clue position, ciphertext, or candidate is used in these tests. No blind generator inputs or published result artifacts are modified.

Independent review: NONE (ChatGPT authored this fix; synthetic tests and CI provide engineering validation, not different-model scientific review).

**Limit:** This structural check still cannot prove that the prose under each field is truthful, that reviews are independent, or that cipher equations are correct. Those remain reviewer responsibilities. The note schema is enforced prospectively for newly added review notes only.
