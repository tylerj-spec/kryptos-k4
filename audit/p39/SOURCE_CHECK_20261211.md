# P39 batch 1: construction-source check (handoff §1 D; Claude Code, 11 Dec 2026)

**Result for this batch: NO SOURCE-BACKED CONSTRUCTION.**
- One primary source moves from repo-recorded to verified, with exact quotes.
- One new source class is identified: Sanborn's own later cipher work.
- The highest-value primaries remain out of reach from this environment.
- No construction card meets the handoff's rubric yet. Two are opened as pending, each naming the source that would
  make it actionable.

Desk research only. No K4 ciphertext, published letter or clue was read or used. No auction, archive-sale or
Smithsonian material and no claimed K4 plaintext was opened. Every page read predates 2025 or concerns another
sculpture.

Affected ledger IDs: none
Validation: page hashes below; quotes copied verbatim from the fetched pages.
Independent review: NONE (one model). The handoff asks a reviewer to try to falsify each card.

## 1. Sources checked
| Id | Source | 11 Dec status |
|---|---|---|
| S-PBS-2007 | NOVA scienceNOW transcript, airdate 24 July 2007, `https://www.pbs.org/wgbh/nova/transcripts/3411_sciencen.html` | **Read in full; VERIFIED.** sha256 of the fetched page `c3f1e4c7…` (full value in §4). `audit/p31/SOURCES.json` lists `…/3410_sciencen.html`, which is the 10 July 2007 episode and has no Kryptos segment. 3411 is the correct page. The P31 record itself is left unchanged |
| S-WIKI-CP | Wikipedia "Cyrillic Projector" raw text | Read. Secondary. Confirms Sanborn's 1990s Cyrillic sculpture, its public solution (Frank Corr, July 2003; Mike Bales, Sept 2003) and its sibling *Antipodes*. It does **not** describe the method. sha256 `3b8ee60e…` |
| S-NYT-2010-CHARTS, S-WIRED-2005 (two), S-AP-1991 | NYT, WIRED, LA Times | **Blocked by this environment's network policy** (proxy: host not allowed). A request to allow `www.nytimes.com`, `static01.nyt.com`, `www.wired.com` and `www.latimes.com` was rejected by the environments service, and nothing was changed |
| S-CP-2003 | Kryptos Group announcement of the Cyrillic Projector solution (elonka.com) and *Science* 302:224 (10 Oct 2003, science.org) | **Not attempted; hosts not allowed.** These would document the Cyrillic method |

## 2. What the verified PBS 2007 transcript says (exact quotes)
- **Ed Scheidt:** "I set the codes out for him, which means he didn't have to know the mathematics of it."
  - Tier: DIRECT.
  - Agrees with K-g (Sanborn 2025: "fortunate not to understand mathematics") and O13. The procedures were designed
    by Scheidt and executed by rule by Sanborn.
- **Ed Scheidt:** "Well classical cryptography—and it's been defined this way—includes substitution and it includes
  transposition."
  - Tier: DIRECT that this is how Scheidt framed the course.
  - It does not say which K4 uses.
- **Ed Scheidt:** "The first challenge then is, well, what masking technique was used?"
  - Tier: DIRECT.
  - Confirms K-b's masking statement in Scheidt's own voice on camera.
- **Elonka Dunin:** "Ed Scheidt has said that he used a little bit of concealment on Part Four, but we don't know what
  that means."
  - Tier: SECONDARY (Dunin reporting Scheidt).
- **Not testimony:**
  - the narrator's examples, "removing all the vowels first, or spelling the message phonetically";
  - the narrator's "To make Kryptos, Sanborn took both these techniques, used them to encode four distinct messages";
  - Gillogly's "obfuscating the language before starting to encrypt".
- **Antipodes (Dunin):** "The order of the letters is identical. The punctuation is the same."
  - Tier: SECONDARY.
  - Relevant to ciphertext integrity, not to construction.

**Reading:** the verified quotes strengthen K-b and K-g. They add nothing that names a K4 operation. "A little bit of
concealment" before classical substitution or transposition is the masking class already catalogued (F1; R118; R135;
P34-B's masked-English strata). Under theorem M1 (`r78/FABLE_MASKING.md`), any letter-in-place mask is absorbed into the
cipher, so only length-changing or order-changing masks are separable.

## 3. Construction cards (rubric: evidence, workflow, novelty, discriminating prediction, falsifier)
Neither card meets the GO bar. Both are recorded so that the missing source, not a new guess, decides them.

### Card P39-A (PENDING SOURCE): Sanborn's own 1990s cipher procedure (Cyrillic Projector / Antipodes Cyrillic side)
1. **Evidence:**
   - Sanborn made at least one more cipher text by hand within a few years of Kryptos.
   - Its solution is public (2003).
   - Its method is documented in S-CP-2003, which is not read here. Tier: the existence of the method is DIRECT; its
     content is unknown here.
2. **Workflow:** to be transcribed from S-CP-2003. The card matters only if the procedure contains a step that K1–K3 do
   not show, such as a masking step, a second key layer or a transposition combined with substitution. Such a step
   would be an operation with direct authorship evidence, close in time to K4.
3. **Novelty:** unknown until read. If the procedure is the K1/K2 keyed tableau in Cyrillic, the card closes with no K4
   consequence.
4. **Discriminating prediction:** none yet. A new step would be written up as a P32-grammar operation with a
   ciphertext-only prediction before any K4 contact.
5. **Falsifier:** S-CP-2003 shows only K1–K3 operations. **Cost:** one reading; no compute.

### Card P39-B (PENDING SOURCE): the K1/K2 coding-chart layout (NYT, 20 Nov 2010)
1. **Evidence:**
   - The charts are primary images of Sanborn's working sheets.
   - S-WIKI cites "line 7, column 26 of the original coding chart". Tier: DIRECT once read; SECONDARY now.
2. **Workflow:** the chart's geometry, meaning:
   - row width;
   - where the keyword and the plaintext sit;
   - how `?` and X are handled;
   - whether the "matrix" of O4 and K-d appears on it.

   This shows how Sanborn physically laid a key against text.
3. **Novelty:**
   - Settles W2 (a slipped key letter or a deliberate Q).
   - May show a layout convention (for example a fixed row width) that would define a non-periodic, position-keyed key
     schedule consistent with K-h.
4. **Discriminating prediction:** only if the layout implies a schedule not already excluded. It would be specified
   before any K4 contact.
5. **Falsifier:** the chart shows a plain repeated keyword with no further structure. **Cost:** one reading; no compute.

## 4. What is needed to continue this track
- **Network (Tyler, environment settings → Network access → Allowed domains):**
  - `www.nytimes.com` and `static01.nyt.com` (P39-B);
  - `www.wired.com` (S-WIRED-2005, both interviews);
  - `www.latimes.com` (S-AP-1991);
  - `www.elonka.com` and `www.science.org` (P39-A).

  Only the specific pages named in §1 would be read. elonka.com also hosts K4 discussion, so only the 2003 Cyrillic
  Projector announcement page would be opened.
- **Manual alternative:** a person saves those pages as PDFs into a new directory for Claude Code to read.
- **Full hashes:**
  - S-PBS-2007 page: `c3f1e4c733ce9d7b8935cdd3d1dea1dab4526f67d821f5a1005661234112edea`
  - S-WIKI-CP raw: `3b8ee60eebe14692d215ec4d7d15ef9125d5f1411e6b84f0498a8ffc188ecd6a`
