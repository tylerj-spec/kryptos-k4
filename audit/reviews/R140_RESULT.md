# R140 result note: funnel diagnostic for the joint two-permutation search (development)

Affected ledger IDs: L229 (new).
Validation: one bounded run COMPLETE (`r140/RESOURCE_LOG.json`: 1,870 s wall, 3,692 CPU-s, 253 MB). Every figure in
`r140/RESULT.md` is recomputed in `r140/RESULTS.json` from the saved solver outputs (hashes recorded there). Truth
scores are R138's frozen stage-1 values from the same solver source. A 20-sweep plumbing smoke test of the runner in a
scratch directory, and a disclosed 3,000-sweep scratch run on line B, preceded the counted run; neither is evidence.
Independent review: NONE. This is same-model development, with no promotion.

Result: JOINT_NO_FUNNEL. Started from the true permutation pair with 8–10 of 26 entries displaced in each (35–47% of
letters right), the frozen solver returned to ≥95/97 in 4 of 136 runs, and 123 of 136 ended with fewer correct letters
than they started with. At k = 10 nothing recovered, and the median end was chance level. P1 missed (two-alphabet k = 4
gave 15/20), so the basin is narrower than predicted.

Consequence: local search over two free permutations at 97 letters is closed as a route (§17 item 1; the RX2-O joint
line; the construction shortlist's deferred S3). No family is excluded and nothing is said about K4. R106 V2 runs
unchanged under its own registration.
