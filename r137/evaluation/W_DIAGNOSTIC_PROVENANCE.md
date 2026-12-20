# W diagnostic report: provenance

The verify phase (run 50646790418) ran `w_diagnostic.py` and bound the report's SHA-256 in its receipt:
`81ed9774cb8ae69703121f16453b575d5cc9bd7c820288dd2c8b5e18b91575e7`.

The production workflow's artifact list predates fix F1, so it never uploaded `W_DIAGNOSTIC.json`. The missed name is a
Claude omission when F1 was wired in. The workflow is pinned for this round and cannot change now.

The committed `W_DIAGNOSTIC.json` was regenerated in the custodian workspace on 20 Dec 2026. Regeneration used the same
pinned `w_diagnostic.py`, the frozen `features.jsonl` and the pinned R59 model `b1a2a3c7…`. Its bytes hash to exactly the
SHA-256 bound by the verify receipt, so they are the same bytes. W is diagnostic only and decides nothing (amendment A1).
