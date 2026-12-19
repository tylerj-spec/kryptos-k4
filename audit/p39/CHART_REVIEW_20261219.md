# P39-B chart review and construction decision — 19 December 2026

Affected ledger IDs: none. This is a source and strategy review, not a K4 computation or exclusion.
Validation: directly inspected the two K1/K2 mirror images listed below; SHA-256 recorded; independently checked the five relevant tableau cells with `review_20261219/verify_chart_cells.py`.
Independent review: PARTIAL (ChatGPT review of Claude's P31/P32/P39 interpretation). The original NYT PDF was not authenticated, and no whole-image diplomatic transcription or historical-artifact authentication is claimed.

## Finding

The available worksheet reproductions support a conventional repeated-key tableau workflow in 31-cell rows. They do not establish a new K4 construction. They do make a useful source correction: the K2 ciphertext algebra alone does **not** prove that the spelling irregularity originated in the plaintext before encryption. The visible K2 worksheet has an ordinary O in UNDERGROUND and appears to have its correct ciphertext E beneath it, whereas the carved ciphertext has R at that location. Preserve this distinction in future error models.

All observations here concern K1/K2. No K4 candidate was generated, selected, scored or changed; no private acceptance truth was read. No archive-sale image, Smithsonian answer document or claimed K4 plaintext was opened.

## Acquisition and provenance

The original publication is [The New York Times, Original Decoding Charts for Kryptos, 20 November 2010](https://www.nytimes.com/2010/11/21/us/21codecharts.html). The historically linked PDF is `https://graphics8.nytimes.com/packages/pdf/national/20101121codeweb.pdf`. The original page was unavailable through the web tools and the PDF returned HTTP 403 to a normal HTTPS request. Retrieval stopped; no access control or TLS setting was changed.

The public [Kryptools worksheet page](https://kryptools.com.about.ag/Sheets/sheets.htm) identifies separate K1/K2 images as crops from that 2010 PDF. Only those two images were downloaded and inspected:

| Item | URL | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| K1 image | https://kryptools.com.about.ag/Sheets/K1FromPdf.jpg | 206003 | `7badb03cd17ba730bff5a108ae55764b40b84d2b24c9f57e365f81f52af98f8c` |
| K2 image | https://kryptools.com.about.ag/Sheets/K2FromPdf.jpg | 453030 | `5120a2a131b96704d01e8ab94cfee9febd9e4bd638efad8fbf82a6962a00c0c2` |

**Evidence tier:** direct visual observations of a public reproduction; the attribution to the NYT original and unchanged fidelity of the reproduction are not independently authenticated. A hash identifies the bytes inspected; it does not authenticate their historical origin. The photographs are not copied into this repository. The nearby K4 image was not opened. Search results encountered the already-public 2010 clue in page snippets; it played no role in these K1/K2 observations or proposed work.

## What is visible, and what follows

1. **K1 uses plaintext/key/ciphertext triplets.** The first plaintext row ends with ABSEN, the second continues CE... and ends ...ILLUSIO, and the final N wraps to a third row. Each of the first two plaintext rows contains 31 letters. The key continues across the row boundary. This is a layout, not evidence that the keyword resets or advances by a new rule on each row.
2. **The K1 offending cell supports the key-slip reading.** The worksheet shows L in the first L of ILLUSION, C below it in the key, and K beneath that. The heading also spells the keyword PALIMPCEST. With the KRYPTOS alphabet, L+C and Q+S both give K, while L+S gives W. This directly supports the worksheet-level observation behind P31 W2. It does not establish whether the irregularity was deliberate, accidental or reproduced on a later worksheet.
3. **The K2 excerpt covers the rows marked 3 through 8.** It shows plaintext, repeated ABSCISSA key and ciphertext. Question marks occupy visible cells and are carried through. The surviving excerpt does not include the later LAYERTWO carving-omission location, so it cannot independently authenticate that specific deletion.
4. **K2 row marked 6, column 22 merits correction to P31's inference.** The plaintext reads O in UNDERGROUND, the key is S, and the bottom symbol appears E. Direct tableau arithmetic gives O+S=E and U+S=R. The carved R is consistent with several error channels, including a change in a later ciphertext-copy step. It does not uniquely locate the error in the pre-encryption plaintext.

`audit/p31/ATLAS.md` W4 says that K2's misspelling was in the text that was enciphered. Its executable witness proves the algebraic U/S/R relation, **not that historical production-stage inference**. Treat the historical inference as unsupported, with the mirror image supplying evidence in the other direction. The original P31 files remain unchanged. This is an additive qualification, not a withdrawal of their mathematical witness.

## Novelty and falsifier decision

P39-B asked whether the chart would reveal a non-periodic position-keyed schedule. The visible rows do not show one. They show the documented repeated-key chart operation already in P31 O2/O3 and P32 `Tableau + Periodic`. A 31-cell page width by itself supplies no new key schedule, no evidence for an autokey, and no independently justified additional search parameter.

**Decision: no new source-backed construction from the inspected excerpt.** The primary-source authentication component remains partial. P39-A likewise supplies a documented mixed-alphabet periodic operation, not a second independent key stream or a new feedback family (`CHATGPT_CONSTRUCTION_EXECUTION_20261216.md`). These two cards should not be converted into broad K4 searches.

The interpretation of P31/P32's novelty tables also needs care: finding a previously tested equivalent family does not mean every alphabet, key, layer order or error channel in that family is excluded. Preserve the stated finite scopes. Their legitimate conclusion is that no newly justified distinct construction has emerged from these sources.

## Bounded next work alongside Claude

The current critical path is already concrete; continuous execution should consume that queue and stop at its gates.

| Work | Owner split | Deliverable and stop |
| --- | --- | --- |
| Finish P33 a1/P38 x2 | Custodian reveals only after merged answers; scorer uses frozen source; different-model reviewer assesses implications | Original gates and per-mask literal/exact recovery; full wrong-label examples; no retrospective P38 pass threshold |
| Substantive R102–R105 audit | ChatGPT reviews Claude's mathematics and source; Claude handles independently requested reproduction | Re-derive equations, test boundary cases and independent fresh-text recovery, verify complete witnesses; close scoped findings or leave explicit blockers |
| P35 exploratory registration | Claude may author after eligibility; ChatGPT reviews before target access | One fixed primary, full key/primer and 97-symbol witness, same-search nulls, predeclared whole-text criteria and scope provenance; no K4 until all existing gates hold |
| Error-channel diagnostic | Separate future synthetic-only registration if pursued | Distinguish plaintext respelling, lookup-key slip, ciphertext substitution, omission and state-update slip; use development text first, then fresh sealed acceptance; do not retune a1 or x2 |

The last row is an evidence-motivated capability gap, **not evidence of K4's mechanism**. Before starting it, write a bounded decision-value/cost comparison: can identifying the error channel materially improve exact full-text recovery or distinguish rival methods? If not, stop. Existing P34 omission and mask failures do not justify unbounded new search.

For two concurrent builders, a run receipt should make the active state visible without inferring it from Git commits: work ID, owner, immutable source/input hashes, gate, execution environment, job/PID, start time, most recent checkpoint, consumed/maximum CPU, and next stop condition. Claim a registered work item before starting and check for an existing run. Each worker should run one bounded job from the approved queue, publish its receipt/output, and stop on a failure or exhausted queue. Do not make an agent's next arbitrary hypothesis an automatic new job.

`CURRENT_STATUS.md` was still headed 28 November and R111 1/24 in the inspected main commit `f061088a9d33f63fbe71d010b124ca02aa5db2b4`; `audit/PLAINTEXT_PROGRESS.md` correctly reported the later R127 5/24 result and closed/inconclusive R127–R129 line. Refreshing the current status and queue is necessary coordination, not a scientific result. Local processes do not appear as active GitHub Actions unless an actual Actions runner is involved; label the environment honestly.

This review nominates no K4 plaintext. Increasing synthetic exact recovery and understanding false confident readings are the useful measures before the next admissible target test; accumulating partial matches from incompatible target outputs is not progress toward a single solution.
