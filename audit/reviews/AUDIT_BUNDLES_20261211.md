# Audit bundles for a different-model or human reviewer (Claude Code, 11 Dec 2026)

**Purpose:** handoff §1 C. Four packages, each with:
- what is claimed;
- where the frozen evidence is;
- how to rebuild it;
- the questions a substantive review must answer.

**Status of every item: NOT VERIFIED.** The only exceptions are the partial reviews already on record, marked
PARTIAL in the status table. Claude Code prepared this index. It reviews nothing and promotes nothing (G4).

Affected ledger IDs: none (coordination)
Validation: every cited path checked to exist at 83e5a7be; every figure quoted against its record (REHEARSAL.md,
P34B_RESULT.md, the 7 Dec pre-acceptance review, L188, `classify33.py`); CLI arguments checked against each script's
argparse; §3.4 toy ciphertexts produced by the frozen `audit/p32/grammar.py`, AZ/VIG also by hand. No K4 input.
Independent review: requested; none yet for bundles 1–3 beyond the PARTIAL items named

## 0. What counts
- **Who may review:**
  - VERIFIED needs a different model or a person who **re-derives** the mathematics or **re-runs** the code from
    source and the frozen inputs.
  - Recounting builder-written JSON is PARTIAL (G4).
  - Same-model agents count as NONE.
- **How to report:** record disagreements as findings with their consequence. Do not quietly repair them.
- **Out of scope:** no reviewer step needs K4 ciphertext, except where a bundle says so explicitly (bundle 4, crib
  assisted). Survivor or excluded-lag lists from crib-assisted rounds must never be fed to a blind generator.

## Bundle 1: batch B, R102–R105 / S105 (gates R106; R111 provisional)
- **Packets:**
  - `audit/reviews/AUDIT_READINESS_20261127.md` (claims and "check first" per round, known independence gaps);
  - `audit/reviews/BATCH_WORK_ORDER_R102_R107.md` (hypothesis S3b and ledger reconciliation);
  - each round's `rNNN/PREREGISTRATION.md` and `rNNN/RESULT.md`.
