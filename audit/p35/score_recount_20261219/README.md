# Independent saved LM6 score recount

Rule identifier: `p35-independent-lm6-recount-v1-20261219`.

This additive audit independently looks up and sums the terms for an already
saved P35 O3 candidate. It checks a saved score against a conservative numerical
error envelope. It does not run a solver, generate candidates, train a model,
rank candidates, select a different winner, or modify any existing record.

The implementation and acceptance rule were fixed using code and synthetic
fixtures only. No stored development features, target data, clues, truth files,
or production model were opened while preparing this directory. This is a
same-model engineering check, not a different-model signoff or authorization to
inspect target material.

## Production inputs and fixed pins

The production command accepts four required arguments and no model, order,
header, score-tolerance, or ranking overrides:

```bash
python3 -B audit/p35/score_recount_20261219/score_recount.py \
  --features /absolute/path/to/authorized_development_features.jsonl \
  --model /absolute/path/to/registered_model.bin \
  --expected-count 582 \
  --report audit/p35/score_recount_20261219/new_development_recount.json
```

The example is a command template, not a claim that this audit has been run on
development data. The expected row count must come from the authorized input
specification, not from whatever happens to be in the file being audited.

The production model requirements are:

| Requirement | Fixed value |
| --- | --- |
| SHA-256 | `b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a` |
| Header bytes | `52 35 39 4c 4d 06 00 00` (`R59LM`, order 6, zero padding) |
| Table format | Little-endian IEEE binary32, orders 1 through 6 |
| Entry count | 321,272,406 |
| Exact file size | 1,285,089,632 bytes |
| Nonfinite entries | Forbidden throughout the entire model, including unused entries |

The model is opened read-only. A bounded streaming pass checks every entry for
finiteness and hashes every byte. Individual lookups use `mmap.ACCESS_READ`
windows of at most 65,536 bytes and `struct.unpack_from("<f", ...)`. The model is
checked for metadata changes during hashing and after all scoring. The auditor
does not import NumPy or the frozen solver.

Each JSONL line must contain a complete feature row in this form:

```json
{
  "id": "SYN000",
  "cands": {
    "O3": {
      "family": "O3",
      "plaintext": "EXACTLY_97_ASCII_UPPERCASE_LETTERS",
      "claim": {
        "family": "O3",
        "alphabet": "AZ",
        "mode": "VIG",
        "lag": 24,
        "primer": "EXACTLY_LAG_ASCII_UPPERCASE_LETTERS"
      },
      "lm6": -1.2345
    }
  }
}
```

The explanatory placeholders above are deliberately not valid candidate text.
Actual plaintext must contain exactly 97 ASCII A–Z letters. Primer length must
equal an integer lag from 24 through 33. The supported alphabets are `AZ` and
`KA`; modes are `VIG`, `VARB`, and `BEAU`. IDs must be unique, nonempty strings.
Every row must contain `cands.O3`; no row or missing family is silently skipped.
Blank lines, malformed JSON, duplicate JSON keys, nonfinite numbers anywhere in
a row, wrong lengths, duplicate IDs, missing candidates, score violations, and
count mismatches fail the audit. Other candidate families are never scored.

The input limit is 64 MiB, with at most 1 MiB per line. These are defensive file
limits, not a search or candidate budget.

## Scalar score and separate streams

For a stream `X`, position `i` (zero-based) reads the order
`min(i + 1, 6)` table entry indexed by the last letters of that stream, with the
oldest letter most significant in base 26. The plaintext and primer each start
with their own order-one context. They are never concatenated before lookup.

The mathematical score being checked is

\[
S = \frac{\operatorname{LM6}(P)+\operatorname{LM6}(Q)}{97+\ell},
\]

where `P` is the 97-letter plaintext, `Q` is its primer, and `ell` is the lag.
The independent scalar result is `math.fsum` over all separately generated
stream terms, followed by division by `97 + lag`. Separate stream sums are also
reported. Combining the already indexed terms in one `fsum` does not introduce
context across the stream boundary.

Every table entry is a binary32 value exactly representable in binary64. The
auditor additionally accumulates the selected values with exact `Fraction`
arithmetic. This supplies an exact real score and an exact error for the reported
`math.fsum` result; the proof does not assume that a particular platform's
`math.fsum` is perfectly rounded.

## Fixed conservative acceptance envelope

