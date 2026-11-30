# R128: L216, F2 ranks 2–3 on L161's routes in the corrected order: route then Slidefair excluded for 2 routes; autokey then route partial everywhere; no lead

Affected ledger IDs: L216 (extends L207 and L197)

Validation:
- **Order of commits:**
  - pre-registration 2be1c54, pushed alone;
  - source f039eb2;
  - gate GO and freeze 485cf88, before any K4 input;
  - K4 freeze b3342a4;
  - the evaluation, then the cross-check.
- **Resources.** Every job is COMPLETE within its budget under `audit/run_bounded_agg.py`, with zero retries.
- **Cross-check.** 0/1,572 Part A disagreements (R109's DFS), and 0/50 Part B disagreements (R112's reference).
- **CI.** `r128-routes.yml`:
  - checks the hashes and freezes;
  - recomputes the gate's route round-trips;
  - recomputes the evaluation byte-for-byte.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. Audit group C5.

## Points for the reviewer
1. **The LEAD_B flag was vacuous as registered.** The pooled null maximum is 768, set by the no-power routes, so no
   route could exceed it. Descriptively, one route out of about 15 with power exceeds its own null maximum, which is in
   line with chance. A route-matched flag should be used in any re-run.
2. **The lag-9 DROP exclusion is structural.** It holds in every route, because EASTNORTHEAST contains "EAST" twice at
   distance 9. It is valid, but not specific to K4.
3. **G3's coverage is thin.** Only 9 autokey cells were decided by both solvers, and no minimum was registered. The
   post-freeze cross-check re-decided all 1,572 K4 exclusions with the DFS.
4. **No-power routes.** For 11 of 26 routes, route-then-Slidefair leaves fewer than 2 known pairs. Those routes are
   untested, not cleared.
5. **Manifest correction.** The QA manifest's `max_candidates` was registered as 0, which the guardrail checker
   rejects. It is corrected to the exclusion-only convention of R117, R119 and R121:
   - `max_candidates` 1;
   - `max_decoded_candidates` 0;
   - `max_surviving_setting_outputs` 0;
   - `max_aggregate_records` 26.

   The round decoded nothing and wrote 26 per-route aggregate records. The frozen budget files under `r128/budgets/`
   still say 0. The bounded runner does not enforce that field.
