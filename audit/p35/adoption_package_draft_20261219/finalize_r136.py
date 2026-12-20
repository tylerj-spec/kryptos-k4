#!/usr/bin/env python3
"""Write the operative r136 adoption records in their required commit order (Claude, 19 Dec 2026).

Each step reads only merged Git evidence and writes one record. Commit each result before the next step.

  storage  EVIDENCE_COMMIT          r136/custody/STORAGE_ARRANGEMENT.json (owner_device_folder)
  plan     STORAGE_COMMIT           audit/p35/adoption_20261219/PRODUCTION_PLAN.json
  source   PLAN_COMMIT              audit/p35/adoption_20261219/SOURCE_MANIFEST.json (22 solver pins, adapters, plan)
  core     QA_COMMIT SOURCE_COMMIT ROSTER_COMMIT GATE_COMMIT
                                    prints the readiness core and its SHA-256 for Tyler's review (writes CORE.json here)
  readiness REVIEW_COMMIT           audit/p35/adoption_20261219/READINESS.json = core + independent_review

Reads no K4 ciphertext, candidate, private custody or clue-reference content.
"""
import json
import os
import sys
from pathlib import Path

import build_package as B

A, C, P = B.A, B.C, B.P
ROOT = B.ROOT
RND = os.environ.get("P35_ROUND", "r136")  # r137 = attempt 2
EVIDENCE = f"{RND}/custody/DEVICE_FOLDER_RECEIPT.json"
STORAGE = f"{RND}/custody/STORAGE_ARRANGEMENT.json"
PLAN = "audit/p35/adoption_20261219/PRODUCTION_PLAN.json"
SOURCE = "audit/p35/adoption_20261219/SOURCE_MANIFEST.json"
READINESS = "audit/p35/adoption_20261219/READINESS.json"
ROSTER = os.environ.get("P35_ROSTER", f"{RND}/readers/READER_ROSTER.json")  # r137 reuses r136's roster
REVIEW = "audit/p35/adoption_20261219/ADOPTION_REVIEW.json"
BUILDER = {"kind": "model", "identity": "Claude Opus 5.5", "version": "claude-opus-5-5 (Claude Code session, 19 Dec 2026)"}
CORE_FILE = Path(__file__).resolve().parent / f"CORE_{RND}.json"


def head():
    return B.LocalReader("HEAD").run("rev-parse", "HEAD").strip()


def write(path, doc):
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / path).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"wrote": path, "sha256": P.file_sha(ROOT / path)}))


def storage(evidence_commit):
    reader = B.LocalReader(head())
    evidence_ref = B.ref(reader, evidence_commit, EVIDENCE)
    evidence = json.loads(reader.read_at(evidence_commit, EVIDENCE))
    write(STORAGE, {
        "schema": "p35-private-storage-arrangement-v1", "provider": "owner_device_folder",
        "retention_rule": "THROUGH_BOTH_REVIEW_FREEZES_AND_LATER_REVEAL",
        "owner": "Tyler McGovern", "custodian": BUILDER,
        "folder": evidence["folder"], "reach": "Claude desktop-app link to Tyler's computer (device bridge)",
        "private_folder_receipt_sha256": evidence["raw_stdout_sha256"],
        "operational_evidence": evidence_ref,
        "save_method": ("The prepared private custody file is copied byte for byte from the custodian workspace into the "
                        "folder with the bridge's file commit, never opened, printed or summarised."),
        "readback_method": "sha256sum and byte count of the saved file, run on Tyler's computer through the bridge.",
        "escrow_identities": {
            "private_save_receipt_sha256": "SHA-256 of the canonical JSON result of the bridge file commit",
            "file_identity_sha256": "SHA-256 of canonical JSON {folder, file name, device inode}",
            "version_identity_sha256": "SHA-256 of canonical JSON {size, mtime in seconds} read back after the save"},
        "access_rule": "Nobody opens the placement before the reveal phase; the file is read again only to reveal it."})


def plan(storage_commit):
    reader = B.LocalReader(head())
    draft = json.loads((Path(__file__).resolve().parent / "PRODUCTION_PLAN_DRAFT.json").read_text().replace("r136", RND))
    adapters = {path: P.file_sha(ROOT / path) for path in B.ADAPTERS}
    draft["custody_storage"] = B.ref(reader, storage_commit, STORAGE)
    draft["evaluation"]["score_recount_source"]["sha256"] = adapters["audit/p35/score_recount_20261219/score_recount.py"]
    draft["evaluation"]["w_diagnostic_source"]["sha256"] = adapters["audit/p35/adoption_20261219/w_diagnostic.py"]
    write(PLAN, draft)


def source(plan_commit):
    reader = B.LocalReader(head())
    draft = json.loads((Path(__file__).resolve().parent / "SOURCE_MANIFEST_DRAFT.json").read_text())
    adapters = {path: P.file_sha(ROOT / path) for path in B.ADAPTERS}
    adapters[PLAN] = B.ref(reader, plan_commit, PLAN)["sha256"]
    for path, value in draft["solver_files"].items():
        assert P.digest(reader.read_at("HEAD", path)) == value, path
    write(SOURCE, {"schema": "p35-adopted-source-manifest-v1", "solver_files": draft["solver_files"],
                   "adapter_files": adapters, "target_identity": A.TARGET_IDENTITY})


def core(qa_commit, source_commit, roster_commit, gate_commit):
    reader = B.LocalReader(head())
    qa_ref = B.ref(reader, qa_commit, f"{RND}/QA_MANIFEST.json")
    qa = json.loads(reader.read_at(qa_commit, f"{RND}/QA_MANIFEST.json"))
    registration = B.ref(reader, qa["preregistration_commit"], qa["preregistration_path"])
    runtime = json.loads((Path(__file__).resolve().parent / "RUNTIME_DRAFT.json").read_text())
    assert all(runtime["admission_checks"].values())
    doc = {"schema": A.SCHEMA, "state": "ADOPTED", "round": RND, "authority": "D-8", "builder": BUILDER,
           "registration": registration, "qa": qa_ref, "source_manifest": B.ref(reader, source_commit, SOURCE),
           "gate_docket": B.ref(reader, gate_commit, f"{RND}/GATE_DOCKET.json"),
           "reader_roster": B.ref(reader, roster_commit, ROSTER), "runtime": runtime["runtime"]}
    CORE_FILE.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"readiness_core_sha256": P.digest(P.encode(doc)), "core_file": str(CORE_FILE)}))


def readiness(review_commit):
    reader = B.LocalReader(head())
    doc = json.loads(CORE_FILE.read_text())
    review = json.loads(reader.read_at(review_commit, REVIEW))
    assert review["reviewed_readiness_core_sha256"] == P.digest(P.encode(doc))
    doc["independent_review"] = B.ref(reader, review_commit, REVIEW)
    write(READINESS, doc)


if __name__ == "__main__":
    step, args = sys.argv[1], sys.argv[2:]
    {"storage": storage, "plan": plan, "source": source, "core": core, "readiness": readiness}[step](*args)
