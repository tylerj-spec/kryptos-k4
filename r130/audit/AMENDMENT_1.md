# R130 Amendment 1: IN FORCE (approved by Tyler, 5 Dec 2026)

**Approval.** Tyler approved the recommended option ("Do your recommendation"). That is option A of
`r130/audit/AMENDMENT_1_PROPOSED.md`: a third found case in G4 and a rerun of the gate with a new seed. The proposal is
kept unchanged and is pinned by `r130/AMENDMENT_1.sha256`.

**Independent review.** The proposal offered independent review of this note before the rerun. It was not requested,
and none was done.

**The failed gate stays on record.** The failed gate (`r130/holdout/`, frozen ea0de98) and L218's NO-GO stay in the
history unchanged.

## 1. The rule
G4 counts a corrupted plant as found if any of these hold:
- **(a)** Its true vector survives exactly.
- **(b)** The pair (corrupted letter, true vector) survives at DROP. If the drop leaves the letter's line empty, that
  line is None.
- **(c)** The corrupted letter is the only published letter on its line, and some exact survivor equals the true vector
  on every other line.

**Scope.**
- The rule applies to both arms. Arm A has no line with a single published letter, so (c) cannot apply there.
- The new gate reports how many plants each case found.
- Nothing else in G0–G7 changes: the checks, the case counts, the thresholds and the power bars are as registered.

**Why the rule cannot hide a checker error.** Proposal §2 proves that, with (a)–(c), a correct checker always finds a
corrupted plant.

**Effect on K4 verdicts: none** (proposal §3). An EXCLUDED or EXCLUDED_EXACT verdict never depends on the DROP filter.

## 2. The rerun of the gate
- **The script, `r130/gate130_a1.py`.** It is a copy of `r130/gate130.py`. It differs only in:
  - the docstring;
  - the seed: 1300902, as stated in the proposal;
  - the list of source files whose hashes it records;
  - rule (c) and the per-case counts in G4;
  - an `amendment` field in its output.

  The exact difference is committed as `r130/audit/gate130_a1.diff`, and CI checks it.
- **Outputs.** The run writes these, then freezes them in `r130/holdout/A1/GATE_FROZEN.sha256`:
  - `r130/holdout/A1/GATE.json`;
  - `GATE_CONSOLE.log`;
  - `GATE_RESOURCE_LOG.json`.
- **Budget.** `r130/budgets/GATE_A1_BUDGET.json` is the same as the original gate's: 1,800 s wall, 3,600 s CPU,
  2,048 MiB. This adds a fourth job to the round, so the total in `r130/QA_MANIFEST.json` rises from 4,200 s wall and
  7,800 s CPU to 6,000 s and 11,400 s.
- **Order.** The new source and `r130/SOURCE_A1.sha256` are committed and pushed before the run.

## 3. Target and evaluation
**A change from the proposal.** The proposal said the target and the evaluation are unchanged. Their logic is
unchanged, but the frozen scripts read the original gate by a fixed path (`r130/holdout/GATE.json`) and refuse unless it
says GO. So two thin wrappers run them.

**`r130/run_target130_a1.py`** imports the frozen `r130/run_target130.py` and replaces only its prerequisites check. The
new check requires:
- the QA manifest says GO and points at the new gate;
- the pre-registration, protocol, source, new-source and amendment manifests all verify;
- the new gate is a complete GO, and its recorded source hashes match those manifests;
- its log is COMPLETE, and its freeze lists the gate, the log and those manifests;
- all of these are committed as on disk.

Everything else is the frozen code, run unchanged:
- the K4 cells, by both implementations;
- the 10,000 shuffles with seed 1300400;
- the reference re-check of the first 100;
- the output.

**`r130/evaluate130_a1.py`** imports the frozen `r130/evaluate130.py` and points its gate path at the new gate. The
verdict logic is the frozen code.

**Budgets** for the target (`TARGET_BUDGET.json`) and the evaluation (`EVAL_BUDGET.json`) are as registered. Timed on
random synthetic inputs, the target needs about 330 s of CPU, against 3,600 s.

## 4. Decision rules
- **New gate GO:** commit and push the freeze, then follow pre-registration §§4–5 as registered: run the target once,
  freeze it, then evaluate.
- **New gate NO-GO:** R130 ends at GATE NO-GO. There is no further amendment and no K4 run without Tyler.
- **Any implementation disagreement**, at the gate or on K4: stop condition 1.
- **Any survivor on K4:** stop condition 3. Report it for review and submit nothing.

The rule and the seed are those stated in the proposal before this approval. No threshold changes. The original gate's
random stream plays no part in the decision. Steps 1–2 read no K4 file.