The reference semantics are the frozen `LM6.score` in
`audit/p33/solver/lm33.py` and the O3 normalization in
`audit/p33/solver/solve33.py`. The scorer first accumulates the five lower-order
terms of each stream in binary64. It reduces the remaining binary32 table
entries using a NumPy binary32 sum and adds that tail result in binary64.
The two stream scores are added in binary64 and divided by `97 + lag`.

Let `u32 = 2^-24`, `u64 = 2^-53`, and

\[
\gamma_n(u)=\frac{nu}{1-nu}.
\]

For each stream `s`, let `n_s` be its tail count and `A_s` the exact sum of the
absolute values of its tail entries. These counts are 92 for the plaintext and
`lag - 5` (19 through 28) for the primer. Define

\[
E_{32}=\sum_s \gamma_{n_s}(u_{32})A_s.
\]

Any addition tree reducing `n_s` terms has at most `n_s` rounding operations
along a term's path, including a conservative allowance for a zero initializer.
Under IEEE round-to-nearest arithmetic, the absolute error is bounded by the
corresponding `gamma` times the sum of absolute inputs. Thus this bound covers
sequential, pairwise, and ordinary vectorized binary32 reduction schedules; it
does not depend on reproducing a particular NumPy summation order.

The implementation also requires
`A_s + gamma_(n_s)(u32) * A_s <= largest_finite_binary32` for every tail. This
conservatively excludes intermediate overflow. Binary32 addition results in the
subnormal range are exact multiples of the minimum binary32 subnormal, so
gradual underflow introduces no extra additive summation error here. The rule
assumes IEEE round-to-nearest behavior with gradual underflow; it does not
certify a historical computation performed with flush-to-zero arithmetic.

Let `A` be the exact sum of the absolute values of all selected terms from both
streams. A prefix term has at most eight binary64 operations along its path:
five prefix additions, the addition of the tail, the addition of both stream
scores, and the final division. Taking the approximate tail inputs into account
gives the additional bound

\[
E_{64}=\gamma_8(u_{64})(A+E_{32}).
\]

The largest possible finite binary32 input magnitudes, multiplied by at most
130 terms, remain far inside binary64's finite range. Nonzero exact totals are
multiples of `2^-149`; division by at most 130 also remains far above binary64
underflow. The denominator is an exactly representable integer.

Let `C` be the independent scalar score, `S_exact` its exact rational reference,
and `R = abs(C - S_exact)`. The saved score is accepted only when

\[
\left|S_{saved}-C\right|
\leq
\frac{E_{32}+E_{64}}{97+\ell}+R.
\]

All terms of this bound and the comparison itself use exact rational arithmetic.
The report converts each bound to binary64 with outward rounding using
`math.nextafter` when needed. No decimal tolerance is guessed or tuned from
stored outputs. A difference smaller than the conservative envelope can pass;
the check is not a proof that every last stored bit matches a specific NumPy
build.

## Ranking policy

A passing recount says that the stored score is numerically consistent with
the fixed scorer within the stated envelope. It does **not** imply that
rounding cannot change ranks. Close candidates can tie or reverse order.

The synthetic order-six test includes two 92-term tails. One is
`[-1e8, -2, -1, ..., -1]`; the other is `[-1, ..., -1, -1e8]`. Their exact totals
are `-100000092` and `-100000091`. On the tested frozen scoring method with
NumPy 2.3.5, the binary32 tail totals are `-100000080` and `-100000088`, reversing
their strict order. Both fall within the conservative envelope. These values
are an arithmetic fixture, not observations about any actual saved candidate.

The auditor preserves row order and saved values. It reports scalar scores and
bounds for inspection, never substitutes those values into the frozen feature
record, and never recomputes ranks, selected winners, or downstream statistics.

## Receipts and failure behavior

Each successful workflow report records:

- The auditor source SHA-256 and checked SHA-256 pins for all frozen semantics
  references.
- The complete feature file SHA-256, byte size, physical row count, unique-ID
  count, validated candidate count, pass/fail counts, and zero skipped rows.
- The raw SHA-256 of each JSONL row and a canonical JSON SHA-256 of its O3
  candidate, preserving the original physical order.
- The complete model SHA-256, header, exact byte count, order, and number of
  entries checked for finiteness.
- The saved score, scalar score, absolute deviation, full error envelope,
  binary32 and binary64 contributions, exact scalar reference error, and stream
  term counts for each candidate.
- The rule identifier, Python runtime, command arguments, and explicit limits
  on what the check certifies.

The frozen-source pins are:

