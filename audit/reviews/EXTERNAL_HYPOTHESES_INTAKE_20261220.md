# External K4 hypotheses received on 20 Dec 2026: intake and dispositions

Recorded 20 Dec 2026 by Claude (Opus 5.5).

Affected ledger IDs: none. No K4 computation was run, and no ledger row changes. This note cites L03, L218 and F4/P23.
Validation:
- Every disposition below is checked against committed records: `LEDGER.md` L03 and L218,
  `audit/reviews/F4_HISTORICAL_DEVICES_CATALOGUE_20261205.md`, `audit/ROLLING_QUEUE.md` P23, and
  `r130/data/SOURCES.md`.
- The period-residue arithmetic uses only the 0-based published positions 21–33 and 63–73, not their letters. At
  periods 27, 28 and 29 those 24 positions fall on 24 distinct residues, leaving 3, 4 and 5 key letters free and giving
  no consistency checks.
Independent review: NONE. Single-model desk note. It promotes nothing.

## Exposure log
- **Route.** Tyler pasted messages from another AI agent into this session. They summarised external K4 method claims:
  - a period-29 polyalphabetic "22 structural constraints" preprint (attributed to Grant, Figshare, May 2026);
  - a multi-key Vigenère "rotor turnover" preprint (Zenodo, Feb 2026);
  - a hill-climb preprint that rejects its own result as noise (Zenodo, Jan 2026);
  - an arXiv paper on a "double reading" of K2's ending.
- **What was seen.** No K4 plaintext was included or seen. The papers were not opened or searched for, as the charter
  forbids searching for K4 method or solution claims. Nothing below rests on their contents beyond the one-line
  summaries.
- **Status of these claims.** They are untrusted external claims. They may not generate, select or rank candidates.

## Dispositions
| Claim | What the repo already records | Disposition |
|---|---|---|
| **Period-29 polyalphabetic model, "derived from the anchors", with 22 constraints** | L03 lists periodic substitution in place (8 variants) as EXCL for m 1–26 and 30–52, and OPEN for m 27–29 because the anchors give no checks there. At m = 29 the 24 published positions occupy 24 distinct residues, so the anchors can neither support nor refute period 29. | Not evidence for period 29. Any test needs its own registration and planted controls. The 22 constraints may be used only after the freeze, as a reject check like G3a, never as search or ranking input. |
| **Proposed `p29_control_test.py` harness** | — | **Not run, because its result is fixed in advance.** It encrypts random English under random period-29 keys and then checks the solver's output against K4's own constraints. A correct solve of a synthetic control has no reason to satisfy K4-specific positions or linkages, so the harness reports "NOT OPERATIONAL" whatever the solver's quality. A valid control must plant each synthetic text's own constraint set, derived the same way, and then score recovery of the planted text. Its scorer path `p35.production_workflow:score_english` does not exist. |
| **Multi-key Vigenère with rotor-style turnover at double letters** | — | Hypothesis only. The delimiter positions can be chosen with the anchors in view, so "coherent English over 21–83" cannot be told apart from a fit to the anchors. A test needs a pre-registered stepping family, controls drawn from that family, and a freeze before G3a. |
| **"Jefferson wheel and M-138-A blocked only by missing alphabet tables"** | <ul><li>**M-94** (25 documented disks): EXCLUDED under its registered settings (R130, L218).</li><li>**Bazeries 1891** (20 disks): source resolved (P23). The unchanged cylinder cannot produce K4's ciphertext, because every disk omits W.</li><li>**M-138-A strips and wheels with unknown disks:** recorded in F4 as untestable at 97 letters, because free alphabets absorb the cribs.</li><li>**Jefferson's own disk set:** not sourced (`r130/data/SOURCES.md`).</li></ul> | Not blocked on compute or on a known table. A new cylinder or strip test first needs a source for a specific disk or strip set, and a reason to tie that set to Kryptos. |
| **K2 "double reading" tail** | P39 already holds the K2 error-channel correction | At most an extra post-solution check. It is not a search direction, and not a gate unless a registration adopts it. |
| **Hill-climb preprint rejecting its own 35-word result as noise** | — | A useful caution only. No action. |

## What stays unchanged
No K4 experiment is registered. Any new K4 run still needs:
- its own registration;
- planted controls;
- a readiness core approved by Tyler;
- the G3a reject check after the freeze.

## Addendum (about 17:10 UTC): second paste, a "handoff" plan for R138–R142
The handoff quoted a claimed K4 text. That exposure is logged in `audit/reviews/EXPOSURE_LOG_20261220.md`. Its family
table conflicts with the ledger in five places:
- **"Periodic Vigenère closed".** L03 leaves m 27–29 and 53–97 OPEN with no checks. P35/O3 is plaintext autokey, not
  periodic Vigenère.
- **"Autokey closed".** L17 (ciphertext autokey, free alphabet) is OPEN at lags 73–96. O3 is not excluded, since r137
  excludes nothing.
- **"Jefferson/M-138-A blocked only on alphabet tables".** See the table above:
  - M-94 is EXCLUDED;
  - the unchanged Bazeries cylinder cannot produce K4's ciphertext;
  - M-138-A and wheels with unknown disks are untestable;
  - Jefferson's own disks are unsourced.
- **"Running key OPEN".** This is partly right:
  - K1–K3 running keys are EXCL (L16, L19).
  - World Clock texts are covered by L37.
  - An unknown English running key is STAT only, not EXCL (L31).
  - A declared-corpus test would still need a historical reason for its corpus before registration.
- **Claim thresholds.** Its "≤ 60 bits" and "≥ 85 % word coverage" are not this project's standard. The project
  requires one derived method for all 97 letters, frozen evidence, the post-freeze G3a 24/24 check and independent
  reproduction.

Its R138 harness repeats the predetermined design noted above, so it is not run. Its R139–R141 harnesses are skeletons
(`NotImplementedError`), and the R139 cylinder encryptor does not model a cylinder. No item is registered.
