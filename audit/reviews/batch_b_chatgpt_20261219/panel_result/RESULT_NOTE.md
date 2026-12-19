# Independent S105 fresh-text panel: conditional GO, 19 December 2026

Affected ledger IDs: L194 (supplemental independent evidence only; no blanket ledger promotion).
Validation: one registered 80-case solver execution, the unchanged frozen post-reveal evaluator, 80/80 full answer
witnesses, direct integer score checks, and root's independently written recount of all endpoints and 70 original
planted encryptions. No K4 input or solver retries.
Independent review: ChatGPT reviewing Claude's S105. ChatGPT agents are one reviewer, not multiple independent models.

## Result

**GO_ON_SUPPLEMENTAL_PANEL.** The unchanged conditional solver recovered at least 90 of 97 letters in 44/50 fresh
reviewer-authored messages. It recovered every letter in 21/50. These endpoints differ materially: the 88% near-
recovery rate must not be reported as an exact-solving rate.

| Registered requirement | Fixed bar | Observed |
|---|---|---|
| Full answer consistency | 80/80 complete 97-position witnesses | 80/80 forward encryptions and recursive decryptions |
| Near recovery | At least 35/50 with at least 90/97 correct | 44/50 |
| Coverage by lag | At least 5/10 at each lag 1-5 | 10, 9, 10, 8, 7 |
| Recovery versus decoys | At least 90% of recoveries strictly above all 30 decoys | 44/44 |

| Endpoint | Count |
|---|---|
| Exactly 97/97 | 21/50 |
| At least 95/97 | 33/50 |
| At least 90/97 | 44/50 |
| At least 80/97 | 46/50 |

All 44 near-recoveries scored at least -412.1549. The maximum of all thirty decoys was -453.9888. Decoy maxima by
kind were -453.9888 for uniform random ciphertext, -468.5260 for wrong supplied B, and -470.8342 for wrong supplied lag.

### A high score and perfect witness still do not certify the plaintext

Five of the six failures also scored above every decoy, including outputs with only **6/97 and 24/97 letters correct**.
Their full re-encryption witnesses passed, as expected for consistent candidates in this model. This is direct new
evidence against treating a good score or exact re-encryption as sufficient evidence of plaintext recovery.

| Case | Lag | Sigma | Correct letters | Score | Above decoy maximum? |
|---|---|---|---|---|---|
| Q016 | 2 | -1 | 86/97 | -397.8836 | Yes |
| Q033 | 4 | +1 | 87/97 | -391.4474 | Yes |
| Q037 | 4 | -1 | 10/97 | -462.5394 | No |
| Q041 | 5 | +1 | 24/97 | -452.1836 | Yes |
| Q044 | 5 | +1 | 6/97 | -444.2312 | Yes |
| Q048 | 5 | -1 | 51/97 | -438.4503 | Yes |

The complete 50-message and 30-decoy rows are retained in `RESULTS.json`; every candidate's plaintext, alphabet,
constant, offsets and primer is retained in `../panel_run/answers.json`. No failure was dropped or retried. The run
did not request truth traces, so this note does not invent stage-by-stage failure causes from the final scores.

## Freeze and reveal order

1. Registration and input freeze: commit `2057f2296311149e358a1ad060c59ac25113f414`, PR176, merged as
   `aaa34e54402f143668f5e1f76d218112456d4b04`.
2. Prospective interpretation before accuracy: commit `d8e8e86cd1a8d1797fa47d26730b5300666d2b82`, PR178,
   merged as `744ea1bcb3fb375eaa4e857d1bdee09b5596e442`.
3. Complete answer freeze: commit `f022e53e406435275a9491a8ebc5c057586379a7`, PR179, merged as
   `f193923bfe70875731b377e1af78dd4bc048d85c` before post-run truth access.
4. Separate truth and paragraph reveal: commit `4ee8b95854fbea040c5539e30a8f3dfa41acf96b`, parent the answer merge;
   PR180 later merged as `38349a22f2323102104310236a6b588bdd556a77`. The frozen evaluator ran only after the separate
   reveal commit was public.

The answer SHA256 is `ca9f17dfcbb9a284a31d617f2f4c06c59121935f5601c34ccba08e1d4594114d`.
The truth SHA256 is `ae71e2801e17fd86efc4af791463849f4a3a20027ff8b1d5be741bf64e49ce3b`.
The frozen result SHA256 is `80be1d803c29881de4faddf6f0bbf4bbb8febad0e1844e904fa30aaa7b70ed10`.
All input, source, model, answer and reveal commitments match. Historical receipts are preserved in their original
pre-reveal states; the later events above do not rewrite them.

The single solver run used 574.537 wall seconds, 573.882 aggregate CPU seconds and 357.6 MiB peak aggregate RSS,
within the fixed 1,800/1,800/2,048 limits. It ran in the connected ChatGPT workspace, not the owner's personal laptop
or GitHub Actions. Python was 3.12.16 and NumPy 2.3.5. No solver source, model, threshold or input changed.

## Interpretation and next dependency

This is evidence that the original S105 result was not solely a consequence of Carter-window reuse. It is conditional
on supplying the correct ciphertext alphabet B, lag and signs, with F=A and lags 1-5. The source texts were seventy
fresh paragraphs written by one reviewer model; all windows begin at paragraph starts. They cover relatively ordinary
modern prose, not every writing style, deliberate masking or transcription error. The inherited quadgram model's
training provenance remains unknown. Its success rate for completely unknown B is not measured here.

The interpretation was fixed before unblinding in `../CONDITIONAL_DISPOSITION_BEFORE_PANEL_REVEAL.md`: this panel's
pass is one requirement for independently verifying the narrow R105 GO. Exact original-gate reproduction and the
substantive mathematical review are separate requirements. If those also pass, R106's existing entry requirement may
be cleared for separately registered bounded synthetic development. This note does not pre-empt that replay's result,
close the whole B/R114/S123 audit, authorise a dependent K4 search or claim a K4 plaintext.

`../check_reproducibility.py` checks the Git phase order and immutable bytes, then re-evaluates the frozen answers and
repeats the independent recount in temporary directories. It runs no solver. Its integrity status and the scientific
gate verdict are reported separately: a green integrity job means the recorded evidence reproduced, not that K4 was
solved or that a different experiment's scientific gate passed.
