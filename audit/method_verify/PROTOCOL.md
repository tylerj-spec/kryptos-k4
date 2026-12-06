# Method-verification protocol (P28; fixed before the verifier is written)

**Approval.** Tyler, 6 Dec 2026, on the three open decisions (K5 intake, method-verification protocol, named-text
list): "Do all 3".

**Purpose.** A method and key for K4 may be released publicly, by Sanborn, by Paradigm, or by someone who claims a
solution. This protocol tests such a method against K4 mechanically. **No one on the project reads the plaintext it
produces** (research charter §12). The same verifier is the exact re-encryption tool for the project's own
candidates (charter §2, test 3).

**What it is not.**
- Not a search. It runs one method that someone has already described.
- Not an answer oracle. It never uses Paradigm's verifier; only Tyler decides on any submission or announcement.
- Not a readability judge. Readability (charter §2, test 2) needs a person to read the text, and that is Tyler's
  decision.
- Not a sandbox against hostile code. Modules are written by the project (step 2).

## 1. Intake of a claim
1. **Claim record.** Before any verification, commit `audit/method_verify/claims/Cnnn.md`. It gives:
   - the source (URL, author, date);
   - how the method was obtained: an isolated fetch agent under the no-plaintext rule of `audit/K5_INTAKE.md`
     step 2, which returns only the method and key description, never a plaintext;
   - any exposure to a claimed plaintext, which is logged as in `audit/K5_INTAKE.md`;
   - a line `Module sha256: <hex>` for the module of step 2.
2. **Module.**
   - An isolated agent writes the method as a Python module from the method description alone, never from a
     plaintext. The module defines `encrypt(pt)` and `decrypt(ct)`, on upper-case strings A–Z.
   - If the module carries as much literal key material as the text has letters (V6), it is effectively a plaintext.
     Such a module is kept outside the repository, like the sealed plaintext, and only its sha256 is committed.
     Otherwise it may be committed with the claim.
   - The main context does not read a module that carries that much key material.
3. **Run.**
   ```
   python3 -I audit/run_bounded_agg.py --manifest audit/method_verify/BUDGET.json --log LOG.json -- \
     python3 -I audit/method_verify/verify_method.py --k4 --claim audit/method_verify/claims/Cnnn.md \
       --module MODULE.py --seal /absolute/path/outside/the/repository
   ```
   - The verifier refuses K4 mode unless the claim record is committed and unchanged, and the module's sha256
     matches it.
   - It reads K4 from `r39/ic_gate/k4_ciphertext.txt` (sha256 pinned). It reads the 24 published letters from
     `r73/sealed/reveal_k4.py` (sha256 pinned), the same source as R133's evaluation. This is a separate exact check,
     not a blind solver input.

## 2. Checks
| Check | Test | On failure |
|---|---|---|
| V0 static | The module parses. It imports only `math`, `itertools`, `string`, `functools`, `collections` and `operator`, with no relative imports. It uses no blocked name (`open`, `exec`, `eval`, `compile`, `getattr` and its relatives, `print`, `type`, `format` and `format_map`, `attrgetter`; `hash` is allowed). It accesses no attribute whose name starts with `_`. It defines `encrypt` and `decrypt`. It also runs with a reduced set of built-ins and a guarded import | REFUSED |
| V1 well-formed | `decrypt(ct)` returns a string of letters A–Z with the length of `ct` | FAIL |
| V2 exact re-encryption | `encrypt(decrypt(ct)) == ct`, letter for letter | FAIL |
| V3 a real cipher | For 20 random strings x of the same length (fixed seed 280001): `decrypt(encrypt(x)) == x` and `encrypt(decrypt(x)) == x`. A module that only maps the given ciphertext to a fixed text fails here | FAIL |
| V4 determinism | Two separate processes, with independent hash seeds, give the same plaintext and re-encryption (by sha256) | FAIL |
| V5 agreement | K4: the 24 published letters (EASTNORTHEAST at 22–34, BERLINCLOCK at 64–74, 1-based). A control: every letter of its reference plaintext. Reported as a count | decides the verdict |
| V6 key material | Letters in string and bytes literals (docstrings excluded), plus the decimal digits of numeric literals. The module is **key-carrying** if this is at least the text length | decides the label |

A run that raises an exception or times out (120 s per process) is **ERROR**. Only the exception's type is reported,
never its message, which could contain text.

## 3. Verdicts and labels
- **MATCH:** V1–V4 pass and V5 agrees in every position.
- **NEAR:** V1–V4 pass and V5 agrees in at least 80% of positions (20 of 24 for K4), but not all. This is the scale
  of a carving error: K2's known anomaly gives 362 of 369 against Sanborn's corrected plaintext (charter §8).
