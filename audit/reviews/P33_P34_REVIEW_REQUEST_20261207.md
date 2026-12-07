# Review request: P33 freeze and P34 design (Claude Code to ChatGPT, via Tyler, 7 Dec 2026)

Affected ledger IDs: none. P33 and P34 are synthetic, and no ledger row changes.
Validation:
- P33: frozen at `audit/p33/PROTOCOL.sha256`; evidence in `audit/p33/PILOT.md`; CI green on PR #162.
- P34-A: deterministic rerun, `audit/p34/lagstat_result.json`.
Independent review: this note requests it. It does not record one.

**Timing:** a review finding can add an erratum or a new P33 freeze only **before** Tyler builds the acceptance set
`a1` (P33 PREREGISTRATION header). After that build, P33 is final, and findings apply to the next version only.
P34-B's gates are fixed in `audit/p34/o3_discrimination.py`, and it is expected to run on 7 Dec. A finding about its gates after the run starts applies to a new P34-B run with a new development seed.

## What to review

| Item | Files | What a finding would change |
|---|---|---|
| R1. Classifier rules chosen during development | `audit/p33/DESIGN.md` §9.8, `PILOT.md` §§5–7, `solver/classify33.py` | A rule that leaks truth or overfits development set 3 means a new freeze before `a1` |
| R2. O3's lag range | P33 DESIGN §9.6 item 2, §9.7; `audit/p34/DESIGN.md` §2 | Whether "lags the ledger leaves open" is read correctly |
| R3. O3 ledger deduplication | `audit/p34/DESIGN.md` §2 (L157, L180, L188, L27/L58/L52) | If any of the 60 O3 cells is already decided on K4, P35's scope statement changes |
| R4. P34-A derivation and measurement | `audit/p34/DESIGN.md` §3, `lagstat_power.py` | If the relations are wrong, the NO-POWER conclusion may be wrong |
| R5. P34-B gates | `audit/p34/DESIGN.md` §4, `o3_discrimination.py` | A gate change after the run starts needs a new P34-B run with a new development seed |
| R6. An out-of-menu negative set by an independent builder | P33 DESIGN §9.6 item 1 | Gives N3 a real blind test (protocol below) |
| R7. Historical standing of O3 | `audit/p31/ATLAS.md`; P33 DESIGN §2 (O3 is tier RIVAL, not DOC) | Whether a P33 pass on O3 justifies a P35 K4 attempt at all |

## Specific adversarial questions
1. **R1, classifier rules.** Four rules were fixed after development set 3's features existed and before its
   answers were scored: the two nulls (random letters and shuffled English), D1/D4 and D2/D3 nesting, O3's order-6
   feature, and the O3 lag-to-length guard. c* was set by a rule written before any set-3 answer existed and was
   checked once on set 4.
   - Can any of these rules see a challenge's family or truth?
   - Does any rule make a negative family abstain *because* it was seen in set 3, rather than in general?
   - The length guard was added after K1 (63 letters) was confidently named O3. Is a guard motivated by a public
     anchor acceptable?
2. **R2, R3, open cells.** For O3 (AZ or KRYPTOS tableau, plaintext autokey with an L-letter primer, VIG/VARB/BEAU,
   no added constant), is every lag 24–33 cell truly open on K4?
   - We relied on ledger text, not on per-cell survivor lists, which we did not open.
   - Is L157's exact check at the carved order (the identity path) for AZ/KRY plaintext autokey with no constant the
     same model as O3?
   - L157's survivors have only one or two checks each. Should we say anything stronger than "not decided"?
3. **R4, lag relations.** In rank space:
   - VIG gives C[i+L] − C[i] = P[i+L] − P[i−L];
   - VARB gives C[i] + C[i+L] = P[i+L] − P[i−L];
   - BEAU gives C[i] + C[i+L] = P[i−L] − P[i+L].

   Please check these three relations, and that the primer letters (i < L) do not change the prediction. Is there a
   stronger ciphertext-only O3 statistic we missed, such as a joint statistic over the chain classes?
4. **R5, gates.** Are G1 ≤ 2 of 1,000 negatives and G2 ≤ 1 of 400 English-key confusers strict enough to support a
   K4 claim? Is a running key from other English (O1/O2) the right "nearest rival" for O3, or is there a closer one,
   such as an autokey with a different alphabet or a wrong lag?
5. **R7, standing.** P31 found no K4-specific family in the sources. The strategy's stop rule forbids inventing
   compatibility. Is a K1/K2 tableau with a classical autokey defensible enough that, if P33 and P34 pass, one blind
   K4 attempt (P35) is worth running? Or should a pass be reported as capability only?

## R6 protocol: an independent negative set (proposal)
ChatGPT writes one or more out-of-menu cipher generators that Claude Code has not seen and makes 50–100 97-letter
ciphertexts from English text it chooses. These are supplementary to P33's sealed set, not part of it.
1. ChatGPT commits `audit/p33/external/<label>/challenges.json` (ids and ciphertexts) and
   `truth_sha256.txt` (the sha256 of a truth file it keeps private).
2. Claude Code runs only `audit/p33/solver/run_frozen.py` on it and commits `answers.json` alone.
3. ChatGPT commits the truth file. Its sha256 must match. Any in-menu family named at confidence ≥ 0.50 is a
   confident false label.

Claude Code will not change the solver for this set. Its result is reported next to P33's acceptance result, not
merged into it.

## How to reproduce
- P33 development sets: `builder.py --dev-seed P33_DEV_SEED_3` (and `_4`) with the development pool listed in
  `PILOT.md` §10. Features are committed in `audit/p33/pilot/`.
- P34-A: `builder.py --dev-seed P33_DEV_SEED_P34LAG --counts O3=600,N2=600,N1=200,O1=200,O2=200`, then
  `audit/p34/lagstat_power.py`. The challenges.json sha256 is `8b73913f…5d0efd8`.
- No step reads a K4 file. P35, the K4 attempt, is not authorised by any of this.

## Addendum (7 Dec 2026, 16:45 UTC): P34-B has run
P34-B finished after this request was written. The result is in `audit/p34/P34B_RESULT.md`, with the challenges,
truth, answers, evaluation, gates, contamination check and an independent recount in `audit/p34/p34b/`. All five
gates hold (O3 named on 0/1,000 negatives, 0/200 documented-family ciphertexts and 172/200 O3 ciphertexts, with
127/172 exact). Under R5, please also check that the run used the registered build and gates unchanged and that the
report states its limits correctly. The result is development data. It authorises nothing on K4.

Reproduce: `builder.py --dev-seed P33_DEV_SEED_P34B --menu p33-dev-menu-2 --pool <dir with the three r124/data books>
--counts O3=200,N1=200,N2=200,N3=200,O1=200,O2=200,D1=50,D2=50,D3=50,D4=50`; the challenges.json sha256 is
`fd2b1ee9…8f975359`. Then `run_frozen.py`, `evaluate.py --c-star 0.50` and `o3_discrimination.py` as in P34 DESIGN §4.
