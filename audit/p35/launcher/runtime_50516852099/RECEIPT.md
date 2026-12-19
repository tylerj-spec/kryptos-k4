# Preserved P35 runtime and public replay

Run: https://github.com/tylerj-spec/kryptos-k4/actions/runs/50516852099

Source `7ffa769fa37b2ecc6658e1b74c78410cb8b9be15`, job `155873176483`, artifact `17321690344`.

The fixed-base runtime was built, saved to a compressed image archive, removed, loaded from the saved archive and checked for exact image identity. The unchanged full runner then completed the one public C0051 replay on that loaded image. All eight 97-position witnesses, complete prior answer, independent classifier and fixed scalar-score bound passed. No target or 201-input search was run here.

The independently downloaded outer ZIP is 73,980,820 bytes, SHA-256 `14d92ca3de05d3e58b770135c5d6f0889b5d9282fb2602755a5e842300b60e71`. Its exact image member is `p35-preserved-runtime/runtime_image.tar.gz`, 72,316,086 bytes, SHA-256 `62e6d9a18fc5bee1216018dbd88c6d1a78df730092fd0b15f0d13e42f1a6c06b`. Both hashes were independently recomputed after download. The archive loads image `sha256:dd9f369d31ca23a87091d1132c951b675a747a81fd5c6096ce730cf2daa486ac`, Linux/amd64. The source/base/requirements and before/after inspections are retained.

Every receipt-listed replay artifact was rehashed and agreed. The small evidence and all duplicated staged source files are committed here. The large image archive stays in the identified GitHub Actions artifact; its byte identity is bound by the metadata and subsequent storage receipt. The artifact expires on 19 March 2027 at 17:23:03 UTC. A future loader must verify current availability and the exact outer/inner hashes; expiry or missing bytes is a stop, not permission to rebuild a different image.

The replay used 69.979 wall seconds, 69.896 aggregate CPU seconds and 1,745.3 MiB sampled aggregate peak RSS. The independent score recount used 8.398 wall seconds, 8.174 CPU seconds and 21.0 MiB. Cached-model verification used 5.091 wall seconds, 4.947 CPU seconds and 9.1 MiB. All phases completed within their fixed budgets. Replaying this spent case establishes packaging reproducibility, not fresh recovery power.

The source-only same-model review found no executable API/path blocker. It noted two nonblocking failure-evidence limitations: an attestation exception does not itself write a structured failure JSON, and command timeouts do not preserve partial subprocess streams in the command receipt. Existing evidence still reaches the workflow's always-upload step, and neither case could produce a successful attestation. Those limitations are not hidden by this successful run.

Export/load occurred on one runner. Separate cross-host loading and the exact-image wall/CPU/memory fault controls are being prepared as a narrow remaining operational check. Final target admission still needs the scoped different-model review, actual restricted readers, final registration/QA/source pins and the complete custody/launch/evaluation integration. No target authorization is implied by the runtime attestation.
