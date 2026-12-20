# Kryptos K4 research workspace

**No verified K4 solution exists here.** No submissions to any external checker without Tyler's go-ahead.

## Standard for any claimed solution (adopted R31)
1. **Blind discovery:** the search reads only the original 97-letter ciphertext, a declared key source and a
   language model. It never sees the known words (EASTNORTHEAST at 22–34, BERLINCLOCK at 64–74).
2. **Freeze:** outputs are hashed (and committed) before anything checks them.
3. **Reveal:** a separate checker re-encrypts each output forward to the ciphertext and counts how many of the 24
   known letters it has. A solution must have all 24 *and* read as language.
4. **Planted controls:** hidden test messages are run through the identical search and must come out #1.

Searches that use the known words to fill in unknown alphabets are labelled **crib-assisted**. Their fitted text
is never evidence.

## How to read status updates

**No verified solution** describes what this repository has confirmed. It leaves open whether anyone has proposed a candidate or published a result elsewhere.

| What the record shows | How to report it |
| --- | --- |
| A review passed or a pull request merged | Name the review or change and link to it. Completion alone does not establish a research finding. |
| A result was inconclusive | Say what remains unresolved. An inconclusive result neither confirms nor rules out the claim. |
| Someone proposed a next step | Credit the proposer and label it a proposal. Reserve “most promising” for a comparison supported by cited evidence. |

## Where things are

[Documentation index](docs/README.md) · [Sculpture history](docs/repository/history.md) · [Bibliography](docs/repository/sources.md) · [Contributor record](docs/repository/contributions.md) · [Pull request audit](docs/repository/pull-requests.md)

For current activity, see [recent commits](https://github.com/tylerj-spec/kryptos-k4/commits/main/) and [open pull requests](https://github.com/tylerj-spec/kryptos-k4/pulls). Round numbers below identify individual records. The [October handoff](HANDOFF.md) describes the project as it stood on 28–29 October 2026.

- **[Documentation](docs/README.md)** — the Claude Code reference library through R57. It covers cipher types tested on K4 and what is untested, Kryptos facts,
  cryptography, cryptanalysis and steganography references, a tools index and a research log with sources. Start
  with `docs/CIPHER_TYPES_TESTED.md`.
- **[Root ledger](LEDGER.md)** — the cumulative model register (L01–L146), including explicitly flagged archival/crib-assisted tests.
- **[Handoffs and audit notes](docs/repository/pull-requests.md#october-handoff)** — [Claude Code, R40–R42](HANDOFF.md) is an October snapshot. The [R33 handoff](r33/HANDOFF.md) and [audit notes](r33/AUDIT_NOTES.md) are in `r33/`. The [root audit notes](AUDIT_NOTES.md) are a copy of R33’s.
- **`k4kit/`:** the toolkit.
  - `CLAUDE.md`: the working rules.
  - `tools/`: oracle, solvers, validation.
  - `r30/`: R30 crib-assisted searches and the Carter book test.
  - `r32/`: R32 strict-blind scans.
  - `handoffs/`: every Claude Code brief up to R32.
- **`r33/`:** ChatGPT's R33 strict-blind keyword-columnar scans, self-contained with data. Replay with
  `bash verify_all.sh`.
- **`r34/`:** R34 strict-blind runs on the harness (E1–E3) and the D1 solver probe.
- **`r35/`–`r39/`:** ChatGPT's R35–R39 rounds (audited in L133).
- **`r40/`–`r42/`:** strict-blind rounds with one free alphabet:
  - R40: free plaintext alphabet, in place;
  - R41: free plaintext alphabet, substitution then K3-style transposition;
  - R42: free cipher alphabet, in place.

  Each has its pre-registration, blind and sealed code, and frozen and revealed outputs.
- **`strictblind/`:** the shared strict-blind harness (one scanner, route makers, key sources, plants, freeze,
  reveal) that new rounds should use instead of copying code (from R34).
- **`archive/`:** ChatGPT packets and sources, kept unchanged for audit.
  - [Source archive](archive/sources/README.md) documents the Carter and Mace volume, its edition and the origin of the OCR text.
- **`R32_handoff_original.zip`, `R33_DELIVERY_MANIFEST.sha256`:** R33's verbatim copy of the R32 zip, and R33's
  checksum snapshot of the files as delivered. Some of those files, such as `README.md` and `LEDGER.md`, have since
  been edited on purpose.

## Build and validate the toolkit (about 30 s)

```bash
cd k4kit
g++ -std=c++17 -O3 -march=native tools/solver_s2kp.cpp -o bin/solver_s2kp
python3 tools/validate.py
```
