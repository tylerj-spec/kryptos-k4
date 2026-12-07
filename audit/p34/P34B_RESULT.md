# P34-B result: frozen P33 classifier against 1,000 negatives (Claude Code, 7 Dec 2026)

**Status: P34 GO for O3 on development data.** All five registered gates (DESIGN §4, fixed in
`o3_discrimination.py` before the build) hold. The frozen solver `p33-solver-v2` named O3 on none of the 1,000
negatives and confusers and none of the 200 documented-family ciphertexts. It named O3 on 172 of the 200 O3
ciphertexts and recovered the exact plaintext in 127 of those 172.

This is **development data**: a public seed name and committed books (DESIGN §4, "Interpretation limits"). It does
not replace P33's sealed acceptance run `a1`. It does not authorise anything on K4: under DESIGN §5 a P35
pre-registration may be drafted only after P33 certifies O3 on `a1`, and a K4 run still needs the audit sign-off
and Tyler's authorisation. No K4 data was read or used.

Affected ledger IDs: none (synthetic; no K4 input; no ledger row changes)
Validation: independent recount (`p34b/recount.py`, which does not import `evaluate.py` or `o3_discrimination.py`)
gives the same G1–G5 counts; a fresh rebuild from the public seed reproduces `challenges.json` and `truth.json` byte
for byte; all 21 files in `audit/p33/PROTOCOL.sha256` verify, and `answers.json` records that protocol hash.
Independent review: pending; to be added to the ChatGPT review (`audit/reviews/P33_P34_REVIEW_REQUEST_20261207.md`, item R5)

## 1. What ran

| Step | Command (DESIGN §4) | Output |
|---|---|---|
| Build | `builder.py --dev-seed P33_DEV_SEED_P34B --menu p33-dev-menu-2 --pool <the three R124 books> --counts O3=200,N1=200,N2=200,N3=200,O1=200,O2=200,D1=50,D2=50,D3=50,D4=50` | `p34b/challenges.json` sha256 `fd2b1ee97f0e0ddf…`, `p34b/truth.json` sha256 `20a6f34c4a0a1f1a…`; 1,400 challenges; seed commitment `34f35efb…`; builder audit 1400/1400 re-encrypt exactly |
| Run | `run_frozen.py challenges.json OUT --lm6 lm6.bin --procs 4` | `p34b/answers.json` sha256 `8b3b5764212575ca…`, `p34b/solver_log.txt`; median 72.0 CPU-s per challenge, max 87.7 (budget 300) |
| Evaluate | `evaluate.py --challenges … --truth … --answers … --c-star 0.50` | `p34b/evaluation.json` |
| Gates | `o3_discrimination.py evaluation.json --truth …` | `p34b/o3_discrimination.json`: **GO** |
| Contamination | `overlap_check.py` against the P33 development pool and R59's training letters | `p34b/overlap_dev_pool.json`, `p34b/overlap_r59_train.json` |
| Recount | `p34b/recount.py answers.json truth.json recount.json` | `p34b/recount.json`: same counts, GO |

The pool was the three R124 books, byte-identical to `r124/data/` (sha256 `aadac535…`, `2341afca…`, `18274f31…`).

**Restarts.** The run was started three times on the same `challenges.json`. Attempts 1 and 2 were killed by
container restarts (attempt 2 ran from 07:17 to about 09:22 UTC). `run_frozen.py` writes nothing until it
finishes, so neither attempt produced answers, and nothing from them was read. Attempt 3 ran from 09:23 to 16:30 UTC
and is the only run. The build, the solver and the gates did not change between attempts.

## 2. Gates

| Gate | Requirement | Result | One-sided 95% bound | Holds |
|---|---|---|---|---|
| G1 | O3 named on ≤ 2 of the 1,000 negatives (N1, N2, N3, O1, O2) | 0/1000 | upper 0.30% | yes |
| G2 | ≤ 1 of those on the 400 English-key confusers (O1, O2) | 0/400 | upper 0.75% | yes |
| G3 | O3 named on ≤ 1 of the 200 documented-family ciphertexts (D1–D4) | 0/200 | upper 1.49% | yes |
| G4 | O3 named on ≥ 80% of the 200 O3 ciphertexts | 172/200 = 86.0% | lower 81.3% | yes |
| G5 | Exact recovery in ≥ 50% of the G4 identifications | 127/172 = 73.8% | lower 67.8% | yes |

"Named" means label O3 with confidence ≥ c* = 0.50. Bounds are Clopper-Pearson. Of the 127 exact recoveries, 119
match the true plaintext and 8 match the accepted scheduled spelling (the slip rule). Counting only the true
plaintext gives 119/172 = 69.2% (lower bound 62.9%), which also clears G5.

**Per book** (challenges are correlated within a book, DESIGN §4):

