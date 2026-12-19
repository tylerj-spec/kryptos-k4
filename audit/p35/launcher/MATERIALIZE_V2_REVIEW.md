# P35 materializer V2 source review — 19 December 2026

Decision: approve the single source-corrected engineering proof, after retaining the failed first source/run in `materialization_50518462616/`. Reviewers: `/root` and `/root/lm6_recount`, ChatGPT / GPT-6 Astra Pro; SAME_MODEL_CODE_REVIEW.

Reviewed source SHA-256: materialize_runtime.py `43b0a223a16cb6b4b38df4d354993ad8f1c7e1e5ea4f9cdcf8072d8b80d85099`; MATERIALIZE_ENGINEERING_MANIFEST.json `b02e6ceadc5f999dfa2b7f6acbdc5c50866c717f939d88a2a4c562269cf9105b`; workflow `b6375b3432cb37aab8edfe334b8a477a755d81b3e56e157c3e51c0b959f26921`.

The actual manifest argument, declared host budget and receipt checks consistently use 90 wall / 60 CPU seconds and 2048 MiB. GOMAXPROCS=1 reaches the host Docker clients. The exact preserved artifact, archive and image identities, all three inner fault workloads and their limits, original launcher/probe/wrapper bytes and no-target scope remain unchanged. The new manifest is source-frozen and included in the narrow source trigger. Job/step deadlines and first-attempt restriction are unchanged. This is an explicit new engineering source version, not extra allowance for the failed job.

Static AST, YAML and consistency checks passed. No imports, artifact materialization, Docker control, model or solver execution occurred in this review. The fresh job must establish actual completion; source review does not assert success. No production adoption or K4 inference follows from this proof. The original raw runner diagnostics are retained with their hosted artifact and local record; Git receives only minimized status, hashes and essential reproducibility fields.
