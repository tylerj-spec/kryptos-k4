# R106 phase 1 preregistration: joint-alphabet update correctness and measured feasibility

Date: 19 December 2026. Version: `r106-phase1-v1`.

**Scope: synthetic development engineering only.** This registration fixes one bounded feasibility job. It does not register a recovery experiment, a concealed validation panel or a target search. It produces no cipher exclusion, verified plaintext candidate or recovery-power claim.

Affected ledger IDs: none. Validation: prospective registration; no implementation or measured execution exists at registration. Independent review: ChatGPT registration; same-model subsidiary review is not different-model review. The actual implementation, independent reference code, source pins and run readiness must be reviewed and recorded before execution.

## 1. Authority, dependency and question

The approved [R102–R107 batch work order](../audit/reviews/BATCH_WORK_ORDER_R102_R107.md) conditionally authorizes synthetic R106. The [R105 scoped disposition](../audit/reviews/R105_SCOPED_DISPOSITION_20261219.md) independently verifies its narrow entry prerequisite for feedback through the plaintext alphabet, `F = A`. The [19 December work-order draft](../audit/reviews/R106_SYNTHETIC_WORK_ORDER_DRAFT_20261219.md) remains planning history; only its first feasibility phase is adopted here. Its later development and validation proposals remain unregistered.

Question: can a direct joint-state update and complete quadgram-scoring kernel be implemented correctly and cheaply enough to support a later budget of four starts and **100,000 total proposals per case** within a sixty-second case ceiling?

This is the existing two-free-alphabet plaintext-feedback family, not a newly sourced construction. Both alphabets are arbitrary permutations. The lag `L` and signs are supplied. Scope is `L = 1,2,3,4,5`, `s1,s2 in {-1,+1}`, and exactly 97 symbols. No lag search, sign search, other feedback alphabet, historical ciphertext, published plaintext information, previous target output or clue-conditioned input is admitted. No full S105 solver calls are permitted in this phase, including cost baselines.

The R105 conditional success rate is not inherited by a joint search. R103's unrelated-passage statistic is not treated as a uniqueness theorem. Every fixture here is openly exposed development material; oracle diagnostics do not measure blind recovery.

## 2. Complete cipher, state and inverse

Let `A` and `B` be permutations of the ordinary 26 uppercase Latin letters, stored in rank-to-symbol order. Their inverse ranks are `a` and `b`. All rank arithmetic is modulo 26. For plaintext `P`, constant `c in {0,...,25}`, and additive primer ranks `k[0:L]`, encryption is

    b(C_i) = s1*a(P_i) + k_i                         for 0 <= i < L
    b(C_i) = s1*a(P_i) + s2*a(P_(i-L)) + c           for L <= i < 97.

Literal recursive decryption is

    x_i = s1*(b(C_i) - k_i)                         for 0 <= i < L
    x_i = s1*(b(C_i) - c) + sigma*x_(i-L)            for L <= i < 97
    P_i = A[x_i],              sigma = -s1*s2.

The search-state representation is `(A,b,c,o)`, where `b` is the symbol-to-rank permutation and `o[0:L]` are the free first plaintext ranks. Set `x_r = o_r` for `r < L`, then apply the feedback recurrence. The additive primer associated with **each candidate state** is derived as

    k_i = b(C_i) - s1*x_i                           for 0 <= i < L.

Changing B while retaining `o` must therefore change the derived primer. The planted primer must never be copied into a changed candidate. Every retained state includes both `o` and the derived `k`, and its witness covers all 97 positions.

Version 1 uses **no gauge fixing or canonicalisation**. A, B, c and all chain starts retain their full domains. Alphabet comparisons in diagnostics are literal state distances, not claims that keys are unique.

## 3. Registered optimized update

For each supplied ciphertext and `(L,s1,s2)`, precompute a signed integer influence matrix `M` of shape `97 by 26` and vector `h`:

    M[i,z] = 0                                     for i < L
    M[i,z] = sigma*M[i-L,z] + indicator(C_i == z)    for i >= L
    h[i]   = 0                                     for i < L
    h[i]   = sigma*h[i-L] + 1                       for i >= L.

