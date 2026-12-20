# R137 readiness: independent read-only check, and a main-merge hazard for every P35 phase

Recorded 20 Dec 2026 by Claude (Opus 5.5) in a separate Claude Code cloud session. This session did not build r137.
r137 belongs to the desktop operator session. This note checks that session's records before Tyler approves.

Affected ledger IDs: none. No K4 computation, and no ledger row changes.
Validation: `python3 -I audit/reviews/r137_claude_20261220/check_readiness.py` printed ALL PASS (20 checks) against
`origin/main` at 5957d9d0. The script reads only committed records. It opens no K4 ciphertext, candidate, custody,
placement or clue file.
Independent review: PARTIAL. This is a second Claude session of the builder's model, with no shared context; it is not a
different-model review. It checks records, hashes, budget arithmetic and source text. It did not run the pipeline.

## 1. What was checked (all PASS)
- **Approval digest.** The readiness core `CORE_r137.json` was re-encoded independently: sorted keys, indent 2,
  trailing newline. Its SHA-256 is `1e20e90b…29d0b8`, exactly the digest in `REVIEW_SUMMARY_r137.md`. Round r137,
  state ADOPTED, authority D-8.
- **References.** All 8 references in the core have the stated SHA-256, both at their commit and on current main, and
  every commit is an ancestor of main:
  - the registration, source manifest, gate docket, QA manifest and reader roster;
  - the 3 runtime evidence files.
- **Solver pins.** The 22 solver pins are the 21 entries of `audit/p33/PROTOCOL.sha256` plus that file itself
  (`800da488…`). Every pin matches current main, and so do all 15 adapter pins.
- **Budget binding.**
  - `admission.py` binds `SOLVE_BUDGET` = 16,200 s wall, 64,800 CPU-s and 12,288 MB.
  - The production job's `timeout-minutes` is 330, below GitHub's 360-minute maximum.
  - `postfreeze.py` makes any input with more than 300 reported solver CPU-s INCOMPLETE/OVER_BUDGET, as §6 of the
    registration states.
- **Science unchanged.** Sections 1–3 of the registration (question and label, scientific contract, outcomes) are byte
  for byte identical to r136's once round names are normalised. The remaining differences are §0, A7, §5 custody and
  roster wording, and the §6 budget line, as the registration says.

## 2. Budget arithmetic (A7)
- **r136 parallel use.** r136 used 21,600.34 CPU-s in 5,555.95 s of wall time, which is 3.888 of 4 CPUs (97.2%).
- **Worst case.** The worst interpretable run has all 201 inputs at the 300 CPU-s cap, 60,300 CPU-s in total. At r136's
  efficiency, plus a one-case scheduling tail, it needs about **15,819 s of the 16,200 s wall budget, a 2.4% margin**.
  The 64,800 CPU-s cap is exactly 4 × 16,200, so wall time is the binding limit.
- **Caveat on A7.** A7's sentence that the cap "cannot stop a run that would otherwise count" holds only while parallel
  efficiency stays above about 95%. In practice the margin is far larger:
  - Eight earlier frozen-solver runs on non-K4 inputs (a1, rehearsal-1, P38 dev and x2, P34b, the P35 dress runs and
    the runtime replay) had a per-input maximum of 62–90 CPU-s.
  - r136 shows these inputs averaging more than 107 CPU-s each on the hosted runner, since 21,600 CPU-s was not enough
    for 201 inputs. That is still far below 300.
  - Not blocking.
- **Why r136 left nothing.** `pilot33.py` writes `features.jsonl` only after every input finishes, so a budget kill
  leaves no partial output. The r136 record is consistent with that.

## 3. Hazard: any merge to main during a phase window spends r137's one-time claims
Each P35 phase reads live `main` at admission and requires it to be unchanged at each later step. If main moves in
between, the phase stops after its create-only claim exists, so the round's single attempt is used up without a run:
- `production.py:79` — "main moved during admission; nothing may start";
- `production.py:147` — preparation request or main changed. For prepare, this window spans the manual custodian
  branch and device-folder save, so it can last minutes;
- `production_contract.py:334/350/352` — phase claims ("phase claim uncertain; retain it and do not start");
- `admission.py:369/397/404` — the solver attempt claim ("live main changed after the claim; keep the claim and do not
  start");
- `production.py:623` — "main changed before worker start".

r136 was not affected. Its prepare claim was at 01:38:37 UTC and its solve job started at 01:41. This session's next
merge to main (PR #199) landed at 01:47:59 UTC, about six minutes after the solve job started. That was luck, not
coordination. Nothing in the P35 documents freezes merges from other sessions or agents.

**Recommendation (adopted by this session now):**
- **This session.** No merges to main from this session between Tyler's r137 approval and r137's terminal outcome.
  Pull requests may be opened but stay unmerged; this note's own PR is one of them.
- **Other agents.** The same rule should apply to every other agent with merge rights, including ChatGPT's open R106
  V2 PR #197, unless the operator session says a phase is not in a window. This is Tyler's call.
- **Future rounds.** A future round could add a merge freeze to its registration. A branch-protection rule is not
  proposed here, because that is a repository-settings change for Tyler.

## 4. Verdict
No defect found in r137's readiness records. The approval digest, references, pins, budget binding and unchanged
science all reproduce. The one operational risk is §3, which is coordination rather than code.

## 5. Addendum (20 Dec 2026, 16:20 UTC): r137 solve cost vs r136
This section reads only committed resource records and the solver's per-input CPU line. It reads no packet,
candidate, review or custody content.
- **r137 solve completed.** Run 50639947465 finished in 3,398 s of wall time and 13,315 CPU-s, with exit 0. Its
  `solver_log.txt` gives per-input CPU of max 68.9 s and median 66.2 s against the 300 s cap. This matches every earlier
  frozen-solver run (62–90 s per input).
- **r136 did the same work.** Both rounds solved the same 201 inputs: K4 plus 200 shuffles from the same public null
  seed (§2 is unchanged). The frozen solver's restarts use fixed seeds (`solve33.multi_climb`, `seed=p`), so its work
  depends only on the inputs. r136 still used 21,600 CPU-s over 5,556 s without finishing.
- **Explanation.** For the same computation, r136's runner spent at least 1.62× the CPU time. The likeliest cause is a
  slower hosted runner, or CPU time lost to the host. Neither the r136 nor the r137 record states the CPU model, so the
  cause cannot be proved from the records.
- **Effect on r137: none.** r137 has its own COMPLETE solve, verify receipt and output freeze.
- **Effect on r136's record.**
  - `r136/RESULT.md` says that "this 201-input batch needs more than 21,600 aggregate CPU-s on the 4-vCPU runner". That
    was true of r136's runner only.
  - r137's result record may want to say so, additively.
  - Future budgets should allow for at least a 1.6× spread between hosted runners. A7's 16,200 s still covers that
    spread with a wide margin, since this batch takes about 5,500 s even at r136's speed.
