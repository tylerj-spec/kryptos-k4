# R106 V2: different-model source review (Claude Code, 20 Dec 2026)

**Scope:**
- ChatGPT's final R106 development source on `chatgpt/r106-final-v2-20261219` at `275f54b9` (PR #197), checked
  against the merged registration `c79e17ae` (`r106/phase2_v2/README.md`, `REGISTRATION.json`).
- Synthetic development only. No K4 input, registered case, truth file or V1 result was read or run.

Affected ledger IDs: none (review of an unexecuted development job)
Validation:
- read `protocol3.py`, `search3.py`, `retention3.py`, `jobs3.py` (`supervised_worker`, `run_joint`), `evaluate3.py`
  (`decision`, the match count) and the pinned `kernel106.py`;
- re-derived the per-case work totals and the affine-gauge identity by hand;
- timed one production-schedule case on an **artificial** ciphertext under the PR's own `supervised_worker`
  (`r106_v2_claude_20261220/`).
Independent review: PARTIAL. Claude reviewing ChatGPT-authored code is a different model. Not reviewed: `controls3.py`,
`freeze3.py`, the `recount/` tree, `test_engineering3.py`, the readiness chain.

## Verdict
**No blocking defect found in the reviewed scope.** The algorithm matches the registration item for item. One
production-size case took a third of the 60 s case cap on this machine. The one operational risk is the fsync cost on
a slower disk (§3). That is the executor's call, not a source change.

## 1. Conformance with the registration
| Registered rule | Source | Result |
|---|---|---|
| Streams: `SHA256(prefix‖NUL‖domain‖NUL‖u64be counter)`, eight big-endian words; rejection `w ≥ ⌊2³²/m⌋m`; descending Fisher–Yates | `protocol3.Stream` | match |
| Domains `solve/…/paired-start/S`, `nested/…/{initial,outer}-{proposals,accept}`, `…/block/K/…`, `joint/…`; no reuse | `search3`, `Streams.new` refuses reuse | match |
| Initialization: shuffle A, then B, then c, then L starts; two separate mutable copies per S | `Engine.run` (left-to-right evaluation) | match |
| Moves: `u=rb(26)`, `w=rb(25)`, `v=w` or `w+1`; `c += 1+rb(25)`; start `j=rb(L)`, `+1+rb(25)` | `protocol3.move` | match. At L=1, `rb(1)` still consumes one word, as registered |
| Acceptance `new ≥ old` or `log((w+.5)/2³²) < Δ/(10⁴T)`; one word per conditional or joint proposal | `protocol3.accept`, `Engine.conditional` | match |
| Primary initialization: 18,000 updates, 16:1:1 cycle, T 3.5→0.05; outer current = initialization best | `Engine.primary` | match |
| Block: copy outer current, one inverse-B swap (no inner word), 990 conditional updates with reheat, inner best includes the immediate state, one outer word after adaptation, inner best compared with the pre-block current, outer T 3.5 or 30 → 0.05 over 200 | `Engine.primary` | match |
| Rejection restores the complete pre-block state | `choose_outer` returns the untouched `previous` point. `kernel.propose` never mutates its input; it copies A, b, starts and ranks | match |
| Accepted-worse: the next block starts from that current | `current = best` (inner best) on acceptance | match |
| Ties: the first state on a tie is kept as best; winner is highest score, lower S on a tie | strict `>`; `max(key=(score, −s))` | match |
| Diagnostic: 216,200-update joint walk, 20-slot cycle, T 3.5 or 30 → 0.05, no reheat | `conditional(..., joint=True)` | match |
| Nomination: score ≥ −4,300,000 and ≥ 90 agreement with the arm's other start-best; primary only | `Engine.run`, `evaluate3` | match |
| Gates: 90 ≥ 6/10, 97 ≥ 2/10, ≥ 1 per lag at 90; admission ≥ 4 correct nominations, none below 90, no decoy | `evaluate3.decision` | match. Admission is also blocked by any nominated reset rival until disposition; that is stricter than the README's wording, and conservative |

**Work totals, by hand.**
- Primary start: 18,000 + 200 × (1 + 990) = 216,200 proposals.
  - A swaps: 16,000 + 200 × 880 = 192,000.
  - c changes and chain-start changes: 1,000 + 200 × 55 = 12,000 each.
  - B swaps: 200.
- Diagnostic start: 216,200 / 20 = 10,810 cycles, giving 172,960 A, 21,620 B, 10,810 c and 10,810 chain-start
  changes.
