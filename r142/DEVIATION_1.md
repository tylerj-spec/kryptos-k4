# R142 deviation 1: gate freeze file committed before the QA stage was frozen (CI failure on 5bcc203)

To avoid R141's Deviation 1, the gate outputs were committed alone (ed5a9fb) and the gate's hash manifest
`r142/gate/GATE_FROZEN.sha256` in a later commit (5bcc203). But the guardrail also treats any file whose name contains
"frozen" as a K4-stage output, which requires the QA stage to be frozen or validated. The stage was "gate", so the CI
run on 5bcc203 failed: "K4 output requires stage frozen or validated".

R135 avoided this by committing its gate manifest together with the K4 target freeze.

Facts:
- No K4 file was read or written. The manifest only hashes the three gate outputs.
- Files with "frozen" in the name are immutable, so it stays in place.
- The gate result, the readiness core and the planned freeze order are unchanged.
- The K4 target's freeze commit sets the stage to frozen, as R135's did.

For later rounds: commit a gate hash manifest under a name without "frozen" (for example `GATE_SHA256SUMS`), or
together with the target freeze.

Recorded by Claude, 20 Dec 2026.
