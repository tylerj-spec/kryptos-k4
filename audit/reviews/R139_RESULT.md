# R139 result note: true-B conditional version 2 and the first registered joint stage (development)

Affected ledger IDs: L228 (new).
Validation: one bounded run COMPLETE (`r139/RESOURCE_LOG.json`). The bars are recomputed in `r139/RESULTS.json` from the
saved outputs, and the joint outputs were hashed before truth was read. The objective-versus-search classification of
the three two-rotor misses uses R138's stage-1 truth scores from the same frozen binary. An aborted ~10-second pre-start
is disclosed in `r139/RESULT.md`.
Independent review: NONE. This is same-model development, with no promotion.

Result: the true-B conditional passes 20/20 on two free alphabets. On two rotors it reaches 45/48 but fails the
per-cell rule; its three misses are 92–94/97 objective near-misses. The joint stage gets 0/20 on two free alphabets with
the key supplied. No exclusion and no K4.
