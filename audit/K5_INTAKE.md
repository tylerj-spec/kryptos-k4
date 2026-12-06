# K5 intake procedure and exposure log (P27; fixed before any page is opened)

**Approval.** Tyler, 6 Dec 2026, on the three open decisions (K5 intake, method-verification protocol, named-text
list): "Do all 3".

**Purpose.** To learn whether K5's 97-letter ciphertext has been released, and to obtain it with its provenance for
R133's registered joint test (`r133/PREREGISTRATION.md` §6). Nobody on the project should be exposed to a claimed
K4 plaintext along the way (research charter §12).

## Procedure (each check)
1. **Sources: official ones only.**
   - Paradigm's Kryptos pages: `https://www.paradigm.xyz/kryptos`, `https://www.paradigm.xyz/kryptos/about` and
     `https://www.paradigm.xyz/writing/kryptos`. Paradigm holds the K5 ciphertext (charter §1.4).
   - Links on those pages that are explicitly the K5 release.
   - No general web search, no news sites, no forums, no Smithsonian material.
2. **Isolation.** Pages are read by a separate fetch agent, never in the main context. It is told to return only:
   - whether K5's ciphertext is officially released, by whom and when;
   - the URL;
   - the ciphertext exactly as published, if released;
   - any relationship to K4 stated by the releaser.

   It must not quote, paraphrase or describe any text presented as a plaintext or solution of K4 or K5. It reports
   only that such text was present, and where.
3. **Exposure log.** Every check is logged below, with the date, the pages read and whether any claimed plaintext was
   present. If one was present, later work is labelled plaintext-informed (charter §12), and Tyler is told.
4. **If K5 is released:**
   - Write the additive addendum `r133/k5/K5_PROVENANCE.md` with: source, release record, who released it and when,
     the sha256 of the release as obtained (line `K5 sha256: <hex>` of the 97-letter file), any stated relationship
     to K4, and the normalisation used.
   - Commit `r133/k5/k5_ciphertext.txt`.
   - Record the statement in `docs/KRYPTOS_FACTS.md`.
   - Tell Tyler.
   - Run R133's target unchanged. A K5 that is not 97 letters A–Z is not run; it needs a new registration.
5. **If K5 is not released:** log the status and date. Further checks follow this same procedure.

## Amendment 1 (6 Dec 2026, before any page content was read)
The fetch agent could not resolve `www.paradigm.xyz`, both before and after the host was allowed. The session's own
proxy reaches it (HTTP 307, 200, 200; status codes only were read).
- **Download.** The three pages are downloaded with `curl -L` into a new, empty directory.
- **Filter.** Only the output of a filter script, written separately, is read. It reports:
  - the number of occurrences of "K5";
  - the sentences that contain "K5" or "fifth", each truncated to 300 characters;
  - any run of 90 or more characters drawn from A–Z and '?' (a candidate ciphertext), with its length.
- **No other page text is read.** The no-plaintext rule of step 2 applies to the filter output. If a filtered sentence
  presents a K4 or K5 plaintext or solution, it is not copied anywhere, and the exposure is logged.

## Exposure log
| Date (UTC) | Pages read (by the fetch agent) | K5 status found | Claimed plaintext present? | Notes |
|---|---|---|---|---|
| 2026-12-06 | Downloaded via the session proxy (Amendment 1; the fetch agent could not resolve the host): `www.paradigm.xyz/kryptos` (sha256 `4fb3f8dd…ff264`, 51,371 bytes), `/kryptos/about` (`53fe8de8…97448`, 27,191 bytes), `/writing/kryptos` (`29db6c06…0a573`, 165,689 bytes); only the filter output was read | **Not released.** `/writing/kryptos` (12 June 2026): "Sanborn also provided the ciphertext for another 97-character puzzle, known as K5, that he created at the same time." "We plan to release K5 in the future." No K5 mention or link on the other two pages (raw source included); no run of 90+ cipher characters on any page | No (filter output contained only the two sentences above) | R133's target stays unrun |
