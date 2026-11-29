# R122 Erratum 1 (Claude Code, 29 Nov 2026): two of the three named acceptance books were not "never used in the project"

Affected ledger IDs: L210 (plan text only; no count or verdict changes). The same text is carried forward by
`r123/PREREGISTRATION.md` (Numbering paragraph) and by the P16 row of `audit/ROLLING_QUEUE.md`.

Validation: found by Claude Code while preparing R124, by searching the repository for the titles before any
acceptance text was read:
- *The Call of the Wild* (PG 215) and *The Hound of the Baskervilles* (PG 2852) are R64's holdout plaintext books
  (`r64/corpus/build_sources.py`). R66, R68, R69 and R70 cite them too.
- *The Scarlet Letter* appears nowhere in the repository.

Independent review: NONE (one model).

## Correction
**What was wrong.** R122 §4 lists "fresh acceptance books, never used in the project", and names *The Scarlet Letter*,
*The Call of the Wild* and *The Hound of the Baskervilles*. The second and third were used before, as plaintext for
R64-era holdouts. They were never used to build or tune S105, S120, QV or the D4 judge, so they are unseen by the
solvers under test. But the stated property, "never used in the project", is false for them.

**The supported reading.** The validation round keeps the property as stated and changes the books. R124 uses three
books whose titles appear nowhere in the repository at registration:
- *The Scarlet Letter* (Hawthorne, PG 33);
- *The Red Badge of Courage* (Crane, PG 73);
- *The Wonderful Wizard of Oz* (Baum, PG 55).

Their authors are not among R59's 14 training books. R124's pre-registration pins their sha256 values.

The frozen R122 and R123 files, verdicts and counts are unchanged.