- **Partial review so far:** `audit/reviews/R108_R111_CHATGPT_QUALITY_REVIEW_20261127.md` (PARTIAL; does not verify
  R105's GO).
- **Known gaps:**
  - R105 and R111 used one source text with no enforced split;
  - quadgram provenance is unknown;
  - re-encryption was checked from position L only.
  - The validation plan is `audit/reviews/SOLVER_VALIDATION_PLAN_20261127.md` (P7).
- **Questions:**
  1. Re-derive the S3b equation builder (`r102/s3b102.py rows`) independently. R109 relies on the same code.
  2. Is R103's null (unrelated passages) adequate for its identifiability claim?
  3. Check R104's reductions (E2).
  4. For R105:
     - is the gauge (G1a) right?
     - how was the stage-1 table built?
     - what is the development history?
     - rerun its 50-message gate on independent text, with complete witnesses from position 0 (the original checks
       started at position L).

## Bundle 2: the S123 chain, R120–R129 (C4–C6)
- **Packets:**
  - `audit/reviews/R120_R129_CHATGPT_SCOPED_AUDIT_20261202.md` (scoped recount, PARTIAL);
  - `audit/reviews/R120_R129_AUDIT_CLOSEOUT_20261205.md` (open substantive items, R129 erratum, witness rule);
  - `audit/reviews/PROCEDURE_AMENDMENT_1_WITNESSES_20261205.md`.
- **Fixed facts:**
  - The R127–R129 plaintext lead is closed (5/24 is chance level).
  - R124, R127 and R129 kept plaintexts and scores but **no keys**, so their witnesses cannot be re-encrypted from
    the artifacts.
- **Questions:**
  1. Algorithms and scoring of S123 (spelling-aware LM, two-table portfolio).
  2. Corpus provenance and independence of the R124 books.
  3. The gate redesigns between R125, R126 and R127: chronology, and what each saw.
  4. R128's equations.
  5. R129's shuffle and seed reproduction.

## Bundle 3: the P33 / P34 / P37 / P38 chain (new packet)
### 3.1 Claims
**Prior partial review:** `audit/reviews/P33_P34_CHATGPT_PREACCEPTANCE_REVIEW_20261207.md`. It covered specification,
source and logic, and re-derived the P34-A equations. It did not replay the solver. Its two P35 blockers still stand:
- no sourced construction;
- crib-conditioned scope.

| Item | Claim (development data unless stated) | Record |
|---|---|---|
| P33 freeze | Solver `p33-solver-v2`, classifier c* 0.50, menu `p33-dev-menu-2`; 21 files pinned | `audit/p33/PREREGISTRATION.md`, `PROTOCOL.sha256`, `FROZEN.json`, `solver/CAL.json` |
| P33 rehearsal-1 | 450-challenge seed-reveal end to end. Pooled confident top-1 178/200, exact within 160/178; O3 36/40; 0/250 negatives confidently false. Claude Code held the seed | `audit/p33/rehearsal/REHEARSAL.md`, `audit/p33/acceptance/rehearsal-1/` |
| P34-A | Ciphertext-only lag and IC statistics have no power for O3 at 97 letters. Erratum: only 97−2L feedback pairs carry the prediction; even with the cell known, detection is 27–37% | `audit/p34/DESIGN.md`, `lagstat_result.json`, `ERRATUM_P34A_20261209.md`, `p34a2/` |
| P34-B | GO: O3 named 172/200 (127/172 exact by the registered spelling convention, 119 literal); 0/1,000 negatives and confusers and 0/200 documented-family ciphertexts named O3 | `audit/p34/P34B_RESULT.md`, `p34b/` |
| P37 | O3 provenance: family and lags 24–33 crib-conditioned; alphabets, modes and primer clean. Clue-free lag scope at 97 letters is 1–34 | `audit/p37/DESIGN.md`, `STEP1_RESULT.md`, `lagscope.json`, `step1.json` |
| P38-dev | 1/240 confident false O3 on near-O3 rivals (R0073, constant-shift autokey, 52/97 letters, right in alternating lag-blocks) | `audit/p38/RESULT_DEV.md`, `dev/` |

### 3.2 Inputs to obtain
- **Repository at the commit under review:** the 21 files in `audit/p33/PROTOCOL.sha256` must match
  (`sha256sum -c`).
- **R59 order-6 language model:**
  - built by `r59/blind/lm_build.cpp` from the training text of `r59/corpus/build_corpus.py`;
  - its sha256 must equal `r59/blind/LM_SHA256` (`b1a2a3c7…`);
  - `run_frozen.py` refuses any other.
- **Books:**
  - the six P33 development books (sha256 in `audit/p33/PILOT.md` §10), used by P37;
  - the three R124 books (`r124/data/*.txt`, manifest `BOOKS_MANIFEST.json`), used by P34-B and P38-dev.
  - The builders take `--pool` as a directory holding exactly those `.txt` files. Document ids are the file stems.
    See P34 DESIGN, "Build".

### 3.3 Reproduction
- **P34-B build:**
  - `python3 -I audit/p33/builder.py --dev-seed P33_DEV_SEED_P34B --menu p33-dev-menu-2 --pool <R124 book dir> --out OUT --counts O3=200,N1=200,N2=200,N3=200,O1=200,O2=200,D1=50,D2=50,D3=50,D4=50`
  - It must reproduce `p34b/challenges.json` (sha256 `fd2b1ee97f0e0ddf…`) and `truth.json` (`20a6f34c4a0a1f1a…`)
    byte for byte.
- **P34-B solve:** `OMP_NUM_THREADS=1 python3 -I audit/p33/solver/run_frozen.py p34b/challenges.json OUT --lm6 lm6.bin --procs 4`.
  - The committed `p34b/answers.json` has sha256 `8b3b5764212575ca…`.
  - Rerunning any subset must give identical answers. The solver is deterministic.
  - P34-B took a median of 72.0 CPU-s per challenge, max 87.7.
- **P34-B score:** `python3 -I audit/p33/evaluate.py --challenges … --truth … --answers … --c-star 0.50`.
  - The builder's own recount is `p34b/recount.py answers.json truth.json recount.json`. It does not import
    `evaluate.py`.
  - The same author wrote it, so it is not an independent implementation.
- **P38-dev:**
  - `python3 -I audit/p38/build_near.py --pool <R124 book dir> --out OUT` (default seed `P36_DEV_NEAR_O3`, 24 per
    construction) must reproduce `dev/challenges.json` (sha256 `dd9a123c…`) and `dev/truth.json` (`2f2f5d12…`);
  - `audit/p38/score_near.py --challenges … --truth … --answers … --out … [--truth-sha256 …]` scores it;
  - `audit/p38/report_false.py` gives the per-label detail.
- **P37:**
  - `OMP_NUM_THREADS=1 python3 -I audit/p37/lagscope.py <P33 dev pool dir> lm6.bin OUT.json --lags 1-48 --reps 16 --procs 4`
    takes about 18 min on 4 cores, using the default seed name `P37_DEV_SEED_LAGSCOPE`;
  - then `python3 -I audit/p37/apply_step1.py OUT.json step1.json`.

### 3.4 Toy example for an independent encryptor (O3 as built by the frozen grammar)
Plaintext autokey with primer `KEY` (lag 3), plaintext `ATTACKATDAWN`. The key is the primer, then the plaintext
three places back. The convention is `c = p + k` (VIG), `c = p − k` (VARB), `c = k − p` (BEAU), on indices in the
stated alphabet. The KA alphabet is `KRYPTOSABCDEFGHIJLMNQUVWXZ`.

| Alphabet | VIG | VARB | BEAU |
|---|---|---|---|
| AZ | `KXRAVDAVNAPQ` | `QPVAJRARTADK` | `KLFARJAJHAXQ` |
| KA | `AISHGTHGDHRP` | `ANYKOVKUDKNC` | `NAXKUTKOJKAL` |

AZ/VIG was also checked by hand.

### 3.5 Questions for the reviewer
1. **Input separation:**
   - Does `run_frozen.py` → `pilot33.py` pass only `(id, ciphertext)` to the feature solvers?
   - Does anything open a truth file, a K4 file or `truth.sealed`? Check by reading the code and with an
     allowlist or a trace of file opens, not by string search alone.
2. **Encryption:** does an independently written O3 encryptor, from the §3.4 convention, reproduce the P34-B and
   P38-dev truth ciphertexts?
3. **Determinism and freeze:** do rebuilds and a solver subset rerun match byte for byte? Was any pinned file changed
   after `PROTOCOL.sha256` was committed? Use git history.
4. **Calibration:**
   - Was `CAL.json` fitted on development set 3 only?
   - Were c* 0.50 and the O3 z-gate fixed before development set 4, the rehearsal and P34-B?
   - The O3 lag-to-length guard (lag ≤ 33/97 of the text) was added after K1 (63 letters) was confidently named
     O3 without it (`classify33.py` header: "At 97 letters this removes nothing"). Is that true, and was it
     fixed before any held-out set was scored?
5. **Witness:** confirm that any O3 claim re-encrypts its own decryption, so a witness shows consistency only. Is the
   whole-text English requirement (P38 §3) adequate as the evidence standard?
6. **P38's constant-shift algebra:** derive independently that the decryption alternates right/shifted by lag-block.
   Confirm R0073: blocks 26/33, 0/33, 26/31.
7. **P37:**
   - Is the step-1 rule applied correctly?
   - Is it right that L188 covers AZ/KA × VIG/VARB/BEAU at lags 1–23 and 34–47? Answer from R99's equations, without
     reading its survivor lists into any generator.
8. **P34-A erratum:** check the KL arithmetic and the oracle simulation.
9. **Generalisation:**
   - P34-B's O3 recovery is weak under the Germanic mask `masked:G` (12/26 named, 3/26 exact) and under carving
     omission `error:omit` (10/21 named, 0/21 exact).
   - Is the O3 recogniser adequate for any K4 use, given Sanborn's documented error habits (P31 O7, O8)?

## Bundle 4: R99 / L188 exact overlap (batch A)
- **Packets:**
  - `audit/reviews/AUDIT_READINESS_20261127.md` (batch A);
  - `r99/PREREGISTRATION.md`;
  - `r99/RESULT.md`;
  - L188 in `LEDGER.md`.
- **Scope of this check:** validate L188's claims and assumptions only, since P37 §4 reads them.
  - Is the chain-link algebra right?
  - Do the R76 tier alphabets include AZ and KRYPTOS?
  - Do the four sign pairs include VIG, VARB and BEAU?
  - Is a primer free and any constant allowed?
  - Is "lags 24–26 and 30–33 feasible at chance level; 27–29 no link" right?
- **This bundle is crib-assisted (type B).** The reviewer may read K4 under R99's own procedure. Nothing from it may
  seed, filter or rank a blind candidate generator.

## Status table
| Bundle | Status | Blocks |
|---|---|---|
| 1 Batch B | NOT VERIFIED (PARTIAL quality review only) | R106; R111's provisional status |
| 2 S123 chain | PARTIAL (scoped recount); substantive review open | any K4 search depending on S123 |
| 3 P33–P38 | PARTIAL: ChatGPT's 7 Dec pre-acceptance review covered specification, source and logic, and re-derived the P34-A equations, but replayed nothing. Otherwise builder recounts only | any P35-exploratory run (D-8 item 5) |
| 4 R99/L188 | NOT VERIFIED (batch A in progress) | P37 §4's reading of the added lags |
