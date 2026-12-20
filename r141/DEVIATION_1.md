# R141 deviation 1: gate freeze file committed with the gate (CI failure on 13c4c60)

The gate's hash manifest `r141/gate/GATE_FROZEN.sha256` was committed in the same commit as `r141/gate/GATE.json`
(13c4c60). The guardrail treats any file whose name contains "frozen" as a K4-stage file. Such a file must come in a
commit strictly after the gate, so the CI run on that push failed:
"synthetic gate must be committed before any K4 file".

Facts:
- No K4 file was read or written. The manifest only hashes the three gate outputs (`GATE.json`,
  `GATE_RESOURCE_LOG.json`, `GATE_CONSOLE.log`).
- Files with "frozen" in the name are immutable under the guardrail. The file is therefore left in place, not deleted
  and re-added.
- The gate result, its thresholds and the readiness core `078fa754…` are unchanged.
- The K4 target files (`r141/k4/`) will be committed only in later commits, after Tyler's readiness approval.

Recorded by Claude, 20 Dec 2026.
