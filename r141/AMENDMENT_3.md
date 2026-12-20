# R141 Amendment 3 (before K4 is read): Tyler's approval conditions

Tyler, 20 Dec 2026, 14:19 CST: "I approve with the following conditions." He relayed an outside review that approves
readiness core `b09743d3…` on the merits. It adds one rule to state and three things to record. They are implemented
here and in `evaluate141.py` before K4 is read. The target job (`run_target141.py`) and the checker (`exact141.py`)
are unchanged.

1. **Shuffle search caps (symmetry).**
   - A shuffle on which the main autokey search hit its node cap is removed from that variant's null (its maximum,
     99th percentile and rank). It is not counted as infeasible, because that would lower the maximum and make
     ABOVE_CHANCE easier to reach.
   - The number removed is reported.
   - If more than 10 of the 200 shuffles are removed for a variant, every F17 row of that variant is
     UNDECIDED_UNKNOWN. The K4 rule of Amendment 2 is unchanged.
2. **Distributions are shown.** Every row reports the full shuffle count histogram next to its verdict, so "at
   chance" is visible, not asserted.
3. **What a weakened row means, stated in advance.** EXCLUSION_WEAKENED (the likely outcome for L13 if its exclusion
   was crib-tight) does not reopen the family. It does not authorize a settings-extraction registration. Only
   ABOVE_CHANCE could justify bringing Tyler a new readiness request.
4. **The superseded core.** Readiness core `078fa754…` is superseded by `b09743d3…` and must not be approved or
   cited as approved.
