# Source module naming correction

The coordinator reported that guardrails run `50523166095`, at head prefix
`5cdd3d64`, classified the pure source module `recount/frozen.py` as a K4 output:
the output-name rule matches `reveal|frozen` in a basename. This occurred during
source CI, before any registered V2 job. The correction changes the module name
to `git_records.py`; it does not change the guardrail or `gate_verdict`.

The Python changes are exactly the module's name in `AUDIT_FILES` and the two
imports in `recount.py` and `test_recount.py`. Reversing those three textual
substitutions reproduces each previously approved Python file's SHA-256.
The README identifies the new module name and this note; the nine-entry source
manifest records the corrected paths and current bytes. No algorithm, witness,
stream, score, acceptance, resource, provenance or outcome rule changed.

The earlier source/review commits remain historical evidence. The earlier
`ENGINEERING_RESULTS.json` and both engineering resource receipts are unchanged,
including their original filename and source hashes. This note and the new
module-resolution receipt are additive evidence outside the nine-file runtime
source manifest.

| Source manifest | SHA-256 |
| --- | --- |
| Earlier approved source | `595b5f3c7738bb33d2fdfc365024071018de7f5815661cae8ad305272fa2c1fd` |
| Corrected source | `e618edcf7cddabd384c9166e72730e2b0e25934c1da9755c56c9c4a81c9aa123` |

## Narrow artificial validation

One import-resolution check ran under the unchanged, previously declared
`ENGINEERING_QA.json`: 60 seconds wall, 60 seconds CPU, 512 MiB and zero retries.
It imported the five local recount/test modules, checked their exact file
locations and shared `git_records` identity, rejected the old module/path,
verified all nine source-manifest entries, and confirmed no author module was
imported. It did not invoke the earlier artificial test suite, the auditor's
entry point, a source/data admission gate or a registered computation.

The check passed. `engineering_resources_module_rename.json` is COMPLETE with
exit code zero: 0.252 seconds wall, 0.112 seconds CPU, 0.2 MiB sampled aggregate
peak and 15.7 MiB per-process peak. The sampled aggregate observation contains
one sample and is not a continuous peak measurement. Its SHA-256 is
`a75ee85bbd49635b46d8be2c8666989157843eea258286183f113776745df485`.

No K4, registered challenge, model, truth or result bytes were read. No solver
or actual recount ran. The author source, review and readiness pins remain
unchanged. Corrected recount source and named source review must be published
before the coordinator authorizes execution. This correction supplies no
different-model review or execution approval.
