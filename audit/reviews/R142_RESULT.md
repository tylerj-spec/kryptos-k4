# R142 result note: two-rotor odometer, one keyed wiring and one free wiring (type B)

Affected ledger IDs: L231 (new).
Validation:
- **Gate GO.** Planted 300/300 in every mode. 0 disagreements over 12,000 compared items. 0 chance survivors on 200
  random ciphertexts.
- **Target run.** COMPLETE and frozen (04378aa) before evaluation.
- **Evaluation.** Pinned `evaluate142.py`: 52/52 rows EXCLUSION_STANDS.
- **Cross-implementation.** The independent per-setting checker (`verify_k4_brute.py`, from the gate) recounted all
  199,680 settings on K4 in every mode and agrees: 0, 0, 0, 0.
- **Disclosed deviation.** The gate freeze file was committed while the stage was "gate" (Deviation 1, CI failure on
  5bcc203).
- **Approval.** Tyler's 17:28 reply ("please proceed with the next rounds") to the approval request for core 92fa5f6f.

Independent review: NONE (one model; two independent code paths agree).

Result: EXCLUSION_STANDS. No two-rotor RX2-O setting with one KRYPTOS, PALIMPSEST or ABSCISSA wiring (map or inverse,
on either rotor) and one free wiring fits K4's 24 published letters, allowing one wrong letter or one carving slip
between the runs.