Writing `r = i mod L` and `t = floor(i/L)`, the equivalent full rank expression is

    x_i = sigma**t * o_r + s1*sum_z(M[i,z]*b(z)) - s1*c*h[i]    mod 26.

The four proposal types and updates are fixed:

| Proposal | Exact change |
|---|---|
| Swap A entries at distinct ranks u and v | `x` unchanged; exchange the plaintext labels attached to those ranks |
| Swap inverse-B entries b(u) and b(v) for distinct symbols u and v | `delta_x[i] = s1*(b(v)-b(u))*(M[i,u]-M[i,v])` |
| Replace c by c+d | `delta_x[i] = -s1*d*h[i]` |
| Replace chain start o[r] by o[r]+d | `delta_x[i] = sigma**floor(i/L)*d` on chain r; zero elsewhere |

Every proposed rank vector is reduced modulo 26 before applying A. Use signed integers with verified bounds; do not rely on unsigned wraparound. A conservative signed 32-bit intermediate is sufficient at these declared dimensions, and scores use signed 64-bit integers or Python integers. The independent reference must not import these matrix, update, gauge or witness helpers.

## 4. Scoring, acceptance and retention

Use only `k4kit/data/quad_log10.f32`, SHA-256:

    d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43

Read its 26^4 little-endian IEEE-754 float32 entries; convert each to float64, multiply by 10,000 and round to the nearest integer with ties to even. For plaintext indices `p`, the integer score is the sum of all 94 entries indexed by `(((p_i*26+p_(i+1))*26+p_(i+2))*26+p_(i+3))`. Verify the shape and hash before any fixture computation. Full training provenance of these inherited bytes is unresolved; no training-independence claim is made.

The optimized path may use complete rescoring or exact affected-window rescoring. It must report which was frozen. Full reference scoring sums all 94 windows independently. Every proposed state, whether accepted or rejected, is checked for exact rank, plaintext and integer-score agreement.

This is a timing harness, not a tuned recovery solver. Its acceptance rule is fixed Metropolis at temperature **3.5 log10-score units**, with no cooling: accept a proposal if its integer score is at least the current score; otherwise accept if `log(U) < (new_score-current_score)/(10000*3.5)`. Consume one acceptance-stream word on every proposal, including improving ones, and set `U = (word+0.5)/2^32`. Retain a new best only for a strictly greater score. Ties retain the earlier state; ties between starts retain the lower start number. No polishing, inner solver, extra restart or text repair is allowed.

## 5. Public data and reproducible random streams

The following ten paragraphs are original prose authored for this registration, not recovered text or a corpus sample. For each paragraph, uppercase ASCII `a` through `z`, retain only `A` through `Z`, and take the first 97 letters. A paragraph shorter than 97 normalized letters is a registration/control failure, not permission to add text. No other normalization or filtering is used.

```json
[
  "Before sunrise the baker arranged the empty trays beside the oven. Her assistant weighed the flour while a small delivery van waited in the narrow street outside the shop.",
  "The gardener carried a wooden basket down the path and gathered ripe beans for supper. After watering the young plants he repaired the loose board beside the garden shed.",
  "A patient teacher spread the drawings across a table so the children could examine every picture. Each child chose a favorite scene and explained the choice to the class.",
  "Heavy rain had filled the shallow pond near the farmhouse. Two neighbors cleared the roadside ditch together and then returned to the kitchen for warm bread and a quiet meal.",
  "The mechanic placed each small part in a separate tray before opening the damaged pump. A worn seal explained the leak and a careful inspection found no damage to the casing.",
  "At the village hall a group of volunteers sorted the donated coats by size. They attached plain labels to the boxes and left a broad passage for the people arriving later.",
  "The carpenter measured the window frame twice before cutting the final strip of wood. She tested the fit against the sill and brushed the pale sawdust from her workbench.",
  "An elderly reader returned a borrowed novel to the library and asked about the next volume. The librarian checked a shelf near the desk and found a copy with a blue cover.",
  "The farmers finished loading the last sacks before the afternoon shower began. They covered the wagon with a heavy canvas sheet and led the tired horses toward the stable.",
  "A young musician practiced the difficult passage slowly until every note sounded clear. Then she closed the music book and joined her family for a walk beside the river."
]
```

