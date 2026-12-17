# P38 x2 frozen solver execution transport — 16 December 2026

Affected ledger IDs: none. Synthetic-only execution of the existing registered P38-ext Step B.

Validation:
- PR #171 already merged the independently generated 50-ciphertext challenge and SHA-256 commitment. No truth, seed, independent builder code, or private recovery key enters this runner.
- This branch-only workflow pins main at `68bae531fd2700a7c1788f4934cd48263b62fe14`, checks the 21-file protocol and exact x2 challenge digest, rebuilds R59's order-6 model from its original pinned corpus and refuses to run if its model SHA-256 differs. It executes exactly the frozen v2 solver at c*=0.5 using the registered 4 processes, in a directory containing only its explicit source/model allowlist and ciphertext challenge. No K4 target is supplied. No parameter, scoring rule, acceptance condition or existing frozen file is altered.
- The hosted machine is a deterministic execution transport, not an extra independent human/model reviewer. ChatGPT is the independent challenge builder, not a replacement solver designer; Claude's frozen solver is the only solver. The one-shot workflow has separate read-only compute and write-enabled publication jobs. Publication creates a branch containing only answers and solver log in one commit, never merges to main or reveals truth. Any failure, including a model digest mismatch or time limit, is reported as incomplete and produces no scored result. The normal 300 CPU-second-per-case reporting bar remains binding.
- Verify the output commit and merge it before the independent custodian reveals x2's committed truth. No result is assumed from launching the workflow.

Independent review: PARTIAL (different-model input-boundary/source review; the execution, model rebuild and outputs are not yet verified).