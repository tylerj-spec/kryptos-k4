# What Tyler approves for r137 (P35-exploratory, attempt 2)

This is the same test as r136, which you approved at 19:37 CST on 19 Dec. That run stopped at its CPU limit before
producing any output (`r136/RESULT.md`), so nothing about K4 was seen.

## What changes from r136
- **Solve budget:** 16,200 s wall and 64,800 CPU-s, up from 7,200 s and 21,600 CPU-s. The frozen search already caps
  each input at 300 CPU-s. A valid run therefore needs at most 60,300 CPU-s, so this limit cannot stop a run that would
  count.
- **GitHub job ceiling:** 330 minutes, still under GitHub's 6-hour maximum.
- **New one-time claim names (`attempt-2`).** The r136 ones are spent.
- **A fresh secret placement and a fresh custody file** (`P35_r137_PRIVATE_CUSTODY.json`) in the same folder. r136's file
  stays there unopened.
- **The gate record** now also lists the r136 result and the model-cache readiness receipt.

## What does not change
- **The search is unchanged:** the frozen P33 search, O3 only, on K4 plus 200 shuffles under secret IDs.
- **The signal rule is unchanged:** confidence ≥ 0.50, beat at least 199 of 200 shuffles, and both readers judge it
  English.
- **The order and outcomes are unchanged.** The 24-letter check comes last, and you are told first about anything that
  looks real.
- **The readers are the same two incognito chats,** Opus 5.5 and Sonnet 5.5, using the same roster.
- **The limits are unchanged:** the test is exploratory, the search is heuristic, and one reader shares my model.

## Where things live
- **Registration:** `r137/PREREGISTRATION.md`. §0 explains the second attempt; A7 is the budget amendment.
- **QA and gates:** `r137/QA_MANIFEST.json` and `r137/GATE_DOCKET.json`.
- **Custody:** `r137/custody/`.
- **Plan and source pins:** `audit/p35/adoption_20261219/`.

The approval is bound to readiness core SHA-256
`1e20e90b5536d719a0970740e39a7bcb33d4da16725919cde4e3a03cb729d0b8` (`CORE_r137.json`). A dry run with this exact core
passes admission and the plan checks.