All pseudorandom choices use a specified counter stream, not an implementation-dependent library shuffle. The fixed seed prefix is the ASCII string `R106-P1-20261219-v1`. For a domain string D and block counter n starting at zero, compute SHA-256 of

    ASCII(seed_prefix) || byte 0 || ASCII(D) || byte 0 || uint64_big_endian(n).

Read each 32-byte digest as eight consecutive unsigned 32-bit big-endian words. Increment n after exhausting the eight words. To draw `randbelow(m)`, discard words at least `2^32-(2^32 mod m)` and return the next accepted word modulo m. To shuffle an array, use descending Fisher-Yates indices 25 through 1, drawing `j = randbelow(i+1)` at each step. Domain streams are independent and never reseeded or skipped based on scores.

### Ten profiling fixtures

Fixture IDs are `F00` through `F09`; j is the zero-based paragraph/fixture index. Set `L = floor(j/2)+1`. Even j uses `(s1,s2)=(+1,-1)`, hence sigma +1; odd j uses `(+1,+1)`, hence sigma -1. Each fixture is a different exposed paragraph.

The domain `fixture/NN/keys`, with zero-padded decimal NN, generates in order A, B, c and L additive primer ranks: independently shuffle the ordinary alphabet for A and B, draw c with `randbelow(26)`, then draw the L primer entries with `randbelow(26)`. Encrypt by the independent literal encryptor. Publish complete generated fixture records and their hash in the later source/data freeze before the measured job. Generation is deterministic preparation, not a measured recovery attempt.

### Twenty separate correctness fixtures

For each lag 1 through 5 and each sign pair in the ordered list `(+1,+1), (+1,-1), (-1,+1), (-1,-1)`, create one correctness fixture, indexed q = 0 through 19 in lag-major order. Use domain `control/NN/keys` for A, B, c and primer in the same order as above. Its plaintext is the 97-symbol sequence whose symbol index at position i is `(i*i+3*i+q) mod 26`, for i = 0 through 96. These artificial strings are separate from the ten prose profiling fixtures and carry no English recovery endpoint.

### Four initial states per profiling fixture

For start s = 0,1,2,3, domain `profile/NN/start/S` generates A, B, c and L chain starts in that order, using the rules above. Convert B to inverse ranks b. These initial states use neither the planted key nor the planted text. They are independent of the domain used to generate the fixture. All four starts run; no start is selected or discarded by its initial score.

## 6. Exactly 10,000 measured update proposals

Run **1,000 proposals per profiling fixture**, divided into four consecutive starts of 250 proposals. Thus there are exactly 10,000 measured proposals overall, 2,500 of each type, and 40 initialized starts. There are no additional timing repeats or measured search versions.

For each fixture, proposal index p runs from 0 through 999 across the four starts. The proposal type is `p mod 4`, in order A swap, B swap, c change, chain-start change. Let `j = floor(p/4)` for the following proposal coordinates. Draw proposal randomness only from `profile/NN/proposals` and acceptance words only from `profile/NN/accept`:

- A or B swap: set u = `j mod 26`, draw d = `1+randbelow(25)`, and set v = `(u+d) mod 26`. This guarantees distinct entries and exercises every u in every fixture.
- Constant change: draw d = `1+randbelow(25)` and replace c by `(c+d) mod 26`.
- Chain-start change: set r = `j mod L`, draw d = `1+randbelow(25)`, and replace `o[r]` by `(o[r]+d) mod 26`.

For every proposal, the production-timed region includes random-word generation, proposal construction, required state copies, rank/plaintext construction, scoring, acceptance/rejection, best-state retention and work-counter bookkeeping. It may not time only the matrix arithmetic. The independent reference check occurs outside this region so its separate validation overhead is not represented as later production-search cost. Preserve both production-timed totals and complete job resources.

