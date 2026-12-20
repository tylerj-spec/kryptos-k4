# What Tyler approves for r136 (P35-exploratory)

Approving means: "Run this one preregistered blind test of K4 exactly as registered."
It does not approve any claim, any submission, or any reading of a K4 plaintext.

## What runs
- **The search:** the frozen P33 v2 search, unchanged. It is the same code that passed the P33 blind test.
- **The family:** O3 only. That is plaintext autokey on the AZ or KRYPTOS tableau, Vigenère / Variant / Beaufort,
  lags 24–33, with a free primer.
- **The inputs:** K4 plus 200 shuffles of K4's own letters, all 201 under secret IDs. Nobody knows which one is K4
  until both reader passes are frozen.
- **The cost:** one solve of up to 2 hours (6 CPU-hours) on GitHub Actions, plus about 30 minutes of checks. There
  are no retries.

## What counts as a result
- **Signal:** the search must be confident it is O3 (≥ 0.50), and K4's score must beat at least 199 of the 200
  shuffles. Then two Claude readers, Opus and Sonnet, must each judge the text to be English, letter for letter, first
  as a whole and then block by block. They do this without knowing which text is K4.
- **Check:** only after all of that does the result get compared with the 24 published clue letters.
  - **24/24** means a candidate. You are told first, it is independently re-derived, and nothing is submitted without
    you.
  - **20–23/24** is flagged to you, with no claim.
  - **Anything less** is a rejected configuration.
- **Most likely outcome:** no signal. That excludes nothing; O3 stays open.

## Honest limits
- **Exploratory:** the O3 family was chosen partly because the clue words left it open. So even a hit is a lead to
  re-derive, not proof the method was found blind.
- **The search is heuristic,** so a miss is not a disproof.
- **One reader is the builder's model.** The Opus reader is the same model as me (the builder), in a separate chat
  with no shared context. Sonnet is the different-model reader.
- **Blind-allowlist exclusions:** seven frozen solver files are left out of the blind allowlist. They are still
  pinned. The reason is that they contain "clockwise" or general dictionary words such as CLOCK and BERLIN.
  Registration §7 lists them.
- **ChatGPT's earlier work, disclosed:** ChatGPT built most of the pipeline. I reviewed it twice and fixed five
  issues (F1–F5). Today I also fixed a budget-format conflict that would have blocked CI.

## Where things live
- **Registration:** `r136/PREREGISTRATION.md`
- **QA:** `r136/QA_MANIFEST.json`
- **Gates:** `r136/GATE_DOCKET.json`
- **Custody arrangement:** `r136/custody/STORAGE_ARRANGEMENT.json`. The folder is on your computer.
- **Plan:** `audit/p35/adoption_20261219/PRODUCTION_PLAN.json`
- **Source pins:** `audit/p35/adoption_20261219/SOURCE_MANIFEST.json`
- **Readers:** `r136/readers/`. These are setup captures of your two incognito chats, Opus 5.5 and Sonnet 5.5,
  plus their receipts and the roster.

The record you approve is bound to the readiness-core SHA-256
`666b704419487139fcefd0414eb10a9a07a39683587ffb900256145404af5b0f`
(`CORE_r136.json` beside this file). Any later change needs a new approval. A dry run with this exact core passes
admission and the plan checks.
