# Current K4 research status — 19 December 2026

**No verified K4 plaintext solution. The independent P33 acceptance has passed; P38 exposed a specific false-positive mechanism. Two bounded S105 audit runs are in progress in the connected Linux workspace. P35 is a draft awaiting implementation and independent review.**

The last actual K4 recovery attempt remains R127: the primary chosen before evaluation matched **5/24** known positions. R129 made that match-count result **INCONCLUSIVE**, and the owner closed that lead on 5 December. It has not been reopened. These synthetic results do not increase the number of recovered K4 letters. The full historical scorecard is [audit/PLAINTEXT_PROGRESS.md](audit/PLAINTEXT_PROGRESS.md).

## Current evidence and work

| Work | Verified state | Next action |
| --- | --- | --- |
| P33 a1 independent acceptance | Answers #174 and reveal #177 merged. Original pooled and family gates met; O3 33/40 identified, 23/40 literal exact, 24/33 registered exact among correct identifications. Zero flagged contamination cases; all retained witnesses valid | Use only within the tested scope; no tuning on this set |
| P38 x2 independent rivals | 2/50 confidently false O3 readings, both reset-feedback controls; 48 abstentions, zero equivalent readings. Correct prefixes followed by incorrect endings | Apply the independently reviewed whole-97-letter, every-block, no-repair standard; confidence alone is insufficient |
| R105 supplemental fresh-text audit | Registered and merged #176. One 80-case workspace run started 19 Dec at 16:05:46 UTC (10:05:46 Central); 1,800 wall/CPU seconds, 2,048 MiB, zero retries | Freeze complete answers before truth reveal; evaluate original recovery/separation bars and all 97-position witnesses |
| Original R105 replay | Separate workspace replay started 16:09:49 UTC (10:09:49 Central), original code/model/Carter inputs and time guard, same 1,800-second/2,048-MiB cap | Compare substantive results with original 42/50 GO; preserve any discrepancy |
| R106 joint development | Entry decision pending both R105 audit results and a scoped independent disposition | If narrow R105 GO is verified, separately preregister bounded synthetic development only; no K4 |
| P35 exploratory O3 | Concrete draft prepared; no target computation | Claude reviews/adopts/implements; ChatGPT reviews implementation and gates before any target admission |
| P39 historical operations | K1/K2 worksheet reproductions and CP procedure reviewed; no distinct new K4 construction established | Preserve qualified error-channel evidence; no unsupported cipher sweep |
| Historical batch B / R114 / S123 | Substantive mathematical progress and limitations recorded; no blanket audit closure | Finish scoped closeouts; broader dependent K4 use remains blocked |

Run-start states above are timestamped observations, not perpetual liveness claims. See the recorded run receipts and final resource/results files:
- [Supplemental panel receipt](audit/reviews/batch_b_chatgpt_20261219/LIVE_RUN_RECEIPT.json)
- [Original replay evidence](audit/reviews/r105_original_replay_20261219/)
- [Rolling queue](audit/ROLLING_QUEUE.md)

Workspace processes do not appear as active GitHub Actions. This session has a connected Linux executor; it has not verified a connection to the owner's personal machine or an unlimited persistent worker.

## What the independent review changed

The [19 December acceptance and continuation report](audit/reviews/CONTINUATION_AND_ACCEPTANCE_20261219.md) links the complete evidence.

- P33's original gates pass: 174/200 correct confident family labels, 150/200 literal exact texts, 157/174 registered exact readings within correct-family identifications, and 0/250 false negative-set labels.
- O3 exact recovery is zero in the small strong-respelling and omission groups. The test does not cover arbitrary random primers, alphabets, lags or masks.
- All 177 retained a1/x2 witnesses re-encrypt correctly. The two wrong x2 texts show why this does not establish true plaintext.
- P33's complete optimizer is heuristic despite exact conditional DP subproblems. A successful CI exit is distinct from a scientific gate pass.
- R102–R105 mathematics were independently checked. R103's unrelated-passage result is not a proof of unique English plaintext; explicit complete English counterexamples are retained.
- K1/K2 worksheet observations qualify a prior inference about where a spelling error entered the production process. They do not reveal a new K4 method.

## Next target milestone

The [P35 draft](audit/p35/DRAFT_PREREGISTRATION_20261219.md) specifies one fixed O3 primary, 200 identical-search nulls, frozen v2, exact keys and 97-position witnesses, whole-text review and a separate post-freeze known-letter check. It is explicitly exploratory because of the family/lag-selection history.

The draft still needs actual adapters, immutable runtime/source/QA pins, synthetic engineering checks and different-model review. **Do not run K4 from a draft or rename an acceptance pass as a solved cipher.** D-8 already supplies owner authorization once the actual validity gates hold. No new per-run owner sign-off is required.

The raw K4 plaintext must be coherent over all 97 letters under one derived method/key, agree with all published positions only in the separate post-freeze check, and be independently reproduced. Keep all existing guardrails and original frozen evidence unchanged. No external submission is made.

Older status snapshots remain available in Git history; this file replaces their obsolete active-work descriptions.
