# R133: L221, the K5 depth attack — gate GO on six never-used books; the joint K4 + K5 test is registered and waits for K5

Affected ledger IDs: L221 (added)

Validation:
- **Order of commits:** each was pushed before the next.
  - Pre-registration: d8c3274e, pushed alone (books pinned).
  - Source and CI: 283dcea6.
  - Gate GO, frozen: 05bbea54.
  - Result: in this commit.
- **Resources.** The gate was COMPLETE under `audit/run_bounded_agg.py`: 3,485 s wall against 5,400 s; 13,243 s CPU
  against 21,600 s; aggregate peak 5,523 MB against 8,192 MB.
- **Gate GO:**
  - G0: books reproduced;
  - G1: 0 disagreements in 24 × 676 cells and 240 end-to-end encipherments;
  - G2: 38/40 detected;
  - G3: convention 40/40;
  - G4: pair-correct ≥ 60 in 22/40;
  - G5: ≥ 10/24 in 34/40 plants and 0/40 nulls;
  - G6: 0 invalid witnesses;
  - G7: 1 of 20.
- **Recompute.** The gate evaluation recomputed from the frozen items and solver results (`gate133.py recheck`) is
  byte-identical locally. CI repeats it after re-downloading the books, and also recomputes G1.
- **Guardrail check:** PASS.
- **K4.** No K4 file, published letter or mask was read. The target is not run.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C7.

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24, inconclusive, no verified plaintext.
2. **Capability:** a blind two-text attack that needs no knowledge of a shared key. On never-used books it detects
   38/40 planted pairs and reads ≥ 10 of the 24 protocol positions in 34/40, against 0/40 nulls.
3. **Coverage:** none until K5 exists.

## Points for the reviewer
1. **The reduction is the whole method.** With a shared key letter per position, the key and its numbering cancel,
   and the pair becomes R59's running-key problem. ref133 checks this by brute force over all key letters, cell by
   cell, independently of depth133's algebra. The solver itself is R59's, unchanged, and as unreviewed as in L149.
2. **The gate's detection rule differs from the target's.** A plant had to beat 40 pooled nulls; K4 + K5 must beat
   100 K5 permutations. G7 checks that permutation nulls are not systematically weaker than realistic independent-key
   pairs (1 of 20 above their maximum). The second condition, ≥ 10/24 published letters after the freeze, protects
   against a false score signal: 0/40 nulls reached it.
3. **Known letters in one text were not used.** P26 listed it; the charter forbids decoding completed from published
   clues. The target uses the published letters only after the freeze, as R59 did.
4. **Development disclosure.**
   - The prototype (4 pairs), the unigram study and an 8 + 8 dry run all used R59's development texts.
   - The dry run used a draft of `sim133.py` that took each source as one string.
   - No parameter was tuned.
5. **K5 intake is Tyler's decision** (queue P27). The research charter keeps K5's release status unchecked.