| Book | O3 named / O3 n | O3 named on other families |
|---|---|---|
| The Red Badge of Courage | 56/65 (86%, lower 77%) | 0/323 |
| The Scarlet Letter | 58/64 (91%, lower 82%) | 0/312 |
| The Wonderful Wizard of Oz | 58/71 (82%, lower 73%) | 0/365 |
| (N1 random letters, no book) | – | 0/200 |

## 3. O3 by condition

| Condition | n | Named O3 | Exact |
|---|---|---|---|
| plain | 92 | 91 | 79 |
| masked:T | 24 | 23 | 21 |
| error:misspell | 16 | 16 | 11 |
| error:slip | 21 | 20 | 13 |
| masked:G | 26 | 12 | 3 |
| error:omit | 21 | 10 | 0 |

All 28 O3 misses are abstentions with O3 still in the top three: 14 masked:G, 11 error:omit, 1 each of masked:T,
error:slip and plain. None is a wrong confident label. Identification and recovery are weakest under masked:G and
error:omit, the same two conditions where rehearsal-1's misses concentrated (`audit/p33/rehearsal/REHEARSAL.md` §3).

## 4. Other families (not gated by P34)

From `evaluation.json` (Wilson 95% intervals):

| Family | Named confidently | Exact within named |
|---|---|---|
| D1 | 45/50 [0.79, 0.96] | 43/45 |
| D2 | 49/50 [0.90, 1.00] | 48/49 |
| D3 | 34/50 [0.54, 0.79] | 31/34 |
| D4 | 41/50 [0.69, 0.90] | 35/41 |
| O3 | 172/200 [0.81, 0.90] | 127/172 |
| Pooled recoverable | 341/400 [0.81, 0.88] | 284/341 |

Negatives confidently given any recoverable label: 0/1000 (upper bound 0.30%).

One recoverable challenge received a wrong confident label: **C0227**, a D2 challenge (double rotation, widths
22/22, masked:G) named D3 at confidence 0.98, with 87 of 97 letters right. The D3 claim is a near-zero keyword
(`AAOAAAAAAA`) on the same rotation, so it nearly reduces to D2. Its witness re-encrypts, so it is a near-equivalent
reading, like rehearsal-1's D4 challenge named D1. It does not involve O3, so no gate counts it. D3 would fail
family certification here (34/50); P34 does not use that result.

## 5. Contamination check (P33 DESIGN §3)

| Reference | Challenges sharing a 20-letter run | Longest shared run | Flagged (≥ 40) |
|---|---|---|---|
| P33 development pool (6 books) | 30 | 28 | 0 |
| R59 language-model training letters | 147 | 30 | 0 |

No challenge is flagged, so the headline rates with and without flagged challenges are the same. Short shared runs
are expected from common English phrases.

## 6. Comparison with earlier O3 numbers (same frozen solver)

| Data (none used for calibration) | O3 named | Exact within named |
|---|---|---|
| Development set 4 (`REHEARSAL.md` §4: 55/64 with the rehearsal, less the rehearsal's 36/40) | 19/24 | – |
| Rehearsal-1 (`REHEARSAL.md`) | 36/40 | 28/36 |
| P34-B (this run) | 172/200 | 127/172 |
| Pooled | 227/264 = 86.0% (Wilson 0.81–0.90) | – |

The rates agree, so the frozen solver behaved here as it did in development. False O3 labels remain at zero across
the 1,250 negatives of rehearsal-1 and P34-B combined.

The pooled estimate updates REHEARSAL.md §4's chance that O3 reaches its 32/40 bar on `a1`. That chance is about 0.90
at the point estimate (unchanged) and about 0.67 at the interval's lower end (up from 0.32), because the interval is
narrower. O3 certification on `a1` is likely but still not assured. This is an estimate, not a gate. It does not
change any P33 threshold.

## 7. What this does and does not establish

- It **does** show that, on 97-letter synthetic text from books the solver never saw, the frozen classifier
  separates plaintext-autokey O3 from the registered negatives, English-key confusers and documented families with
  no false O3 labels in 1,400 tries, and usually recovers the exact plaintext when it names O3.
- It **does not** show that K4 is O3, or that K4 belongs to any family in the menu. A family outside the menu would
  most likely produce an abstention, which this test cannot tell apart from "not O3".
- It **does not** count toward P33 acceptance. That needs the sealed `a1` set that Tyler builds.

## 8. Next steps (DESIGN §5)

1. Tyler relays the review request to ChatGPT, adding this result to item R5.
2. Tyler builds `a1` per `audit/p33/BUILDER_STEPS.md`. The frozen solver answers it, the answers are committed
   alone, and Tyler reveals the seed.
3. Only if P33 certifies O3 on `a1` may a P35 pre-registration for O3 on K4 be drafted. The audit sign-off and
   Tyler's authorisation are still required before any K4 run.