Use a monotonic high-resolution timer. Record every start's setup time, per-type proposal count and accumulated production time, total production proposal time, and the timer's stated resolution. Do not subtract timer overhead; this makes the estimate conservative. Zero or unresolved measured durations fail the timing control.

## 7. Mandatory algebra and implementation controls

Before profiling, check all twenty correctness fixtures with a separately implemented literal encryptor/decryptor and full scalar score reader. No optimized recurrence, influence-matrix or witness helper may be imported into the reference path.

Required controls, all twenty lag/sign settings:

1. A and B are full permutations; supplied ranks and dimensions are valid. All 97 original letters round-trip exactly. Direct recursive ranks and the full influence-matrix expression agree at every position.
2. Boundary state changes exercise A and B swaps `(0,25)` and `(12,13)`, constant increments 1, 13 and 25, and every chain start with increments 1, 13 and 25. For each specified changed state, compare matrix/delta construction with independent full recursion, full plaintext and exact scalar score. These finite reference controls are not additional timing proposals or search attempts; retain their counts separately from the 10,000 profiling proposals.
3. Test each chain's initial and final position, including the shorter final chain. No negative index may be read for a primer position. Zero-length or malformed alphabets/primers, invalid signs and out-of-scope lengths/lags must be rejected before computation.
4. Change one plaintext symbol at each distinct position in `{0,L-1,L,96}`, holding its original encryption key fixed. Independent re-encryption must change only that position and its in-range feedback successor at distance L, with the exact modular changes implied by the two equations.
5. Change one ciphertext symbol at the same positions while retaining the full original key. Independent decryption must agree with the predicted rank error `s1*delta_b*sigma**t` at subsequent positions on that chain and zero elsewhere. Plaintext-side and ciphertext-side corruption are separate controls.
6. Simulate one lost decoder state update at position L: emit its computed plaintext normally but leave that chain's stored rank at its preceding value. All subsequent rank differences on that chain must follow the corresponding homogeneous sigma recurrence; other chains remain unchanged. Preserve even a zero-difference instance rather than choosing a more convenient position afterward.
7. Validate exact score conversion, ordering, acceptance and first-on-tie retention, including equal-score proposals and both accepted and rejected states. Counter tests confirm four starts, 1,000 proposals per fixture, equal proposal-type totals and no hidden inner search.

For all 10,000 profiling proposals, independently recompute the proposed ranks, plaintext and integer score before applying the recorded acceptance decision. The optimized current state must then equal the independently selected accepted/rejected state. Independently check the full forward/inverse witness of every retained best state and all forty final start states.

Any rank, score, state, counter or witness disagreement is `GATE_FAILED`. It stops the measured job; do not fix code and resume under this registration. Partial outputs and the failure receipt are retained.

## 8. Measured cost gate and oracle diagnostics

For fixture f record:

- `startup_seconds`: measured common runtime/model initialization, charged conservatively in full to every projected case;
- `matrix_setup_seconds[f]`: preparation of that fixture's shared influence data;
- `four_start_setup_seconds[f]`: sum of all four state-initialization and initial-score costs;
- `proposal_seconds[f]`: complete production-timed cost of its 1,000 proposals, including the mechanics listed above;
- independent-reference time, diagnostic time and output-writing time separately.

The fixed projection is

    projected_seconds[f] = startup_seconds
                         + matrix_setup_seconds[f]
                         + four_start_setup_seconds[f]
                         + 100 * proposal_seconds[f].

**COST_PASS requires every one of the ten projections to be at most 45.000 seconds.** This leaves fifteen seconds below the proposed later sixty-second case ceiling. It is a measured linear projection for this particular architecture, environment and move mix, not a promise about another implementation or machine. Report the maximum, median and all ten values without rounding before the comparison. No extrapolation from only the cheapest proposal type is allowed.

Record peak memory and account for the fixed-size state, model, influence and retained-output arrays. Memory must fit the job's 2,048-MiB limit. Any future architecture that changes per-proposal inner work needs its own cost check.