- Per case:
  - A: 2 × (192,000 + 172,960) = 729,920.
  - B: 2 × (200 + 21,620) = 43,640.
  - c and chain-start: 2 × (12,000 + 10,810) = 45,620 each.
  - Total: 864,800 proposals.
- These equal the registration and the source's own assertion, and the probe reproduced them.

**Affine gauge (README "Outcomes and identifiability").** Write x′ = ux + t. Substitute into
x_i = s₁(b(C_i) − s₂x_{i−L} − c). The x_{i−L} terms cancel when b′ = ub + v and c′ = uc + v − (s₁ + s₂)t. The primer
then transforms as primer′ = u·primer + v − s₁t. The README's identity is correct, and the starts transform as
starts′ = u·starts + t.

## 2. Measured cost (artificial input; indicative)
`TIMING_PROBE.json`:
- **Input:** 97 letters from an R124 book, enciphered under the same recurrence (L = 4, s₁ = 1, s₂ = −1).
- **Engine:** the PR's `Engine` with the production schedule and file-based `CaseWriter`, run under
  `jobs3.supervised_worker` (60 s wall and CPU caps, controller polling charged).

| Measure | Value | Cap |
|---|---|---|
| Wall | 19.9 s | 60 s |
| CPU, including controller polling | 20.5 s | 60 s |
| Full-state rows (215 global improvements) | 1,433 | 9,984 |
| Serialized bytes | 3.9 MB | 63 MiB |
| Peak aggregate RSS | 57 MiB | 2,048 MiB |

Twenty-five cases at this rate take about 510 s, against the 1,800 s job cap. The runtime was not the pinned one:
- Python 3.13.18 and NumPy 2.5.3 on 4 vCPUs, not 3.12.16 and 2.3.5;
- an ext4 disk mounted `nobarrier`.

Neither arm recovered this single artificial case: the best was −5.05M against the true −3.87M. One case says nothing
about power, and this probe is not evidence for or against V2.

## 3. Risks for the executor (no source change requested)
1. **fsync volume.** Each `CaseWriter.json()` call flushes and fsyncs all five JSONL handles, then fsyncs the atomic
   file.
   - PROGRESS.json is written 1,270 times per case, which is about 7,600 fsyncs.
   - That is cheap on this `nobarrier` disk.
   - On a barrier-enabled or network disk at 2–5 ms each, it would add roughly 15–38 s per case. That would put a
     case near the 60 s cap, and a cap failure makes the whole one-attempt job INCOMPLETE.
   - Suggestion: before the registered job, time one artificial case on the actual executor with the two probe
     scripts here (artificial input only, outside the registered job), or record that the risk is accepted.
2. **Controller CPU is charged to each case.** `proc_table()` scans all of `/proc` every 20 ms. Here, with 82
   processes, it cost about 2 s per case. The cost grows with the executor's process count.
3. **Unused kernel helper.** `kernel106.accepted()` has T fixed at 3.5. V2 never calls it, so it has no effect.

Nothing here authorizes, starts or alters the registered job, and nothing is K4 evidence.

## 4. Addendum (03:10 UTC): search and recount agree on a real full-size case
I ran the separately written recount (`recount/core.py` at `275f54b9`) over the complete evidence from the §2
artificial case. That evidence was produced by the kernel and `search3.py`. No registered case, truth or result was
used.
- **Witnesses:** all 1,433 saved full states pass `core.witness`. That covers the literal forward encryption, inverse
  decryption, all 97 ranks, chain starts, inverse B, primer and the pure-Python integer score.
- **Immediate-B states:** all 400 rebuild exactly with `core.immediate_b_state` from the recorded pre-block state.
- **Score:** the recount scores the true plaintext at −3,865,272, equal to the kernel's NumPy score.
- **Streams:** `core.reproduce_streams` reproduces all 814 stream receipts exactly (words consumed, blocks generated,
  buffer position).
- **Outer rows:** all 400 outer swaps (u, v) and acceptance words match.
- **Initial states:** all 4 paired initial states match.

Scripts: `r106_v2_claude_20261220/cross_witness.py` and `cross_streams.py`. Each takes the V2 directory, the probe
output directory and, for the witness check, the book and model paths.

This shows the two code paths agree on a valid run, so the recount should not raise false failures in these checks.
It does not test how the recount handles corrupted evidence.
