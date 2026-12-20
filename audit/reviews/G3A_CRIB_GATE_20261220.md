# G3a: quick early reject of produced plaintexts (published-letter gate)

Affected ledger IDs: none. This adds a procedure rule and a tool; no result changes.
Validation:
- `audit/tests/test_crib_gate.py` passes: thresholds at 24, 23, 20, 19 and 0; invalid candidates; the features-row
  report; create-only output.
- The new step in `k4-research-guardrails.yml` runs those tests in CI.
- On r137's frozen outputs, run after the registered result, the gate reproduces the pipeline's clue count for K4
  (X067, 2/24) in 0.05 s (`r137/evaluation/post_result/`).
Independent review: Tyler McGovern (owner) set the rule in chat on 20 Dec 2026 at 10:42 CST: "it should be a quick early
reject for produced plaintext solutions". Claude wrote the tool and the text. No ledger promotion.

The rule is in `audit/FUTURE_TEST_GUARDRAILS.md` under G3a, with a new item in the reviewer checklist. It applies from the
next registration onward. r136 and r137 ran under their own registrations, which put the comparison last.