| Source | SHA-256 |
| --- | --- |
| `audit/p33/solver/lm33.py` | `3060b21bdecf27a04adb03afdcfbc6c2c8a3585192dd7947f3c8ffe0ddb1b072` |
| `audit/p33/solver/solve33.py` | `838e98cfa7159ec0bfb60b545b5c572f0d89c6a9eb10b4c86fd62060333122a6` |
| `r59/blind/lm_build.cpp` | `87b521d7654c07ead5b3bdbaa1da24c5ff60f10ae95b8f9aa8cf83673e2fc915` |

Model or source validation failure occurs before feature access. Workflow
failures produce a `FAIL` report and exit status 2. Reports are created with
exclusive-create mode: an existing file or symlink is never overwritten. If the
requested report path already exists, the command fails before input access
and emits a small JSON failure diagnostic on standard error. If the report
cannot be created, the failure report is emitted on standard error and the
command exits 2. Argument-parser failures also exit 2.

## Synthetic validation and resource evidence

`test_score_recount.py` uses only generated strings and artificial models in
temporary directories beneath this directory. Small fixtures use explicit
test-only headers/orders/digests through a private reader seam. No production
CLI flag relaxes a pin. The sparse order-six fixture has the same exact byte
layout and size as the production model but contains artificial values.

The full suite parses the pinned frozen source with `ast` and executes only its
unmodified `LM6` class body; it never imports `lm33.py`, which would read the real
quadgram table. The test invokes the exact frozen `LM6.score` method. It supplies
the instance's table views using a single NumPy payload map. This constructor
seam is deliberate: the frozen constructor briefly holds two full-file maps,
which exceed a 2048 MiB virtual address-space limit. Constructor validation is
covered by the independent reader's tests, not by that parity fixture.

Coverage includes corrupt magic/order/padding, truncation and extra bytes,
digest corruption, unused nonfinite entries, model mutation, production pin
enforcement, uppercase text and length rules, every allowed lag, independent
stream boundaries, score tampering, exact and outward-rounded bounds, overflow
rejection, duplicate/missing rows, blank/malformed/nonfinite JSON, duplicate
keys, CLI failure receipts, source/input hashes, input immutability, report
overwrite protection, and the synthetic rank reversal.

All runs use the unchanged `audit/run_bounded_agg.py` wrapper. It couples its
resident-memory budget to per-process `RLIMIT_AS`. The final full run therefore
uses a 2048 MiB budget for the single NumPy sparse-file mapping, while reporting
the much smaller observed resident memory separately. The independent reader
uses bounded windows and has no full-file virtual mapping.

| Run | Outcome | Tests | Wrapper wall | Wrapper CPU | Sampled aggregate peak RSS | Per-process peak RSS |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Small fixture run | COMPLETE / PASS | 19 | 0.251 s | 0.186 s | 0.2 MiB | 24.0 MiB |
| Initial full attempt | INCOMPLETE / FAIL | 19 plus setup error | 7.520 s | 7.503 s | 34.6 MiB | See retained receipt |
| Corrected full parity run | COMPLETE / PASS | 23 | 7.514 s | 7.381 s | 34.7 MiB | 45.7 MiB |

The small run finishes before most 250 ms wrapper samples; its per-process
peak is the useful memory observation. The initial full failure and traceback
are retained in `full_attempt1_bounded_run.json` and
`full_attempt1_test_receipt.json`; it was not a score discrepancy. The corrected
run's evidence is in `full_bounded_run.json` and `full_test_receipt.json`.

To run again, choose fresh log and receipt names; receipts are never overwritten:

```bash
python3 -B -I audit/run_bounded_agg.py \
  --manifest audit/p35/score_recount_20261219/QA_SMALL.json \
  --log audit/p35/score_recount_20261219/new_small_bounded_run.json \
  -- python3 -B audit/p35/score_recount_20261219/test_score_recount.py \
  --small --receipt audit/p35/score_recount_20261219/new_small_test_receipt.json

python3 -B -I audit/run_bounded_agg.py \
  --manifest audit/p35/score_recount_20261219/QA_FULL.json \
  --log audit/p35/score_recount_20261219/new_full_bounded_run.json \
  -- env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B \
  audit/p35/score_recount_20261219/test_score_recount.py \
  --receipt audit/p35/score_recount_20261219/new_full_test_receipt.json
```

These checks establish only synthetic implementation behavior. A production
model/development-feature audit still requires the exact registered model and
separately authorized inputs.
