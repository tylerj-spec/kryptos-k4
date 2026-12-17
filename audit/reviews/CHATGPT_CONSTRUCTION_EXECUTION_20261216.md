# 16 Dec 2026 — independent construction-first execution and P39-A source card

Affected ledger IDs: none (execution coordination and historical source evidence, no K4 result).
Validation: original a1 build audit 450/450; PR #172 three checks passed; exact model digest confirmed in both hosted solve jobs; independent CP 36-symbol forward/inverse witness. Acceptance verdicts pending.

## P33 and P38 independent acceptance — in progress, no K4 input

P33 Step A is now merged as PR #172 (merge 4224dcce2b3a48ae6aa0fd09f325532a7dab55ef). Independently built 450 valid distinct 97-letter challenges from 40 fresh books, all registered counts unchanged. Original builder audit passed 450/450. Source workflow 2fff238d0c8d0a1f2caaf6d8713f67cae3d1986b, run 49952838995. Exact two-file build commit b4a371e71b61efd97597709c7e6c8dfd3c0de7a3. Seed commitment and encrypted corpus/seed escrow are recorded on separate branch chatgpt/p33-a1-encrypted-escrow-20261216; private key retained in the owner's private ChatGPT Library, outside GitHub. The first 50 independent P38 x2 challenges remain on main via PR #171; their private truth is also escrowed separately. No plaintext disclosed.

The initial hosted P38 execution (run 49953176252) checked every frozen source/corpus hash and reconstructed the historical corpus letter count, but the compiled R59 model failed its registered binary digest on Ubuntu 26.04. Execution stopped before decoding. Do not relax the digest or substitute another model. A bounded environment check on Ubuntu 22.04 (run 49953652268, source 0860c2281fc0e96de3c26f966e234ede092e1905) successfully rebuilt the exact pinned model, then entered unchanged solver execution on x2. P33 a1 uses the same bounded environment check and unchanged v2 on the newly merged acceptance set (run 49953811553, source b70a38115f0c909f5b2edbaba7cf7a4e8200e574). Both use an explicit file allowlist; source hashes and input hashes required. The encrypted truth and escrow are not copied into the solver's working directory. This is a procedural boundary on a trusted hosted runner, not an OS security proof. No K4 ciphertext is fed to either run.

Once each run finishes, validate the answer/log pair and commit them on main before the separate independent reveal. For x2, truth SHA256 must equal its already published commitment. For a1, seed SHA256 must equal its commitment. Never publish the private recovery key, raw corpus, or unrevealed truth. Evaluate the registered gates without modification. Read the run's actual final status; this note does not imply the runs have finished or passed. Do not duplicate a run while it is active. P35 remains blocked pending acceptance, P38 risk evaluation, independent preregistration review, scope/provenance label and whole-message witness standard. Standing D-8 applies only after those conditions hold.

## P39-A — recovered historical source; independently reproduced procedure

Sources (read 16 Dec; limited to the 2003 solution and 2015 account, no K4 solution materials):
- https://elonka.com/kryptos/CyrillicProjectorAnnouncement.html (22 Sep 2003, contemporary public announcement and transcript)
- https://www.elonka.com/kryptos/mirrors/CPSolution.html (mirror of original solver's tableau; explicit normal alphabet row/column labels and mixed internal rows)
- https://scirealm.org/CyrillicProjector.html (page last modified 25 Apr 2015; alphabet strings and keyword projection; first ciphertext row).

**Evidence tier:** DIRECT for the documented tableau construction in the solved Cyrillic Projector; historical inference only for K4. The contemporary announcement confirms independent decryptions and subsequent translation; the mirrored solver page specifies the actual table. The 2015 page explains the coordinate projection of the clue word. These sources document the implementation, not Sanborn's private design process.

Let A be the normal 32-letter alphabet without Ё:
АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ

Let B be the actual keyed order on the sculpture (note unusual Ш placement):
ТЕНЬАБВГДЖЗИЙКЛМОПРСУФХШЦЧЩЪЫЭЮЯ

K is МЕДУЗА, the transliteration of MEDUSA. The documented effective key ЙБАСГТ is B[A.index(k)] for each k in K. Encryption is C_i = B[(A.index(P_i) + A.index(K[i mod 6])) mod 32]; inverse is A[(B.index(C_i)-A.index(K[i mod 6])) mod 32].

Independent 36-symbol witness, from the first row of the cited CP transcript:
C = ЛТФЕЮТФЯЙЯМПХЦФАЧНЩПВБГЖЧСКЬГГЛЗДЭЙП
P = ВЫСОЧАЙЪИМИСКУССТВОМВТАЙНОЙРАЗВЕДКЕС

Both alphabets are 32-symbol permutations. The inverse reproduces the published opening, including the spelling irregularity; forward encryption reproduces all 36 symbols. Minimal reproduction (Python stdlib):
```python
A="АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
B="ТЕНЬАБВГДЖЗИЙКЛМОПРСУФХШЦЧЩЪЫЭЮЯ"
K="МЕДУЗА"
C="ЛТФЕЮТФЯЙЯМПХЦФАЧНЩПВБГЖЧСКЬГГЛЗДЭЙП"
assert len(A)==len(B)==len(set(A))==len(set(B))==32 and set(A)==set(B)
assert "".join(B[A.index(k)] for k in K)=="ЙБАСГТ"
P="".join(A[(B.index(c)-A.index(K[i%6]))%32] for i,c in enumerate(C))
assert P=="ВЫСОЧАЙЪИМИСКУССТВОМВТАЙНОЙРАЗВЕДКЕС"
assert "".join(B[(A.index(p)+A.index(K[i%6]))%32] for i,p in enumerate(P))==C
```

**Novelty test:** The construction is a mixed-alphabet periodic substitution. The projected key is a coordinate relabeling, not a second independent key stream. It demonstrates that distinct alphabet roles and an unusual alphabet ordering are genuine precedents in Sanborn's later work. It does not prove a feedback, masking or transposition operation in K4. Periodic substitution/mixed alphabets are already extensively studied (L169-L170 and related keyword families); two-alphabet autokey is separately in L189. Do not infer that all possible CP-inspired variants were excluded from those limited scope entries. P39-A yields a source-backed operation precedent, but **NO new mathematically distinct construction** on its own. No new K4 experiment authorized from this card. P39-B original coding-chart layout still needs source-image verification.

Independent review: ChatGPT reproduced the CP equations and witness; not a full independent review of prior K4 exclusion ledger. No K4 decode or ledger promotion in this note.
