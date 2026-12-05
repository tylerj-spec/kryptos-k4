# R120–R129 audit closeout (Claude Code, 5 Dec 2026): R127–R129 lead closed; R129 erratum; witness rule; priorities

Affected ledger IDs: L217 (status and wording); L208–L216 unchanged.

Validation:
- **Source of the decisions.** Tyler's assessment on 5 Dec 2026, after the merged ChatGPT scoped audit
  `audit/reviews/R120_R129_CHATGPT_SCOPED_AUDIT_20261202.md` (PR #144).
- **Checked by Claude Code against the repository:**
  - the R129 sentence the audit flags (`r129/RESULT.md`, scorecard item 1);
  - the stored fields of `r129/run_nulls129.py` (per cell: B, L, σ, pick, score and plaintext);
  - the fields of `r127/k4/CANDIDATES.json` and `r124/arm{c,f}/RESULTS.json` (per search: plaintext, `witness_ok`,
    own score and D4 score; no alphabets, primer or key);
  - R124's synthetic rows, which keep the planted truth (`pt`, `ct`), so they can still be checked against it.
- **No K4 reading.** No experiment was run, and nothing was read from K4.

Independent review: this note records the decisions. The audit it implements is independent (ChatGPT, PARTIAL).

## Carried forward
1. **The solver improved, but its reliability is limited.**
   - R124 showed large gains on respelled practice messages.
   - R125 and R126 then failed their K4 recovery gates, and R127 passed a gate redesigned after those failures.
   - This history is kept as it happened. It is not described as one uninterrupted validation.
2. **5/24 is not a breakthrough.**
   - The chance rate is 5/300 ≈ 1.7%. The registered add-one p₀ = 6/301 is conservative.
   - The project has run many K4 tests, and the language score and the best-of-20 comparison look like chance.
3. **Independent verification is incomplete.**
   - The audit recounted the saved results. It did not rerun the solvers or verify witnesses.
   - R124, R127 and R129 outputs cannot be re-encrypted from their artifacts, because no keys were kept.

## Changes in this PR
- **`r129/audit/ERRATUM_1.md`** (additive) corrects two things:
  - p₀ is a conservative Monte Carlo p-value, not "the unbiased" estimate;
  - the outputs' witnesses were not retained.
- **Procedure Amendment 1** (`audit/reviews/PROCEDURE_AMENDMENT_1_WITNESSES_20261205.md`, additive, because the
  procedure file is pinned by `r102/PROTOCOL.sha256`): every retained solver output now keeps its complete key
  material, so that an auditor can re-encrypt it.
- **`audit/ROLLING_QUEUE.md`:**
  - the 5 Dec decisions;
  - the P20 line closed;
  - audit groups C4–C6 added, each with its scoped recount (PARTIAL) and its open substantive items.
- **`audit/PLAINTEXT_PROGRESS.md`:**
  - the confirmed position;
  - the corrected p₀ wording;
  - S123's gate history and its dependency status.
- **`LEDGER.md`:** L217's status and review cell, and a Changes entry.

## Priorities from here
1. **Independent audit of R102–R105** (batch B), especially R105's objective, its search assumptions, its 97-letter
   forward witness and its gate. R106 stays blocked.
2. **Independent review of the full S123 recovery pipeline** (C4–C6). Where to start:
   - `r124/s123.py`, and the S105 and S120 code it calls;
   - R122's QV table and the D4 judge;
   - R124's book manifest and calibration;
   - R127's gate and target chronology.

   **Known gap:** no output keeps its key, so a pipeline check must re-solve plants or add key export to a copy of
   the code.
3. **Claude Code's lane:** only independent, newly justified construction research.
   - Exact checks that rely on no solver claim and on nothing from R102–R105.
   - Each one registered, gated and frozen as before.
   - No K4 search that depends on S105 or S123, and nothing tuned to R127's 5/24 or its matched positions.
