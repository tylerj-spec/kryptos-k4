# Parent source review: exact-model availability preparation

Reviewer: ChatGPT GPT-6 Astra Pro, root session, 19 December 2026.

Scope: source-only review of a target-free engineering component. The source author is a same-model subsidiary agent. This review does not supply the different-model adoption required for P35 target access, and does not assert actual model availability.

## Source reviewed

- `model_readiness.py`: `3c0fb2fcdefe6794a4dbb06ca21e25b1934b1dddda1612739720f80d07120253`.
- `test_model_readiness.py`: `6666641b6d7b1f107a6ae3944cc6d8295d5c893cb3f09a9369168659f563a751`.
- Workflow: `6ee8245ee7620507f9178d9730ac3856c1284797ca75866b4a4a83d157179bb4`.
- Thirteen-file manifest: `8f685630b9f5911c0fd3cf9e8d87a1eac422761c913fffc91086fdc9139e6022`.
- Source QA report: `78e127751f41e1716ef027f2ab7649e499d35e4d8cfb95edada33f0476c20341`.

The parent read the helper and workflow, then reviewed the stopped-source delta: recursive finite-number checks, pinned-wheel force reinstall, stronger worker/admission/start/resource joins and restorer linkage. The parent checked every manifest hash and the seven unchanged dependency blobs against main. The artificial suite reports eleven passing methods under its original 60 wall / 60 CPU / 512 MiB budget; the parent did not duplicate that run. The committed-source check and artificial suite must also pass on the published PR checkout.

## Disposition

Approved for source publication and, after passing PR checks, the single specified main producer/restorer pair. Its purpose is to remove a real model-transport dependency before any target custody. Fixed producer computation ceiling: 3600 wall / 7200 aggregate CPU / 8192 MiB. Fixed restorer computation ceiling: 600 wall / 600 CPU / 2048 MiB. No automatic retry, model substitution or target access is approved.

The review follows the actual data flow: first-main/first-attempt and no-custody authentication; source and worker-parent binding; exact model bytes; immutable binary preservation; exact main cache save; absent-before-restore proof on a separate host; cache and archived ZIP/member verification; original resource receipts finalized only after the monitor exits. Actual service identities are required; artificial success flags cannot stand in for them.

Transport CPU/RAM outside the aggregate process group are not claimed as measured. Step and job wall deadlines constrain those operations. The original builder, corpus and model bytes remain unchanged. The first-run admission depends on retained Actions history and is not a durable remote reservation. The workflow cannot silently repeat its pair after a failure; retain any incomplete evidence and review it before proposing different future work. Source changes after the first main pair do not grant another attempt.

Production still requires its own final plan/pins, actual different-model review and fresh restricted reader contexts. A model cache hit or a completed engineering job does not satisfy those requirements. No target seed, map, input bundle, preparation branch or solver claim has been created by this source review.
