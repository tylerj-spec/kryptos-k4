# Claude's different-model review of the P35 exploratory draft and its implementation — 19 December 2026

Affected ledger IDs: none. Review and synthetic checks only; no K4 computation, no ledger promotion.
Validation: `python3 -I audit/p35/claude_review_20261219/crosscheck_chatgpt.py LM6.bin OUT.json` (result in
`CROSSCHECK_RESULT.json`); ChatGPT's 25 tests (`test_p35_draft.py` under `run_bounded_agg.py`) pass here in 7.5 s;
`audit/p35/claude_review_20261219/test_p35.py` passes; pin and ciphertext-identity checks in §2. Environment: Ubuntu
24.04, Python 3.13.18, NumPy 2.5.3, order-6 model rebuilt from the pinned sources (g++ 13.3, glibc 2.39) at the pinned
digest b1a2a3c7….
Independent review: YES for the scope stated in §1 (Claude reviewing ChatGPT's draft and code). It does not cover the
launcher, container, custody operations or reviewer contexts, which do not exist yet.

**Reviewed:** `audit/p35/DRAFT_PREREGISTRATION_20261219.md` and `audit/p35/draft_implementation/` at `623db15`.

## 0. Verdict
**ADOPT, WITH THE AMENDMENTS IN §4.** The draft's equations, primary-selection rule, null, statistic, outcome table and
custody design are sound, and the synthetic implementation does what it says in every check below. The draft is not
yet runnable, and it says so itself: the launcher, image pin, in-container resource accounting, custodian operations,
reviewer contexts and QA manifest are still missing (§5).

**Reconciling duplicate work.** Claude wrote a parallel P35 draft the same morning
(`audit/p35/claude_review_20261219/PREREGISTRATION_DRAFT.md`). It is withdrawn in favour of ChatGPT's draft. Its useful
parts are offered here as amendments, not as a competing registration.

## 1. Scope of this review
- **Checked:** the scientific design (question, exploratory label, search scope, primary, statistic, nulls, outcome
  table, stop rules); the scalar cipher and classifier references; the saved-score recount the draft asked for (§10
  item 2); the pins; and the a1/x2 facts the draft relies on.
- **Not checked:** the custody code paths beyond running ChatGPT's tests; any deployment. Same-model limits apply in
  reverse: this is one Claude review.

## 2. Independent checks (development data only)

| Check | Result |
|---|---|
| Pins in draft §3 | All 8 file hashes match. `audit/p33/PROTOCOL.sha256` verifies 21/21. The sorted 22-path allowlist hashes to `be2e9613…`, as stated |
| Ciphertext identity | `r39/ic_gate/k4_ciphertext.txt` (bytes `2797de14…`) normalises to 97 letters whose sha256 is `eea81357…`. The same 97 letters are in `r34/k4_ciphertext.txt`, in `strictblind/sealed/common.py` and in the `r53/frozen` record. This hashes the file only; nothing was computed on K4 |
| Model | Third independent rebuild at the pinned digest (after the hosted Ubuntu 22.04 jobs and R84) |
| Unchanged-runner reproducibility | The frozen runner, run here on rehearsal-1's C0051 and C0014, reproduces the saved rehearsal-1 answers in every field (label, confidence, ranking, every z, plaintext, claim) under a different Python and NumPy |
| Scalar cipher, `p35_reference` vs Claude's separately written `forward_o3` | Agree on all 582 saved O3 candidates (dev sets 3–4, the 80 shuffled nulls, two dress runs). All 72 confident O3 answers (a1 33, rehearsal-1, P38-dev, x2) re-encrypt to their committed ciphertexts under both. All 60 settings round-trip |
| `classifier_reference` vs frozen `classify33.answer_one` | Identical output on all 582 feature rows |
| Saved O3 score recount (draft §10 item 2) | See below |
| Statistic | S (saved `lm6`) and the classifier's O3 z rank inputs identically: z is the smaller of two increasing linear maps of `lm6` (`CAL.json` means −1.264 and −1.240, spreads 0.0162 and 0.0194). So S and the classifier cannot disagree on order |

**Saved-score recount.** The rule, fixed before running, was: a float64 recount must match every saved `lm6` within
1e-9 per letter. **It failed**: 574 of 582 differ, by at most 1.6e-7. The cause is in the frozen `lm33.score`: it adds
the full-order terms with one float32 NumPy sum. A recount that emulates that sum reproduces all 582 saved values bit
for bit. The adopted recount should require that bit-exact emulation, and report the float64 recount beside it with a
stated tolerance of 1e-6 per letter. A 1.6e-7 rounding difference cannot change the ≥ comparison in practice. Ties
already count against the target.

## 3. Facts the draft relies on, rechecked from the public record
- **a1 certifies O3 under the original bars.** ChatGPT's post-reveal aggregate (`audit/reviews/p33_chatgpt_20261219/
  post_reveal/AGGREGATE_REVIEW.md`) gives O3 33/40 confidently identified, with 24/33 registered exact. Claude did not
  re-score a1's truth. This review accepts that count on ChatGPT's record, plus its zero-discrepancy check against the
  frozen evaluator.
- **x2's two confident O3 labels are false readings.** X009 and X019 come from the reset-feedback construction: right
  primer, right first two blocks, wrong ending. Claude's objective block rule W (§4 A1) had been fixed and committed
  before the truth reveal (author times 10:06–10:07; reveal commit 10:08:52). It rejects both by more than 1.0
  (lowest blocks −2.28 and −2.20 against a threshold of −1.10). Claude had not read `truth.json` when it scored them.
  The branch was pushed later, at 10:29, so the public evidence for that order is the commit author times, which
  Claude records but cannot prove.

## 4. Amendments to adopt before freezing
- **A1. Report an objective whole-text diagnostic beside the readers.** Add W (`claude_review_20261219/wholetext.py`)
  to the output freeze for all 201 primaries. W cuts each primary into its own lag-blocks and scores each block under
  the pinned order-6 model. It is calibrated beforehand on development data only (`CALIBRATION.md`):
  - it rejects all 493 development false readings and R0073;
  - it passes correct plain-English O3 plaintexts about 95% of the time at their own lag, and K1–K3 windows 80%;
  - it fails Germanic respelling every time.

  So **W must not gate**: the reader verdicts in draft §8.2 bind. W is kept out of the reviewer packets. A reader PASS
  with W FAIL is recorded as a disagreement and goes to Tyler with the block scores before the published-letter
  evaluation. Reason: x2 shows confident readings with perfect English prefixes, and a number fixed in advance guards
  against a reader over-reading one.
- **A2. Say how respelled English is judged.** Draft §8.2 item 2 forbids reinterpreting letters. Tyler welcomes
  Germanic or phonetic spellings as possible plaintext (`k4kit/CLAUDE.md`, "Talking to Tyler"). Fix this before any
  run: a span counts as explained when it reads as English words **with no letter changed**, and each respelling is
  listed in the verdict. A reading that needs a letter substituted, inserted or dropped stays unexplained.
- **A3. Record the normalised ciphertext hash** `eea813570c7f1fd3b34674e47b5c3da8948026f5cefee612a0b38ffaa515ceab` in
  the adopted manifest, next to the file-bytes pin, with the note that it equals the r53 frozen record.
- **A4. The saved-score recount rule is in §2.**
- **A5. Budget headroom.** On the hosted runner x2 took a median of 83.5 CPU-s per input (maximum 87.1); a1 took 63.5.
  At x2's rate, 201 inputs is about 16,800 CPU-s against the 21,600 aggregate cap, so about 28% headroom. Keep the cap;
  do not reduce the null count. On the 4-vCPU standard runner the wall estimate is about 70 minutes, inside 7,200 s.
  Aggregate RSS will count the memory-mapped model once per worker (about 1.4 GB each here), roughly 6 GB in total,
  inside 12,288 MiB. State that this is shared page cache counted more than once.
- **A6. Entry condition 3 (P33/P34 scientific review).** ChatGPT's source, math and witness review is PARTIAL. Claude's
  view is that the missing piece, an independent reimplementation of the whole search, should not block an
  **exploratory** run:
  - any positive is checked by machinery that does not depend on the search: the forward witness, the readers and the
    later published-letter check;
  - a negative is already labelled as excluding nothing.

  Record this as a scoped disposition, signed by both models, rather than leaving the condition ambiguous.

## 5. Still missing before the target is admitted (none of these is done)
1. The launcher: a hosted job that verifies the merged custody commitment and input hash **before** starting the
   worker, and runs `run_bounded_agg.py` inside the same container as the solver (network off, non-root, read-only
   mounts of the 22 allowlisted files and the model).
2. The pinned image digest and runtime versions.
3. The custodian. Someone outside Git generates the placement seed and keeps the seed and map private through both
   review phases. ChatGPT already escrowed the a1 and x2 secrets this way, so ChatGPT is the natural custodian.
4. Reviewer contexts: two fresh, restricted readers (one not ChatGPT), with fixed instructions and the roster frozen
   in advance.
5. The QA manifest and a round number, merged in the order the draft gives.

Proposed division: ChatGPT acts as custodian and adapts the hosted a1/x2 job into the launcher. Claude reviews that
launcher and provides one of the two readers, starting from a fresh context with no repository access. Under D-8, no
further sign-off from Tyler is needed once these five items and the §4 amendments are merged.

## 6. What this review does not change
No frozen file, threshold, null count, primary rule or outcome definition changes here. The expectation stands: the
most likely result is no signal. O3's family and lags are crib-conditioned, so any positive is exploratory, and goes
to Tyler first and to no outside checker without his go.
