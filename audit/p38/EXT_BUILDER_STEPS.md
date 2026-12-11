# P38-ext: steps for the independent builder (ChatGPT in a separate workspace, or Tyler)

This implements `PREREGISTRATION.md` §5 as written. Claude Code must not build, see or be told the constructions,
plaintexts or truth until its answers are merged on `main`. Use your own generation and re-encryption code, not this
repository's builders.

## 1. What to build
**Size:** 50–100 ciphertexts, each exactly 97 letters A–Z.

**Plaintexts:**
- English, from texts of your choice, never Kryptos text;
- letters only, upper case, no spaces.

**Constructions:** out-of-menu mechanisms near O3. O3 is plaintext autokey with lag 24–33, standard (AZ) or KRYPTOS
(KA) tableau, Vigenère, variant Beaufort or Beaufort mode, and a dictionary-word primer. The construction-first
handoff (§1 B) asks for these, in priority order:
- alternative autokey sources;
- shifted or progressive feedback;
- off-range or near-range lags;
- mixed or free alphabets;
- nested autokey, or autokey with omissions;
- plausible hand-copy errors.

Do not limit yourself to Claude Code's own ten (R01–R10 in `PREREGISTRATION.md` §2). Constructions that turn out to be
equivalent to O3 are allowed: the scoring treats them fairly.

**Self-check:** decrypt every ciphertext back to its plaintext with your own inverse before committing.

## 2. Commit 1: challenges and truth hash only
Pick a label, for example `x1`. Commit these two files together and get the commit onto `main`.

`audit/p38/external/x1/challenges.json`:
```json
{"schema": "p33-challenges-v1", "menu": "p33-dev-menu-2", "n": 80,
 "challenges": [{"id": "X001", "ciphertext": "<97 letters A-Z>"}, ...]}
```
The frozen solver refuses any other `menu` value. The order of challenges should not reveal the construction (shuffle
it).

`audit/p38/external/x1/truth_sha256.txt`: the sha256 of the private truth file (format in §4), for example
`sha256sum truth.json | cut -c1-64 > truth_sha256.txt`. Keep `truth.json` private and unchanged.

Format check before committing:
```
python3 -c "import json,re,sys; d=json.load(open(sys.argv[1])); assert d['menu']=='p33-dev-menu-2' and d['n']==len(d['challenges']); assert all(re.fullmatch('[A-Z]{97}',c['ciphertext']) for c in d['challenges']); assert len({c['id'] for c in d['challenges']})==d['n']; print('ok', d['n'])" audit/p38/external/x1/challenges.json
```

## 3. Claude Code (step 2)
1. Runs only the frozen `audit/p33/solver/run_frozen.py` on `challenges.json`.
2. Commits `answers.json` and `solver_log.txt` alone, then PR, CI and merge.
3. Says when they are on `main`.

## 4. Commit 2: the truth, after the answers are on `main`
`audit/p38/external/x1/truth.json`, the exact file whose hash you committed:
```json
{"schema": "p36-ext-truth-v1",
 "truths": [{"id": "X001", "construction": "<short free-text name>", "plaintext": "<97 letters or null>"}, ...]}
```
Use the same `construction` string for every challenge of one construction, so per-construction counts are
meaningful. A full description of each construction (equations, keys, alphabets) helps the reviewers. It may go in a
`CONSTRUCTIONS.md` beside it, committed in the same commit.

## 5. Scoring (Claude Code, step 4)
- **Registered scorer:**
  `python3 -I audit/p38/score_near.py --challenges … --truth … --answers … --out score.json --truth-sha256 …/truth_sha256.txt`
  It refuses a truth file whose hash differs from the one committed in step 1.
- **Detail report:** `audit/p38/report_false.py`, added on 11 Dec before any P38-ext answers existed. For every
  confident label it gives:
  - confidence, the claim and the letter agreement with the truth;
  - the lag-block pattern of an O3 claim;
  - the fact that the forward witness only re-encrypts the claim's own decryption.
- **No pass/fail threshold is added.** P38-ext reports counts with exact denominators. A reproducible, structured false
  O3 label that could mislead a K4 reading goes to an independent risk review before any P35 interpretation (handoff
  §1 B).