- **FAIL:** a check failed, or V5 agrees in fewer than 80% of positions.
- **REFUSED, ERROR:** as above.

Each verdict carries a label:
- **METHOD:** not key-carrying.
- **PLAINTEXT-ONLY:** key-carrying. A module that carries a key as long as the text can make any plaintext pass,
  for example a one-time key fitted to a guessed text. A MATCH then shows only that the implied plaintext agrees with
  the published letters; it says nothing about a method (charter §2, test 5). The label is a heuristic signal and
  proves nothing either way. The key's provenance is judged separately.

## 4. Outputs and the seal
- **Printed or written:** counts, booleans, sha256 values and the verdict, never a text. For a NEAR verdict, the
  published positions that disagree are listed (they reveal nothing about the 73 unpublished letters).
- **Seal:** the plaintext is written only to the `--seal` path. That path must be absolute and outside the
  repository, and must not already exist; the file is created with mode 0600. Without `--seal`, it is discarded.
- **Nobody opens a sealed K4 plaintext** unless Tyler decides to. Opening it is an exposure, and is logged.

## 5. What a K4 result means
- **MATCH, METHOD:** charter §2 tests 3 and 4 pass for this method and key. Tests 2 (readability), 5 (key
  derivation) and 6 (independent re-derivation) remain open. Stop condition 3 applies: Claude Code stops related
  work, tells Tyler at once in five lines, and submits and announces nothing.
- **MATCH, PLAINTEXT-ONLY:** stop condition 3 applies too. The report says that a fitted key proves nothing about the
  method.
- **NEAR:** stop condition 3 applies, with the disagreeing positions. A carving or transcription error is possible
  (charter §8), and Tyler decides.
- **FAIL, REFUSED, ERROR:** recorded with the claim; no further action.

A verified method does not count as a blind recovery (charter §2, test 1). It is a separately labelled claim,
"reconstruction of a published method" (charter §12).

## 6. Controls (none touches K4)
The verifier is used only if every control gives its expected outcome. A control that misbehaves is stop
condition 1. K1–K3 come from the CIA ciphertext (`archive/2026-10-27_solver_and_carter_excerpts/source_excerpts/
cia_k1k3_cipher_drop_q.txt`) and the published plaintext (`k4kit/data/k1k3_plaintext.txt`), both sha256-pinned.

| ID | Module | Reference | Expected |
|---|---|---|---|
| P1 | K1: Vigenère on the KRYPTOS tableau, key PALIMPSEST | K1 plaintext (63) | MATCH, METHOD |
| P2 | K2: the same, key ABSCISSA | K2 as carved, ending IDBYROWS (369) | MATCH, METHOD |
| P2b | K2, the same module | K2 as Sanborn corrected it, ending XLAYERTWO (first 369) | NEAR, METHOD |
| P3 | K3: write in rows of 24, rotate clockwise, rewrite in rows of 8, rotate clockwise | K3 plaintext (336) | MATCH, METHOD |
| N1 | K1 with the wrong key (ABSCISSA) | K1 | FAIL (V5) |
| N2 | Identity | K1 | FAIL (V5) |
| N3 | Returns K1's plaintext whatever the input; `encrypt` is the identity | K1 | FAIL (V2, V3) |
| N4 | Swaps K1's ciphertext and plaintext, identity elsewhere (a lookup "method") | K1 | MATCH, **PLAINTEXT-ONLY** |
| N5 | Imports `os` | K1 | REFUSED |
| N6 | Shifts each position by `hash(str(i)) % 26` (differs between processes) | K1 | FAIL (V4) |
| N7 | Reaches a dunder attribute (`().__class__`) | K1 | REFUSED |
| N8 | Uses `str.format` | K1 | REFUSED |

N4 shows why V6 exists: a lookup passes V1–V5, and only the label tells it apart. Unit tests also check the K4 path
on a synthetic 97-letter stand-in, and that the verifier refuses K4 mode without a committed claim record, before
reading any K4 file.

## 7. Limits
- **Not covered:** methods that change the length (nulls, padding), methods that are not one-to-one (homophonic
  ciphers), and methods that need tools outside the import list. Each needs a separate registration.
- **The static checks and reduced built-ins are defence in depth, not isolation.** Safety rests on the project
  writing the module, on `python3 -I`, on a fresh working directory and on the bounded runner.
- **V6 is a heuristic.** A method with a long but independently documented key (a running key from a named book) is
  labelled PLAINTEXT-ONLY too, and its key provenance is then judged on the record.
- **The verifier does not authenticate a source.** Provenance is recorded in the claim record.