Separately report true-state score, scores after one and two deterministic B-entry swaps, and the forty random initial-state scores. For the B perturbations use symbol-index pairs `(0,25)` then `(12,13)` while retaining the true A, c and chain starts and deriving the changed primer. Record positional agreement and affected-chain counts. These are explicitly **oracle-initialized development diagnostics**. They must not influence initialization, proposal schedule, acceptance, budgets or the cost verdict. No numerical signal/recovery bar is applied to them.

## 9. Output and resource contract

One measured job only, under `audit/run_bounded_agg.py`, with:

| Resource | Fixed ceiling |
|---|---:|
| Wall time | 600 seconds |
| Aggregate CPU time | 600 seconds |
| Aggregate sampled memory and per-process address space | 2,048 MiB |
| Workers | 1 |
| Numerical-library threads | 1 |
| Measured proposals | 10,000 total |
| Full S105 calls | 0 |
| Retries or resumes after failure/termination | 0 |

Retain machine/runtime/compiler/dependency versions, input/model/source hashes, exact command, seeds/domains, counters, per-start and per-fixture timing, scalar-score verification totals, control results, oracle diagnostics, progress records and the wrapper's unedited resource log.

Every retained state includes fixture/start/proposal identifiers, raw 97-letter plaintext, A and B in rank-to-symbol order, inverse b, c, L, signs, all chain starts, all derived primer ranks, integer score, acceptance/retention provenance and independent 97-position forward/inverse witness. The harness has no nomination threshold: every state is labeled `DEVELOPMENT_ONLY_NOT_NOMINATED`. Keep the final state and best state for all forty starts and the deterministic best across all four starts for each fixture. These outputs must not be presented as solver recovery evidence.

For each of the 10,000 proposals retain a compact audit row: fixture/start/index/type, proposed coordinate/change, old and proposed integer scores, acceptance word, acceptance/retention decisions and reference-agreement status. Source and public fixture inputs make these rows reproducible without recording every full intermediate state.

A wrapper kill, exception, budget overrun or incomplete proposal count is `INCOMPLETE`, never a completed negative. Preserve partial artifacts. A failed mandatory control is `GATE_FAILED`, even if the wrapper terminates normally.

## 10. Verdict, publication order and stops

The only successful verdict is `FEASIBLE_FOR_DEVELOPMENT`, requiring all mandatory controls, all 10,000 independent update comparisons, all retained witnesses, all counters and resource checks, and COST_PASS. This permits drafting a later bounded development registration; it is not DEV_PASS, validation GO or target authorization.

If all mandatory controls and resources pass but any fixed cost projection exceeds 45.000 seconds, report `COST_NO_GO`. Neither successful engineering nor cost failure establishes the cipher family's truth, falsehood, identifiability or recoverability.

Publication and execution order:

1. Commit and push **this Markdown registration alone**, before implementation or generated fixture artifacts. Review the prospective scope and fixed choices.
2. Implement the primary kernel and separately written literal reference. Generate the ten public profiling and twenty public correctness fixtures by this fixed recipe. Add the QA manifest naming the actual registration commit/hash, public input/model/source manifests, run command and the registered ceilings in a later commit. Record the actual review of source, counters, controls and input isolation; same-model reviews remain labeled as such.
3. Freeze and push the exact implementation, reference, input, model and environment pins before the measured job. Entry requires those pins and an explicit reviewed-readiness receipt; this document contains no invented future source hash.
4. Execute the one bounded job. Freeze all outputs and resource records before interpreting its verdict. Publish the entire result, failures and same-model review limitations; do not overwrite the registration or evidence.
5. A materially different architecture, changed threshold or second measured version needs an additive new registration and review. It is not a retry of this phase.

The rolling procedure's stop conditions apply: mandatory control failure, checker disagreement, contamination, changed threshold, unverified dependency, budget overrun or evidence contradicting an earlier claim stops execution for review. No concealed validation panel is generated or consumed here. No historical target is admitted, no possible target solution is constructed, and no outside submission follows from this phase.
