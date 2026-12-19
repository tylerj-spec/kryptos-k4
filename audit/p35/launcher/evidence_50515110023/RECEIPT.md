# Corrected deployment controls — hosted evidence, 19 December 2026

Affected ledger IDs: none.

Validation: GitHub Actions run [50515110023](https://github.com/tylerj-spec/kryptos-k4/actions/runs/50515110023), job 155867746711, at source commit `66866fc6ea4fb96aad8d1b7bcf91d45f2a59211c`, completed successfully. Artifact 17320686688 was downloaded through the connector and its complete ZIP SHA-256 independently checked: `1c1ef8e5a00ea69cf59d680e68d82cb828fdf969f87bd1eb07806beb6d01b773` (33,811 bytes). The JSON files retained here are unchanged extracts from that artifact.

Independent review: ChatGPT checked the actual recorded boundaries, failure reasons and absence of surviving workers. These are engineering controls of the ChatGPT corrections to Claude's launcher. Claude's reciprocal review of those corrections remains required before target adoption.

Ten unit controls passed. In each actual Docker test, the runtime was Python 3.11.18 / NumPy 2.2.6, UID 1001, only the loopback network interface, and the required read-only mounts. The source/monitor/inputs/model had no writable parent alias. Output was initially empty and separately writable. The exact same immutable image ID was used: `sha256:f1884211384edc1173d51b90eac6a8300c749eaf013490215ccc2c49fdcacd35`.

| Deliberate violation | Observed termination | Sampled aggregate peak RSS | Live workers after termination |
| --- | --- | ---: | ---: |
| One-second wall limit | INCOMPLETE, wall budget exceeded at 1.004 s | 32.3 MiB | 0 |
| One-second aggregate CPU limit | INCOMPLETE, 1.240 CPU s at 1.254 wall s | 32.6 MiB | 0 |
| 256-MiB aggregate memory limit, two allocating children | INCOMPLETE, 368.8 MiB observed at 0.253 wall s | 368.8 MiB | 0 |

The monitor samples every 0.25 seconds; these observed overshoots are reported without claiming instantaneous enforcement. Its process-group aggregate measurements and per-process address-space limit have their existing documented semantics. Docker supplies additional container resource limits.

This fixture deliberately used a dummy model and no optimizer or ciphertext. It demonstrates the corrected filesystem/network/runtime controls and child-process termination. It is not a real-model reproduction, synthetic recovery gate, target readiness record, cryptographic result or K4 attempt. The original 201-input demonstration remains a separate job and is not rerun here. One revealed fixture through the corrected real-model runtime is still required.

The image ID identifies the built image on that runner; no registry digest was returned. It does not invent a portable final target image or base-image pin. Final adoption must supply the actual immutable deployment chain and all remaining custody/reviewer/QA gates.
