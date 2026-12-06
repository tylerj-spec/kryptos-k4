# P28: method-verification protocol and sealed verifier — ready; 12/12 controls as expected; not run on K4

Affected ledger IDs: none (tooling; no K4 file, published letter or claim was read)

Validation:
- **Order of commits:** the protocol (f81a416e) was pushed alone, before any verifier code; the verifier, controls,
  evidence and CI are in this commit.
- **Controls** (`audit/method_verify/evidence/CONTROLS.json`), run COMPLETE under `audit/run_bounded_agg.py`: 0.76 s
  wall, 0.53 s CPU, 28.8 MB aggregate peak, against 600 s, 600 s and 2,048 MB.
  - P1 K1 (PALIMPSEST), P2 K2 as carved (ABSCISSA) and P3 K3 (rows of 24, rotate, rows of 8, rotate): MATCH,
    METHOD, with the reference plaintext's sha256.
  - P2b, the same K2 module against Sanborn's corrected plaintext: NEAR, 362/369.
  - N1 wrong key (7/63), N2 identity (0/63): FAIL on V5. N3 fixed output: FAIL on V2 and V3.
  - N4 lookup: MATCH, labelled PLAINTEXT-ONLY.
  - N5 (imports os), N7 (dunder attribute), N8 (`str.format`): REFUSED before running.
  - N6 (hash-based shifts): FAIL on V4.
- **Reproducible:** three runs gave byte-identical output; CI recomputes it and compares.
- **Unit tests** (`audit/tests/test_method_verify.py`, 16): static refusals and key-material counts; a synthetic
  97-letter stand-in for the K4 path (MATCH, NEAR at 21/24 with the disagreeing positions, FAIL at 18/24, a fitted
  one-time key labelled PLAINTEXT-ONLY); the seal (0600, never overwritten, refused inside the repository or as a
  relative path); errors and timeouts reported by type only; the K4 command line refuses without a committed claim
  record, before any K4 file is read.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) wrote and tested it.

## Points for the reviewer
1. **What a pass proves.** MATCH covers charter §2 tests 3 and 4 only. A key as long as the text can make any
   plaintext pass (N4, and the unit test's fitted one-time key), so the label is part of every result. The key's
   provenance and the readability of the text are judged separately; readability needs Tyler's decision to read.
2. **The static checks are not a sandbox.** They, the reduced built-ins and guarded import, `python3 -I`, a fresh
   working directory and the bounded runner are layers of defence. Safety rests on the project writing the module from
   the method description.
3. **K3's parameters.** The K3 control reproduces all 336 letters with the CIA ciphertext's last 336 letters. The
   plaintext file holds K3 twice (K1 + K2 + K3 + K3, 1,105 letters); the control checks that the copies agree.
4. **NEAR** (at least 80% agreement) exists because K2 needed a carving correction (charter §8). A NEAR result on K4 is
   stop condition 3, as a MATCH is.
