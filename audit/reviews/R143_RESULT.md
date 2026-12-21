# R143 result note: K3 double rotation + K1/K2 keyword substitution with one free alphabet (type B)

Affected ledger IDs: L232 (new).
Validation:
- **Gate GO.** Planted 300/300. 0 disagreements over 12,000 compared items. 0 chance survivors on 200 random
  ciphertexts.
- **Target run.** COMPLETE and frozen (0c25a98) before evaluation, with the gate hash manifest committed alongside,
  as R135 did. No deviations.
- **Evaluation.** Pinned `evaluate143.py`: 12/12 rows EXCLUSION_STANDS.
- **Cross-implementation.** The independent numpy pairwise recount over all 12,000,000 settings on K4 agrees: 0, 0.
- **Approval.** Tyler approved core 18be52e8: "Yes, I approve everything".

Independent review: NONE (one model; two independent code paths agree).
