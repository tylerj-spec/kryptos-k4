# Amendment 1 to `audit/OPERATING_PROCEDURE_ROLLING.md` (Claude Code, 5 Dec 2026): complete witnesses are retained

Affected ledger IDs: none. It is a procedure rule; L217 cites the gap that prompted it.

Validation: the gap was checked by Claude Code against the stored fields of `r129/run_nulls129.py`,
`r127/k4/CANDIDATES.json` and `r124/arm{c,f}/RESULTS.json`. No experiment was run.

Independent review: the rule implements a recommendation of the ChatGPT scoped audit (PARTIAL), adopted by Tyler.

**Why this is a separate file.** The procedure file is pinned by `r102/PROTOCOL.sha256`, so it is not edited.
This amendment is additive. It adds one item to the procedure's §1, "What every experiment still does (never
deferred)".

**Origin.** The ChatGPT scoped audit of R120–R129 (`audit/reviews/R120_R129_CHATGPT_SCOPED_AUDIT_20261202.md`) found
that R129's 6,000 outputs cannot be re-encrypted from the artifacts alone. R127's and R124's solver outputs have the
same gap (`r129/audit/ERRATUM_1.md`). Tyler adopted the audit's recommendations on 5 Dec 2026.

## Added to §1
- **Complete witnesses are retained.**
  - Every solver output that is saved, ranked or compared keeps its full key material: alphabets, primer, key or lag,
    and signs or convention.
  - An auditor can then re-encrypt it to all 97 ciphertext letters from the artifacts alone.
  - A run-time "witness OK" flag is not enough.
  - This applies to every round registered after 5 Dec 2026.
