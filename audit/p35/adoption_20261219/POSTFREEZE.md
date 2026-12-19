# Prospective P35 post-freeze adapters

These files implement later verification and evaluation entrypoints. They contain no adopted production plan, actual reviewer judgments, target inputs, model/features, private custody, clue positions or execution approval. They have not been executed on any actual experiment. The separately bounded `test_postfreeze.py` suite uses explicitly fabricated scores, readers, Git history and position stand-ins; its actual engineering result appears below.

`postfreeze.py` is called only by the common authenticated, claimed, bounded controller:

```python
run_phase(phase, *, request, control, client, reader, checked, plan) -> dict
```

`request["parameters"]` has exactly the keys below. Every `*_ref` uses the admission schema `{commit,path,sha256}` and must refer to merged, hash-matching bytes. Only verification accepts local absolute paths. `request["predecessors"]` remains the ordered complete phase-receipt chain enforced by the common controller.

| Phase | Parameter keys |
|---|---|
| `verify` | `inputs_path`, `solver_output`, `model_path`, `launch_receipt_ref`, `launch_stdout_ref`, `launch_stderr_ref`, `custody_ref` |
| `whole_text_packet` | `output_freeze_ref` |
| `lag_block_packet` | `output_freeze_ref`, `whole_text_reviews_ref` |
| `blind_evaluation` | `output_freeze_ref`, `whole_text_reviews_ref`, `lag_block_reviews_ref`, `custody_reveal_ref` |
| `clue_evaluation` | the four preceding refs plus `blind_evaluation_ref` |

`solver_output` is the original launcher output root containing `resources.json` and `run/{features.jsonl,answers.json,features.log,solver_log.txt}`. The two container log refs must share the launch receipt's commit. The launch receipt must bind the exact predecessor preflight receipt hash, and its dispatch, authenticated job, runtime image, inputs and sole custody-linked claim must agree with that completed preflight. The controller preserves any failed phase and its spent allocation; this adapter neither retries nor borrows time.

## Reviewed plan metadata

`plan["evaluation"]` has the following exact structure, populated with real paths and pins only when the eventual plan is reviewed and adopted:

- `schema: p35-postfreeze-contract-v1`.
- `paths`: the ten distinct round-scoped paths keyed by `verified`, `score_recount`, `output_freeze`, `whole_text_packet`, `whole_text_reviews`, `lag_block_packet`, `lag_block_reviews`, `custody_reveal`, `blind_evaluation`, `clue_evaluation`.
- `score_recount_source`: `{path,sha256}` for the actual reviewed `audit/p35/score_recount_20261219/score_recount.py`.
- `clue_reference`: `{commit,path,sha256,format,symbol,index_base}` for the existing canonical published-letter reference. Supported `format` values are `json_positions` and `python_literal_positions`; `symbol` identifies the JSON key or one top-level Python literal assignment. `index_base` is integer 0 or 1. Literal pairs or a mapping may associate an index with an uppercase letter or contiguous uppercase string; expansion must yield exactly 24 unique in-range positions.

The common pre-adoption plan checker validates reference **metadata only**. It must not open canonical clue bytes. The clue adapter reads and parses the exact declared literal only after the complete review/reveal chronology and private reconstruction pass. Python reference files are parsed with `ast.literal_eval`; they are never imported or executed. An unsupported or ambiguous existing representation fails and requires prospective source review; there is no alternate-file discovery or fallback.

## Verification and the output freeze

The verifier checks exactly 201 unique IDs, the full eight-feature menu, all 1,608 full 97-position witnesses, the original classifier and every reported per-input CPU sum. A sum over 300 seconds stops interpretation as incomplete/over budget. It preserves the reported-CPU semantics; it does not pretend the frozen solver has a per-input watchdog.

The single primary is a deep copy of each saved `cands.O3`, even when the classifier names another family or abstains. No score recount, reader or clue can select another candidate. The unchanged scalar cipher/classifier reference is used directly. Draft `scope()` checks and synthetic CLI entrypoints are neither patched nor invoked on production data.

The independently authored saved-score recount runs as an ordinary child of the verifying process, in the **same aggregate process group**. It receives the original features path, pinned model, fresh report path and `--expected-count 201`. No nested aggregate wrapper, fresh 600-second allocation, model substitution or recount retry is supplied. The common verify-phase allocation pays for the parent and child. Its fixed numerical rule must pass on every row; the saved scores remain the statistical inputs.

Verification writes `VERIFIED.json`, `LM6_RECOUNT.json`, `SINGLE_SOLVE_CLAIM.json` and recount stdout/stderr under its fresh control directory. Its result describes `files_to_freeze` and `merged_files_to_freeze`; the coordinator copies and hashes the actual bytes, commits and merges the complete output freeze. Verification does not auto-approve a manifest.

The output manifest schema is `p35-adopted-output-freeze-v1`, with exact keys `schema`, `scope`, `readiness_ref`, `plan_ref`, `source_protocol_sha256`, `files`. `scope` equals the adopted P35 scope. Each file entry is `{path,sha256}`, with a distinct path under the actual round. The **14 required roles** are:

`inputs`, `features`, `answers`, `verified`, `score_recount`, `resources`, `custody_commitment`, `review_roster`, `launch_receipt`, `prestart_claim`, `solver_log`, `features_log`, `container_stdout`, `container_stderr`.

The verified and score-recount paths must equal the plan's fixed paths. Every one of the nine local-file hashes and five original merged refs in the sole completed bounded verify-phase receipt must match its frozen role. Original merged refs must also precede the verification receipt, and their bytes must equal the frozen copies. This binds the original logs, resource receipt and sole solve claim as well as the verified records and score recount. Later readers load only the declared immutable Git blobs, recheck saved witnesses/classification/provenance, and reject substitutions. The original hash-only custody commitment and solve claim are retained; the private map is absent.

