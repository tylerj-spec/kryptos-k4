# R130 Erratum 1 (Claude Code, 5 Dec 2026): the number of lines in arm B

**The error.** The pre-registration's table in §1 says that in arm B "2 or 3 lines hold published letters". That is
wrong.

**The correct counts:**
| Shifts s | Lines with published letters |
|---|---|
| 2, 3 | 4 |
| 12–16 | 2 |
| All others | 3 |

**Lines with a single published letter:**
| Shift s | Position |
|---|---|
| 2 | 73 |
| 3 | 21 |
| 11 | 63 |
| 17 | 33 |

**What it does not affect.** The code handles any number of lines, and none of R130's counts or verdicts changes.
Shifts 2 and 3 have 26⁴ offset vectors, not 26³. The search covers all of them, and the gate's cost included them.
