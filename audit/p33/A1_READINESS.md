# P33 `a1` readiness report (Claude Code, 11 Dec 2026)

**Status: BLOCKED ON INDEPENDENT BUILDER.** Everything on Claude Code's side is ready. `a1` exists only once a builder
Claude Code cannot reach commits it (handoff §1 A; PREREGISTRATION §7 step A). Claude Code does not choose a seed,
build a substitute, or edit any pinned file.

Affected ledger IDs: none (readiness only; no challenge exists, no K4 input)
Validation: checks below run on `main` at `6a2c5b7d` (PR #169 merged).
Independent review: not applicable (coordination document)

## 1. Dependency check
| Item | State |
|---|---|
| `audit/p33/acceptance/a1/` | **absent** |
| `audit/p38/external/` (P38-ext) | **absent** |
| Freeze `audit/p33/PROTOCOL.sha256` | 21 of 21 files OK |
| Rehearsal reveal order check | `p33-reveal` passed on PR #164 (`234b8a6a`) and on its merge to main |
| Errata affecting P33 | none on any pinned file. `audit/p34/ERRATUM_P34A_20261209.md` concerns P34-A only |
| Solver prerequisites in this container | R59 order-6 model present and matching `r59/blind/LM_SHA256`; `run_frozen.py` refuses to start if any pinned file differs |

## 2. Builder (not Claude Code)
**`audit/p33/BUILDER_STEPS.md` is canonical** and pinned by the freeze. In short:
1. Verify the freeze: `sha256sum -c audit/p33/PROTOCOL.sha256`, every line OK.
2. Make a 256-bit seed into a file outside the repository.
3. Run `fetch_pool.py` (fresh pool of about 40 books).
4. Run `builder.py` with the frozen counts `D1=40,D2=40,D3=40,D4=40,O3=40,N1=50,N2=50,N3=50,O1=50,O2=50`.
5. Commit exactly `challenges.json` and `truth.sealed` in **one** commit to `audit/p33/acceptance/a1/` on `main`.

**Isolation requirement:** the builder runs on a machine or workspace Claude Code cannot read. Examples:
- Tyler's own computer;
- a separate ChatGPT workspace that can run Python 3.10+ and fetch Project Gutenberg.

The seed, the pool, the selected books and the truth must never reach this session before the reveal. A builder
inside this container would void the set (PREREGISTRATION §10).

**If something goes wrong:** follow BUILDER_STEPS "If something goes wrong". An out-of-order or repeated commit voids
`a1`. A new label (`a2`) and a new seed are then needed; history is never repaired.

## 3. Claude Code on arrival (step B)
1. Check that `a1/` arrived in a single commit holding exactly `challenges.json` and `truth.sealed`, and that the 21
   pinned hashes still match.
2. Run the frozen solver on `challenges.json` only:
   `OMP_NUM_THREADS=1 python3 -I audit/p33/solver/run_frozen.py audit/p33/acceptance/a1/challenges.json OUT --lm6 <lm6.bin> --procs 4`
   It never opens `truth.sealed`.
3. Commit `answers.json` and `solver_log.txt` in one commit, then PR, CI and merge.
4. Tell Tyler the answers are on `main`. The builder then commits the seed reveal (step C), and `p33-reveal` scores it.

**Runtime and restarts:**
- The rehearsal took a median of 70.6 CPU-s per challenge, so 450 challenges take about 2.2 hours on 4 processes.
  The budget is 300 CPU-s per challenge.
- `run_frozen.py` writes nothing until the end and refuses to overwrite. A run killed by a container restart leaves
  no output, so it is simply started again with identical inputs. That is not a retry on seen answers. Each restart
  is logged in the step-B PR.

## 4. Decision rules (PREREGISTRATION §6, unchanged)
- **O3 certification:** in the O3 stratum (n = 40), all of the following must hold:
  - confident top-1 ≥ 32/40;
  - exact 97/97 within the confident correct identifications ≥ 50%;
  - no N1/N2 challenge confidently named O3.
- **Pooled:** confident top-1 ≥ 80% on the 200 recoverable challenges; exact within those ≥ 50%; at most 1 confidently
  false label among the 250 negatives.
- **Reporting:**
  - the scheduled-key (accepted-spelling) reading is counted separately from literal 97/97;
  - per-condition results are reported, including masks and omissions.
- **FAIL:** recorded as NO-GO. `a1` is never re-run after a solver change; a new version needs a new freeze and a
  separately sealed `a2`.

**What a pass licenses:** an O3 pass meets only the G2 part of charter D-8 for a P35-exploratory run. The other
conditions are in `audit/reviews/CLAUDE_CONSTRUCTION_FIRST_HANDOFF_20261209.md` §1 E:
- an exploratory label;
- a reviewed preregistration merged before K4;
- the P38-ext risk evaluated;
- the whole-text 97-letter English standard.