## Reader packets and judgments

The whole-text packet contains the fixed instructions, their hash, roster and primary-record hashes, and all 201 opaque IDs with their raw 97-letter primary strings. Its records contain no scores, lags, keys, ciphertext, source identity or clue information. Its fixed order is sorted opaque IDs, preserving the precommitted secret placement.

Whole-text judgments use schema `p35-adopted-readability-reviews-v1`, the adopted `scope`, `phase: WHOLE_TEXT`, fixed `instructions_sha256`, `roster_sha256`, `primary_record_sha256`, `packet_ref`, and `records`. Each of the 201 records has an `id` and exactly two `reviews`, matching the adopted roster's `reader_id` and complete `{kind,identity,version}` identity.

Each review records `verdict` (`PASS`, `FAIL`, `NOT_ESTABLISHED`), a nonempty `reason`, nonempty `prior_exposure`, booleans `target_recognized` and `access_breach`, `segmentation` (optional only for a non-passing review), and sorted distinct zero-based `unexplained_positions`. A supplied segmentation may add only ASCII spacing, punctuation and case; stripping those additions must reproduce all 97 original letters exactly. A PASS has no unexplained position. These are validation rules for actual recorded judgments; the code does not generate or authenticate human/model reading quality.

The next packet is produced only after the initial judgments are merged. It adds each candidate's own frozen lag and all intervals `[jL,min((j+1)L,97))`, including the final partial block. It carries the frozen initial judgments and links their exact ref. Lag judgments use the same review schema with `phase: LAG_BLOCKS`, the fixed block instructions, their own `packet_ref`, and `whole_text_reviews_ref`.

The same two reviewers must preserve their original segmentation. Every lag review supplies the complete `lag_blocks` and one integer `unexplained_counts` value per block. A final PASS requires an initial PASS and zero unexplained characters in every block. Failure, uncertainty, disagreement, recognized-source disclosure or access breach cannot become a positive reading. Recognition or a breach is reported and blocks a clean positive result; cases are not dropped to rescue a statistic.

Output freeze, initial judgment freeze and lag judgment freeze are distinct ordered merged commits. Packets are exact immutable bytes and cannot postdate their judgment freezes; a packet and its judgments may be co-published. Access restrictions and the two-reader roster remain governed by admission's actual operational receipts, not just assertions in a packet.

## Custody reveal and the two evaluations

The custody reveal path is fixed before execution. It must be absent from history through the lag-review freeze, and appear in a distinct later merged commit. The reveal schema is `p35-adopted-custody-reveal-v1` with `scope`, `commitment_sha256` and `private_custody`. The private schema is the new production schema, not the synthetic draft's schema.

Both packet-producing entrypoints also refuse if that reveal path is already present in current main's history. They do not produce a reader packet after a premature public disclosure and leave the problem to be discovered only at final evaluation.

The verifier checks all private/seed/input commitments, the exact admitted source identity and normalized hash, readiness-linked source provenance and the complete 201-row permutation map. Only then does it lazily import and call the pure `production.construct_records` helper, comparing its entire rebuilt inputs/private record/commitment. It never opens the original target file again. Path-history checks do not prove that no copy leaked elsewhere; the existing custody/access evidence remains necessary.

`blind_evaluation` is blind to published-letter content. It runs after the permitted map reveal to identify the one source, computes the fixed statistic from saved O3 scores and all 200 nulls, and records the original label/confidence and both-reader outcome:

`p_score = (1 + count(null_saved_lm6 >= source_saved_lm6)) / 201`.

Ties use `>=`; weak, abstaining and duplicate nulls remain included. A classifier/score signal requires label O3, confidence at least 0.50 and `p_score <= 0.01`. This stage never reports a candidate for independent verification because the secondary clue check is still pending.

The clue phase requires the merged blind report to match a recomputation from the same frozen evidence. After repeating review order, absence-before-reveal and custody reconstruction, it reads the single canonical reference. It reports the source's X/24 and `(1 + count(null X >= source X))/201` as a secondary diagnostic. A candidate for independent verification requires the original O3 confidence/score bars, both complete clean reader passes, all 97 witness positions and all 24 published positions. Otherwise it reports the fixed failure or invalid-access disposition.

Every result remains exploratory. No file claims `VERIFIED SOLUTION`, permits another search, reranks alternatives, changes thresholds, or treats a failed run as a general family exclusion. A candidate requires the separately authorized independent-verification process.

## Source-only artificial tests

`test_postfreeze.py` defines eleven tests covering the full 201-row/eight-family witness menu; exact O3 selection despite another winning family; missing/duplicate/timing/witness failures; packet field separation; reader identity and letter preservation; the final short lag block; unexplained text/recognition; all-null `>=` score tails; complete production-style custody reconstruction with a **toy identity**; premature-reveal rejection; and literal-reference parsing without executing Python. The joined verification/output-freeze check uses fabricated temporary artifacts and a mocked score-auditor child. It verifies all 14 frozen roles and rejects changed verified bytes, logs, resources, custody, the solve claim, or the predecessor preflight hash/dispatch. It does not invoke the real auditor or load a model.

These tests do not import the original solver or score-recount module, open the real model or any actual experiment artifact, use canonical letters/positions, or perform network/Git mutations. The coordinator executed all 11 tests through the unchanged aggregate wrapper under `PRODUCTION_SOURCE_TEST_BUDGET.json`: **PASS**, 8.266 seconds wall, 8.109 seconds CPU and 113.9 MiB sampled aggregate RSS. `POSTFREEZE_SOURCE_TEST_RESOURCES_01.json` retains the exact receipt. This is artificial engineering QA, not an actual solve, independent-model adoption or readability review.
