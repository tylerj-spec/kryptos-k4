# R135: L223, in-place running key from 690 pinned documents with one free alphabet (masked plaintext or masked ciphertext): EXCLUDED for K4

Affected ledger IDs: L223 (added)

Validation:
- **Order of commits:** each was pushed before the next.
  - Pre-registration: f0f81fa1, pushed alone (chance table from `r135/power135.py`; corpora pinned through R132's and
    R134's manifests).
  - Source: 050ce64c, pinned in `r135/SOURCE.sha256`. CI workflow: ec0e1c4c.
  - Gate GO, frozen: 01c71d1b.
  - K4 target, frozen: bbb7c8cd. It started at 01c71d1b.
  - Evaluation, diagnostic and records: in this commit.
- **Resources.** Every job was COMPLETE under `audit/run_bounded_agg.py`:
  - gate: 880 s wall and 2,934 s CPU, against 3,600 s and 12,000 s; peak 1,210 MB, against 4,096 MB;
  - target: 2,093 s wall and 8,183 s CPU, against 3,600 s and 12,000 s; peak 1,271 MB;
  - evaluation: 0.25 s.
- **Gate GO:**
  - G0: both corpus manifests are reproduced from the raw files (690 documents, 33,816,697 letters).
  - G1: 168 algebra plants pass in both implementations (VIG, VARB and BEAU explicit). K1 with PALIMPSEST gives V = 0
    in both modes and both implementations.
  - G2: 300/300 plants are listed with the brute-force verdict, V, V1 and drop list.
  - G3: 4/4 full-corpus plants.
  - G4: 0 disagreements on 8 runs (220,847,480 settings each).
- **K4:** 0 PA EXACT, 0 PA DROP, 0 CA EXACT and 0 CA DROP hits over 1,890,025,592 settings per mode. The full
  reference re-check is identical in both modes, and the kernel's 1,895,731 brute-force self-checks per mode all pass.
  The conditional CA EXACT expectation is 1.7 × 10⁻⁷ (14 ciphertext groups), so CA EXACT stays decided.
- **CI.** `r135-masked-running-key.yml`:
  - checks every manifest and freeze;
  - re-downloads both corpora and reproduces both manifests and the combined corpus file's hash;
  - runs the kernel-versus-reference unit test (gcc with -Werror);
  - checks the gate record and the consistency of the K4 output;
  - recomputes the evaluation byte for byte.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) chose the family, built and ran it. Audit group C7.

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24, inconclusive, no verified plaintext.
2. **Capability:** not a solver round.
3. **Coverage:** a running key from the 690 documents, forward or backward, numbered AZ or KRY, with one free
   alphabet:
   - the plaintext alphabet free, over any of R40's 7 cipher alphabets, with one wrong letter allowed;
   - or the cipher alphabet free, over any of the 7 plaintext alphabets.

   VIG, VARB and BEAU. The scope is in `r135/RESULT.md`.

## Points for the reviewer
1. **The kernel extends a replayed kernel; the reference is independent.** `onefree135.c` keeps R40's T6-replayed
   value definitions and V tally. V1 uses the identity V1 = V − max_j inv_j from the same tallies. The numpy reference
   compares every pair of positions explicitly and shares no code with the kernel. The gate's own checker
   (`gate135.py`) writes each of the three operations explicitly, with no operation classes. All three agree
   wherever they meet.
2. **Operation classes.** With a free alphabet on one side, two of the three operations give values that differ only
   by sign. That is VIG and BEAU in mode PA, and BEAU and VARB in mode CA, and a bijection test cannot tell them
   apart. G1 tests all three operations explicitly in both modes.
3. **Mode-CA chance rates.**
   - The registered figures assume uniform values. The shuffles show more CA DROP chance hits than the uniform bound:
     4 of 20 shuffles, 36 in all, against ≤ 0.67 per scan. English keys are not uniform.
   - This affects only how a mode-CA hit would be read. The exclusion is exact, and K4 has no hit in any arm.
   - The conditional figure that keeps CA EXACT decided is 1.7 × 10⁻⁷. It would stay below 0.01 even if understated a
     thousandfold.
4. **One corpus path.** Both implementations read the same corpus file, built by `corpus135.py` from R132's and R134's
   loaders. The loaders are checked against their manifests on every run and in CI from a fresh download. They are
   not independently implemented, so a normalisation slip would affect both implementations equally (as in R132 and
   R134).
5. **Key numbering.** Keys are numbered AZ or KRY. A key numbered by the free alphabet itself, as in the Quagmire II
   indicator convention, is a masked key text and is not covered.
6. **Development disclosure.** Before the source commit, the code was exercised only on random synthetic inputs with
   development seeds; no K4 file was read.
   - A path bug was fixed.
   - The part scheduling was changed.
   - A discarded micro-optimisation gave byte-identical output.
   - The budgets were checked by a dry run.

   The gate was run once.
