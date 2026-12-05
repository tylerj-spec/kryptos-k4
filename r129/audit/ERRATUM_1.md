# R129 Erratum 1 (Claude Code, 5 Dec 2026): p₀ = 6/301 is a conservative Monte Carlo p-value, not "the unbiased" estimate; and the outputs' witnesses are not retained

Affected ledger IDs: L217. The wording is corrected; no count, p-value or verdict changes.

Validation: both points were raised by the ChatGPT scoped audit of R120–R129
(`audit/reviews/R120_R129_CHATGPT_SCOPED_AUDIT_20261202.md`, PR #144), and checked by Claude Code against
`r129/RESULT.md`, `r129/run_nulls129.py` and `r127/k4/CANDIDATES.json`.

Independent review: the audit cited above (PARTIAL; counts reproduced).

## Correction 1: what p₀ is
**What was wrong.** `r129/RESULT.md`, Plaintext scorecard item 1, says: "p₀ = 6/301 ≈ 0.020. R127's 1/31 was the
floor of a 30-null test. This round's estimate is the unbiased one."

**The supported reading.**
- **6/301 is the registered add-one Monte Carlo p-value.** It is valid, and conservative, as a rank test under
  exchangeability. It is not an unbiased estimator of the underlying tail probability.
- **The unbiased estimate of that probability is the sample proportion,** 5/300 ≈ 0.0167. Its exact 95% interval is
  0.5–3.8%.
- **What the 300 shuffles measure.** They estimate the shuffle null more precisely, for the same fixed R127 candidate.
  They are not 300 independent validations of K4.
- **What the p-value does not account for.** It is not corrected for earlier adaptive choices, or for the project's
  many K4 tests, and a shuffle null cannot measure every alternative cipher mechanism.

`r129/RESULT.md` already uses 1.7% for the chance rate elsewhere. Only the quoted sentence is withdrawn.

## Correction 2: witnesses
**What was wrong.** `r129/RESULT.md` reports "0 witness failures". That is correct as reported by the worker. But the
result does not say that the key material behind each output was **not saved**.
- `run_nulls129.py` stores each cell's picked plaintext and score.
- It does not store the alphabets, primer, lag or signs.
- R127's `k4/CANDIDATES.json` has the same limit. Each search stores its plaintext, `witness_ok`, its own score and
  the D4 score.

**The supported reading.**
- The 6,000 R129 outputs were witness-checked inside the worker, at run time. They cannot be re-encrypted
  independently from the saved artifacts.
- CI re-solved one shuffle, k = 1, and got an identical record. That is a reproducibility check, not 6,000 verified
  witnesses.
- The same applies to R127's 620 outputs, including K4's candidate.

**Going forward.** Procedure Amendment 1 (`audit/reviews/PROCEDURE_AMENDMENT_1_WITNESSES_20261205.md`) now requires every retained solver output to keep its
complete key material.

The frozen R129 files, the evaluation and the INCONCLUSIVE reading are unchanged. As decided on 5 Dec 2026, the R127–R129
plaintext lead is closed.
