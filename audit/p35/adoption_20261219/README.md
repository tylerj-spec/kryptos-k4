# P35 production admission component — prospective, 19 December 2026

**This directory contains new source for review, not an adopted target registration.**
No actual readiness record, round allocation, reviewer roster, private placement
seed, input batch, attempt tag or target output is created here. No K4 text,
generated candidate, known-letter reference, private truth or model binary was
read to prepare this component. The existing launcher's target refusal remains.

`admission.py` implements the admission/evidence portion of the proposed production
adapter. It has a read-only readiness CLI and two library functions for later
reviewed integration: `check_custody` and `claim_once`. It contains no target
preparer, container start, solver invocation, reader delivery or clue evaluation.
A successful readiness report says `production_workflow_complete: false`; it is
not sufficient to start a target job. Identities, substantive review and actual
access restrictions cannot be authenticated by accepting a JSON declaration.

## Authority and remaining adoption work

The controlling sources are the current [continuation runbook](../../CONTINUATION_RUNBOOK_20261219.md),
[rolling procedure](../../OPERATING_PROCEDURE_ROLLING.md),
[P35 draft](../DRAFT_PREREGISTRATION_20261219.md),
[Claude's signed draft review](../../reviews/P35_CLAUDE_REVIEW_20261219.md) and
[ChatGPT's scoped deployment review](../../reviews/P35_CHATGPT_DEPLOYMENT_REVIEW_20261219.md).
The draft's final adoption and implementation requirements remain open.

The existing Claude review covers the unchanged scientific design, primary,
null/statistic, scalar cipher/classifier and original synthetic draft at its
identified commit. It explicitly excludes deployment, operational custody and
reader contexts. It can remain the review for that unchanged material. A scoped
different-model review must cover the actual revised launcher, saved-score
numerical rule, new production adapters, final registration/QA/source/runtime
pins, reader arrangements and amendment dispositions. Same-model engineering
agents and green tests do not provide that review. In particular, Claude's
original proposed score rule and the later scalar error-envelope rule need an
explicit final disposition before adoption.

The user's D-8 authority already supplies permission for a valid run and Git
publication. There is no additional routine owner approval in this component.
There is also no new P38 numerical gate, new a1 acceptance panel, whole-optimizer
reimplementation requirement, automatic W veto or mandatory per-case watchdog.
The existing original acceptance/risk/scientific evidence is linked, not replaced
by the public packaging smoke. The reported 300 CPU-second per-case rule and
hard aggregate limits retain their distinct meanings.

The concrete remaining order is:

1. Complete the new adapters listed below and retain successful deployment,
   independent score and exact reusable runtime evidence. Reserve the next unused
   round after checking current main, open PRs and live jobs. Resolve contradictory
   active scope instead of duplicating it.
2. Freeze the final registration and source pins; obtain the scoped different-model
   review, concrete custodian and two distinct fresh restricted readers; merge
   registration, source/review and QA/gate/adopted readiness in the required order.
3. Only then prepare the original and 200 fixed nulls once, persist private custody
   outside Git and all solver/reviewer access, and merge the hash-only commitment.
4. Recheck live main, merged readiness/commitment and actual execution bytes,
   create the sole durable attempt claim, then start one bounded job in the same
   reviewed control flow. A claimed but unstarted/failed attempt is retained, not
   automatically retried or moved to another round.
5. Merge the complete output/witness freeze, then the initial whole-text reviews,
   then the lag-block reviews, then a matching custody reveal, in separate ordered
   commits. Only afterwards may the isolated fixed known-letter evaluator run.

## Evidence references and readiness schema

Every evidence reference has exactly `path`, `commit` and `sha256`: a safe
repository-relative path, a full 40-character Git commit and a full SHA-256.
The blob must match its digest at a commit ancestral to independently queried
live main. Operative readiness, registration, QA, source, roster, reader-access
and adoption-review records must also match the current main version. Historical
gate and deployment evidence remains pinned to its stated historical commit.

The CLI independently reads the fixed repository's live GitHub main reference.
`p35_pipeline.GitReader` then requires the local `origin/main` tracking ref to
equal it. The caller fetches beforehand. A mismatch stops; the checker does not
silently fetch, merge or modify a tracking ref. An active `audit/SEARCH_HOLD.md`
also stops this check. Actual active-job/coordination inspection remains the
runbook's separate operational preflight; no metadata Boolean proves it happened.

No production values or fill-in template are supplied here. The final
`p35-adoption-readiness-v1` object has exactly these fields:

| Field | Required meaning |
| --- | --- |
| `schema`, `state`, `authority`, `round` | `p35-adoption-readiness-v1`, `ADOPTED`, `D-8`, actual reserved `rNN` |
| `builder` | Actual `{kind, identity, version}`; kind is model or person |
| `registration` | Round's own nonempty `rNN/PREREGISTRATION.md` reference |
| `qa` | Round's actual `k4-qa-v2` manifest reference, blind mode, preregistered/gate stage, own earlier registration linkage, GO, original solve budget and input allowlist |
| `source_manifest` | `p35-adopted-source-manifest-v1` reference described below |
| `gate_docket` | `p35-existing-gates-v1` reference to the four existing substantive conditions and their exact evidence |
| `reader_roster` | Actual fixed two-reader roster reference and operational access receipts |
| `runtime` | Exact image/base/Python/NumPy/model/workers and retained smoke/fault/storage evidence |
| `independent_review` | Actual different-model/person `p35-adoption-review-v1` reference covering this exact core |

The four gate docket declarations are
`p33_original_pooled_and_o3_pass`,
`p33_chronology_and_overlap_complete`,
`p38_whole_text_risk_review_accepted`, and
`p33_p34_scoped_review_complete`, with a nonempty list of pinned `evidence`
references. Code checks their declared state and hashes. The substantive signed
reviews must establish those facts; a self-authored `true` is not independent
scientific evidence. The QA `synthetic_gate_path` points to this docket. Existing
`audit/check_guardrails.py` must also pass on the actual round: this component
does not replace that repository checker or claim to scan the blind allowlist
for published material.

The adoption review identifies its actual reviewer, uses
`verdict: APPROVE_SCOPED_ADOPTION`, and records a nonempty
`scope_and_amendment_disposition`. Its `reviewed_readiness_core_sha256` is SHA-256
of canonical JSON for all readiness fields except `independent_review`. Excluding
only that reference avoids a self-reference/hash cycle. This allows the reviewer
to cover exact source, QA, runtime and roster bytes before the final readiness
record is committed. It does not generate the review or authorize an agent to
sign for a different model/person.

### Source and runtime

The source manifest has exactly `schema`, `solver_files`, `adapter_files` and
`target_identity`. `solver_files` equals the 21 original protocol entries plus
`audit/p33/PROTOCOL.sha256`, with the original content and sorted-path hashes.
Every source hash is checked at the cited commit and current main. Adapter pins
must include this module, corrected `launch.py`, immutable `p35_pipeline.py` and
`p35_reference.py`, and `score_recount.py`; the final complete list must also
include every new phase adapter, workflow, instruction/schema and budget it uses.
Executed local adapter bytes must match. The fixed source-file and normalized
target hashes in `target_identity` are copied from existing signed provenance;
this check never opens that source file. The future preparer must actually verify
those bytes only after admission.

`runtime` has exactly `image_id`, `image_materialization_evidence`,
`base_repository_digest`, `python_version`, `numpy_version`, `model_sha256`,
`workers`, `smoke_evidence`, and `fault_probe_evidence`. It pins an immutable Docker
image ID, a base repository digest, an actual 3.11 patch version, NumPy 2.2.6,
the unchanged R59 digest and four workers. The public C0051 smoke must have passed
its boundary, source/model pins and exact runtime. Wall/CPU/memory fault evidence
must be complete with no surviving group members. Those are engineering receipts,
not a new statistical acceptance distribution.
This component does not compare the fault summary's recorded image ID or wrapper
provenance with the final runtime. The scoped adoption disposition must either
bind those tests to that runtime or explain why the identical tested launcher
and wrapper controls transfer; a pass Boolean alone does not establish that link.

The image storage reference is a `p35-runtime-storage-v1` object with exactly:
`schema`, `image_id`, `archive_sha256`, `archive_bytes`, `artifact_id`,
`artifact_sha256`, `artifact_member`, `locator`, `preservation_attestation`.
The actual uploaded artifact ID and ZIP digest, safe member path, inner gzip hash
and byte length, image ID and retrievable locator are all required. The referenced
`p35-preserved-runtime-attestation-v1` must bind the same archive/image/base and
the exact successful replay receipt. No invented storage assertion is supplied.
Before a production start, the launcher must fetch that artifact, verify both
layers, load those image bytes on the compatible OS/architecture and inspect the
resulting exact image ID and runtime. A fresh build from a tag or Dockerfile is
not the recorded binary image transfer.

### Actual readers and access

`p35-reader-roster-v1` has `schema`, `builder`, `reviewers`. There are exactly two
distinct designated reader identities; another version or subsidiary agent of
the same declared model/person counts as that same identity. At least one reader
differs from the builder. Each entry has exactly `reader_id`,
`identity: {kind, identity, version}`, `independence_basis`, `access_receipt`.

An access receipt uses `schema: p35-reader-access-v1`, matches the reader's
identity and ID, and records `context_mode: fresh_no_history`,
`tools_attached: []`, `provider_or_delivery_mechanism`,
`delivery_configuration_sha256`, `prior_exposure_disclosure`, and an
`operational_evidence` reference. Each of `repository_access`,
`browser_or_network_tools`, `ciphertext_features_scores_keys_access`,
`custody_seed_or_map_access`, and `known_letter_access` must be false. These are
actual operational assertions, not toggles that restrict an existing agent.
The provider/configuration and independently checked operational receipt must
establish that the fresh reader really receives only the fixed instructions,
roster and phase packet. A context with all tools attached and an instruction
not to look is insufficient. The earlier exposed drafting session must not be
described as a clean fresh reader.

## Commitment and sole-attempt claim

`check_custody(reader, ref, inputs_raw)` checks only a merged commitment and
prepared input bytes. The `p35-adopted-custody-commitment-v1` object has exactly
`schema`, `scope`, `null_seed_sha256`, `placement_seed_sha256`,
`private_custody_sha256`, `inputs_sha256`, `n`, `reveal_after`. Scope is
`P35_EXPLORATORY_ADOPTION`, count is 201, and the reveal rule is
`WHOLE_TEXT_AND_LAG_BLOCKS_MERGED`. No target ID, seed or map field is accepted.
The fixed public null seed hash and exact input bytes must match. The runner input
has only `menu` and `challenges`, with X000 through X200, each holding only its ID
and 97 A–Z ciphertext letters with equal multisets. Coincident duplicates remain.
This check does not prove the preparer used the canonical source or correct
Fisher–Yates vectors; that separately reviewed preparer/reveal checker is still
needed.

`claim_once(client, reader, readiness_ref, custody_ref, inputs_raw, job)` repeats
readiness and commitment checks and requires custody committed strictly after
readiness. It binds the actual first GitHub Actions run attempt, source commit,
readiness/core/input hashes, runtime image and checked main. It performs only
Git blob/tree/commit creation and a **create-reference** operation for the fixed
tag `p35-frozen-p33-exploratory-v1-attempt-1`. The tag is global to this scope, so a
renamed round is not a retry escape. An existing tag or a racing create stops.
There is no update, force, deletion or automatic retry operation. The detached
claim commit contains a hash-only `claim.json`; it is an audit tag, not a branch
to merge over the repository tree.

The `job` fields are currently supplied by the caller. This library does not
authenticate their run ID, attempt number or source SHA against GitHub Actions.
The future reviewed caller must derive those values from its actual Actions
environment and verify them against the live job/API before claiming; a manually
typed run identity is not an execution receipt.

The final create is the exclusion point for two racing launchers. Live main is
checked before the claim, immediately before reference creation and after its
verification. Any uncertain network result stops this invocation. Keep even an
unused or failed claim; do not rerun the worker or delete the claim to recover.
The returned receipt says `solver_started: false` and
`execution_chronology_proven: false`. Only future integration that writes this
receipt and then starts the sole bounded worker in the same reviewed control
flow can supply an actual prestart-to-start event. The library alone cannot.

The fixed-repository REST calls follow GitHub's official
[Git references API](https://docs.github.com/en/rest/git/refs) and
[Git commits API](https://docs.github.com/en/rest/git/commits). Read-only checking
can use public access; claim publication requires the existing workflow's
explicit `contents: write` capability. Tokens and response bodies are not logged.
The read-only CLI never calls `claim_once`.

## Production adapters still to implement and review

These are explicit implementation gaps, not additional scientific gates:

| Adapter | Exact required behavior and separation |
| --- | --- |
| Input/custody preparer | Call admission first; then open and hash the one canonical source, normalize only stripped A–Z 97 letters, use the frozen public null stream and one fresh secret placement seed, preserve all 200 shuffles/duplicates/vectors, atomically retain private custody outside checkout and solver/reviewer roots; emit only fixed input and hash-only commitment. No target operation is implemented here. |
| Production launch integration | Check live coordination/main, actual round guardrails, all source/budget/model/image bytes and OS/container boundary. Load retained image, stage exactly 22 files plus monitor/input/budget/model, keep writable output disjoint, and run the unchanged full P33 runner with four workers under the in-container exact aggregate monitor. Verify the merged commitment, publish and retain the create-only claim, then record actual start before the single invocation. Retain partial evidence and heartbeat, never retry. |
| Output verification/freeze | Consume the complete 201 features and untouched answers, verify every family's full witness and original classifier; independently recount saved O3 scores with the prospectively reviewed numerical rule; select exactly `cands.O3` without map/clues; enforce original per-case reported CPU and aggregate resources. Freeze all raw outputs, keys, primary witnesses, attempts and hashes before interpretation. W, if adopted, stays diagnostic and out of reader packets. |
| Reader packets and phase proof | Pin fixed instructions/roster; deliver only raw opaque primaries first. Verify the merged complete output freeze before delivery and merged initial judgments before lag disclosure. Bind every judgment to the same raw string and exact reader; account for all lag blocks including short final block and list literal respellings. No key, score, map, ciphertext or known-letter access. Record actual delivery/access evidence. |
| Custody reveal and evaluation | Require separately merged freeze → initial reviews → block reviews → later reveal, including absence of the reveal path earlier in history; reconstruct seed/placement/all vectors and source identity against the prior hashes before loading canonical known letters. Then evaluate only all 201 fixed primaries in a separate write-only output location, preserving saved-score `>=` ties and all 200 nulls. No success signal to an active search and no text/primer repair. |
| Phase resource accounting | Model preparation, if needed, remains 3,600 wall / 7,200 CPU / 8,192 MiB; solve is 7,200 / 21,600 / 12,288 with four workers; preparation, witness/recount and evaluation together remain 1,800 / 1,800 / 2,048 with at most two workers. Prospectively allocate and retain bounded receipts across phase invocations; do not give every invocation a new combined allowance. |

Pure reviewed primitives can be reused from `p35_pipeline` and `p35_reference`.
Do not patch their `SCOPE` or synthetic-input refusal to promote the old synthetic
CLI. New production phase code must have its own explicit contract and bounded
stand-in tests, then its source pins must be included in the reviewed manifest.
No subsequent adapter or final adoption is implied by this directory.

## Synthetic validation

Run from the repository root, choosing a fresh resource-log path:

```sh
python3 -B -I audit/run_bounded_agg.py \
  --manifest audit/p35/adoption_20261219/ENGINEERING_TEST_BUDGET.json \
  --log /tmp/p35-admission-unit-resources-FRESH.json -- \
  python3 -B -I audit/p35/adoption_20261219/test_admission.py
```

The 18 tests use a fixed public repeated-letter stand-in, an entirely artificial
22-file temporary tree, in-memory Git history and a fake GitHub service. They
exercise committed/current-main/source/QA/roster/runtime failures, restricted
access requirements, malformed/private custody, duplicate preservation, claim
races, existing claims, changed main, later-custody ordering, first-attempt-only
execution identity and report no-overwrite including a dangling symlink. A real
network call is disabled in the suite. Nothing is committed, uploaded, claimed,
prepared or executed against a target. These tests are engineering checks only.

The first local run exposed a misplaced assertion in a test method while adding
the CLI failure test; production source was not implicated. After fixing that
test placement, all 18 passed under the exact unchanged aggregate wrapper in
0.252 seconds wall and 0.206 seconds CPU, within the 60/60 seconds and 1,024 MiB
engineering ceiling. The two resource receipts are retained here so the failed
development check is not silently relabeled. Short-job sampled RSS is not a
measurement of the true peak. No Docker/model/target job ran in this validation.
