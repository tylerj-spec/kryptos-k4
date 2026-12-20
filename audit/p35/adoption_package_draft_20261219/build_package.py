#!/usr/bin/env python3
"""Assemble the computable parts of the P35 adoption package from merged repository evidence (Claude, 19 Dec 2026).

DRAFT. Writes nothing to the fixed operative paths (READINESS.json, PRODUCTION_PLAN.json, rNNN/...). Every evidence
reference is a real {path, commit, sha256} read from Git at EVIDENCE_COMMIT. Items only ChatGPT or Tyler can supply
(Library custody arrangement, reader access receipts, the independent adoption review) are written as explicit
MISSING markers, never invented. Reads no K4 ciphertext, candidate, clue reference content or private material.

  python3 -I audit/p35/adoption_package_draft_20261219/build_package.py EVIDENCE_COMMIT ROUND OUT_DIR
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "audit/p35/adoption_20261219"))
import admission as A  # noqa: E402
import production_contract as C  # noqa: E402

P = A.P
MISSING = "MISSING"


class LocalReader:
    def __init__(self, main):
        self.main = main

    def read_at(self, commit, path):
        return subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{path}"], capture_output=True, check=True).stdout

    def ancestor(self, older, newer):
        if subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", older, newer]).returncode:
            raise ValueError(f"{older} is not an ancestor of {newer}")

    def run(self, *args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def ref(reader, commit, path):
    return {"path": path, "commit": commit, "sha256": P.digest(reader.read_at(commit, path))}


ADAPTERS = ["audit/p35/adoption_20261219/admission.py", "audit/p35/adoption_20261219/production.py",
            "audit/p35/adoption_20261219/production_contract.py", "audit/p35/adoption_20261219/postfreeze.py",
            "audit/p35/adoption_20261219/workflow_entry.py", "audit/p35/adoption_20261219/w_diagnostic.py",
            "audit/p35/launcher/launch.py", "audit/p35/launcher/materialize_runtime.py",
            "audit/p35/launcher/requirements.txt", "audit/p35/draft_implementation/p35_pipeline.py",
            "audit/p35/draft_implementation/p35_reference.py", "audit/p35/score_recount_20261219/score_recount.py",
            ".github/workflows/p35-production.yml", ".github/workflows/p35-evidence-transport.yml"]


def main():
    commit, rnd, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    reader = LocalReader(commit)
    out.mkdir(parents=True, exist_ok=True)
    # Solver pins: exactly the frozen protocol (22 paths), as check_source_manifest requires.
    protocol = reader.read_at(commit, "audit/p33/PROTOCOL.sha256")
    assert P.digest(protocol) == P.PROTOCOL_SHA
    solver = {}
    for line in protocol.decode().splitlines():
        value, path = line.split(maxsplit=1)
        solver[path.lstrip("*")] = value
    solver["audit/p33/PROTOCOL.sha256"] = P.PROTOCOL_SHA
    assert P.digest(("\n".join(sorted(solver)) + "\n").encode()) == P.PATHS_SHA
    for path, value in solver.items():
        assert P.digest(reader.read_at(commit, path)) == value, path
    adapters = {path: P.file_sha(ROOT / path) for path in ADAPTERS}
    source = {"schema": "p35-adopted-source-manifest-v1", "solver_files": solver,
              "adapter_files": {**adapters, A.ADMISSION_PATH: adapters[A.ADMISSION_PATH],
                                "audit/p35/adoption_20261219/PRODUCTION_PLAN.json": MISSING + ": pin after the plan is final"},
              "target_identity": A.TARGET_IDENTITY}
    # Runtime: the preserved image and its merged evidence; checked with admission's own runtime conditions.
    runtime = {"image_id": "sha256:dd9f369d31ca23a87091d1132c951b675a747a81fd5c6096ce730cf2daa486ac",
               "image_materialization_evidence": ref(reader, commit, "audit/p35/launcher/runtime_50516852099/STORAGE_RECEIPT.json"),
               "base_repository_digest": "python@sha256:239247b4474bd06f64928957080b8b3f0e6b889288c1d1c9cbe77ad489628254",
               "python_version": "3.11.18", "numpy_version": "2.2.6", "model_sha256": P.MODEL_SHA, "workers": 4,
               "smoke_evidence": ref(reader, commit, "audit/p35/launcher/runtime_50516852099/p35-runtime-public-replay/SMOKE_RECEIPT.json"),
               "fault_probe_evidence": ref(reader, commit, "audit/p35/launcher/evidence_50515110023/p35-deployment-controls/ENGINEERING_RESULT.json")}
    smoke = A.merged_json(reader, runtime["smoke_evidence"])
    faults = A.merged_json(reader, runtime["fault_probe_evidence"])
    material = A.merged_json(reader, runtime["image_materialization_evidence"])
    preservation = A.merged_json(reader, material["preservation_attestation"])
    checks = {
        "smoke": smoke["schema"] == "p35-single-public-fixture-replay-v1" and smoke["status"] == "COMPLETE"
                 and smoke["fixture_id"] == "C0051" and smoke["target_executed"] is False
                 and smoke["image"]["id"] == runtime["image_id"] and smoke["truth_or_seed_read"] is False
                 and smoke["worker_count"] == 4 and smoke["boundary"]["all_ok"] is True
                 and smoke["boundary"]["python"] == runtime["python_version"]
                 and smoke["boundary"]["numpy"] == runtime["numpy_version"]
                 and smoke["image_build"]["base_repository_digest_used_in_from"] == runtime["base_repository_digest"]
                 and smoke["staging"]["model_sha256"] == P.MODEL_SHA
                 and smoke["staging"]["source_protocol_sha256"] == P.PROTOCOL_SHA
                 and smoke["staging"]["source_path_list_sha256"] == P.PATHS_SHA,
        "faults": faults.get("all_ok") is True and set(faults["cases"]) == {"wall", "cpu", "memory"}
                  and all(r.get("all_ok") is True and r.get("surviving_group_members") == [] for r in faults["cases"].values()),
        "materialization": material["schema"] == "p35-runtime-storage-v1" and material["image_id"] == runtime["image_id"],
        "preservation": preservation.get("schema") == "p35-preserved-runtime-attestation-v1"
                        and preservation.get("status") == "READY_FOR_INDEPENDENT_ADOPTION_REVIEW"
                        and preservation.get("image_id") == runtime["image_id"]
                        and preservation.get("archive_sha256") == material["archive_sha256"]
                        and preservation.get("base") == runtime["base_repository_digest"]
                        and preservation.get("complete_public_replay") is True
                        and preservation.get("target_executed") is False
                        and preservation.get("public_replay_receipt_sha256") == runtime["smoke_evidence"]["sha256"]}
    # Existing scientific entry gates, each with merged evidence.
    ev = lambda p: ref(reader, commit, p)  # noqa: E731
    gates = {"schema": "p35-existing-gates-v1", **{key: True for key in A.GATE_FIELDS}, "evidence": [
        ev("audit/reviews/p33_chatgpt_20261219/post_reveal/AGGREGATE_REVIEW.md"),
        ev("audit/reviews/p33_chatgpt_20261219/post_reveal/frozen_a1_evaluation.json"),
        ev("audit/reviews/p33_chatgpt_20261219/post_reveal/a1_overlap.json"),
        ev("audit/reviews/p33_chatgpt_20261219/post_reveal/frozen_x2_score.json"),
        ev("audit/p35/claude_review_20261219/X2_WHOLETEXT_CHECK.md"),
        ev("audit/reviews/P35_CHATGPT_DEPLOYMENT_REVIEW_20261219.md"),
        ev("audit/reviews/P35_CLAUDE_REVIEW_20261219.md")]}
    # Production plan: fixed allocations from the docket; the Library arrangement is ChatGPT's to supply.
    budgets = dict(zip(C.PHASES, (120, 480, 600, 60, 60, 180, 300)))
    plan = {"schema": "p35-production-plan-v1", "scope": A.SCOPE, "round": rnd,
            "workflow": {"path": ".github/workflows/p35-production.yml", "id": 460627468, "repository_id": 1430106958,
                         "event": "push", "launch_job": {"id": "production", "name": "P35 production"}},
            "phases": {name: {"resource_budget": {"max_wall_seconds": b, "max_cpu_seconds": b, "max_ram_mb": 2048},
                              "workers": 1, "retries": 0,
                              "adapter": "audit/p35/adoption_20261219/" + ("production.py" if name in {"prepare", "preflight"} else "postfreeze.py"),
                              "receipt_path": f"{rnd}/phases/{name}/PHASE_RESULT.json"} for name, b in budgets.items()},
            "custody_storage": MISSING + ": ChatGPT's merged p35-private-storage-arrangement-v1 reference (owner_chatgpt_library)",
            "custody_commitment_path": f"{rnd}/custody/CUSTODY_COMMITMENT.json",
            "escrow_receipt_path": f"{rnd}/custody/ESCROW_RECEIPT.json",
            "evaluation": {"schema": "p35-postfreeze-contract-v1",
                           "paths": {name: f"{rnd}/evaluation/{name.upper()}.json" for name in sorted(C.EVALUATION_PATHS)},
                           "score_recount_source": {"path": "audit/p35/score_recount_20261219/score_recount.py",
                                                    "sha256": adapters["audit/p35/score_recount_20261219/score_recount.py"]},
                           "w_diagnostic_source": {"path": "audit/p35/adoption_20261219/w_diagnostic.py",
                                                   "sha256": adapters["audit/p35/adoption_20261219/w_diagnostic.py"]},
                           "clue_reference": {**ref(reader, commit, "r42/sealed/reveal.py"), "format": "python_literal_positions",
                                              "symbol": "CLUES", "index_base": 0}}}
    assert sum(b for b in budgets.values()) == 1800
    qa = {"schema": "k4-qa-v2", "mode": "blind", "stage": "preregistered",
          "hypothesis": "Exploratory: the unchanged P33 v2 search reads K4 as plaintext autokey (O3: AZ or KRYPTOS tableau, "
                        "VIG/VARB/BEAU, lag 24-33, free primer) with one confident, whole-text-readable primary that beats "
                        "all but at most one of 200 identical-search shuffles.",
          "not_excluded": "A negative excludes nothing: not O3, not its keys, lags, alphabets, feedback laws or error-bearing "
                          "variants; the search is heuristic and the family choice is crib-conditioned (P37).",
          "preregistration_path": f"{rnd}/PREREGISTRATION.md", "preregistration_commit": MISSING,
          "preregistration_sha256": MISSING, "synthetic_gate_path": MISSING + ": merged gate docket path",
          "gate_verdict": "GO", "resource_budget": A.SOLVE_BUDGET,
          "solver_inputs": sorted(solver) + ["/in/challenges.json (201 prepared inputs)", "/model/lm6.bin (b1a2a3c7...)"]}
    readiness_core = {"schema": A.SCHEMA, "state": "ADOPTED", "round": rnd, "authority": "D-8",
                      "builder": {"kind": "model", "identity": MISSING + ": builder model identity", "version": MISSING},
                      "registration": MISSING, "qa": MISSING, "source_manifest": MISSING, "gate_docket": MISSING,
                      "reader_roster": MISSING + ": needs Tyler's two reader access receipts", "runtime": runtime}
    reader_template = {"schema": "p35-reader-access-v1", "reader_id": "READER_1 or READER_2",
                       "identity": {"kind": "model", "identity": "exact model name shown in the chat", "version": "as shown"},
                       "context_mode": "fresh_no_history", "tools_attached": [],
                       **{key: False for key in sorted(A.ACCESS_DENIALS)},
                       "provider_or_delivery_mechanism": "claude.ai incognito chat / ChatGPT Temporary Chat, pasted by Tyler",
                       "delivery_configuration_sha256": "sha256 of the exact settings text recorded with the screenshot",
                       "prior_exposure_disclosure": "Model training includes public Kryptos material, including the published "
                                                    "K4 clue words; no project history, memory, repository or target access.",
                       "operational_evidence": "{path, commit, sha256} of the committed screenshot"}
    files = {"SOURCE_MANIFEST_DRAFT.json": source, "RUNTIME_DRAFT.json": {"runtime": runtime, "admission_checks": checks},
             "GATES_DRAFT.json": gates, "PRODUCTION_PLAN_DRAFT.json": plan, "QA_MANIFEST_DRAFT.json": qa,
             "READINESS_CORE_DRAFT.json": readiness_core, "READER_ACCESS_TEMPLATE.json": reader_template}
    for name, doc in files.items():
        (out / name).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"evidence_commit": commit, "round": rnd, "runtime_checks": checks,
                      "adapters_pinned": len(adapters), "solver_files": len(solver)}))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
