#!/usr/bin/env python3
"""P35 adoption evidence checks and a create-only remote attempt claim.

This component cannot prepare target inputs, launch a solver, reveal custody or
load published letters. The only CLI command is a read-only readiness check.
Future reviewed launch integration must call claim_once immediately before its
sole worker start. No claim or target action is performed by importing this file.
"""
import argparse
import datetime
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import sys
import urllib.error
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "audit/p35/draft_implementation"))
import p35_pipeline as P
import p35_reference as R

REPOSITORY = "tylerj-spec/kryptos-k4"
API_ROOT = "https://api.github.com/repos/" + REPOSITORY
SCHEMA = "p35-adoption-readiness-v1"
SCOPE = "P35_EXPLORATORY_ADOPTION"
ADMISSION_PATH = "audit/p35/adoption_20261219/admission.py"
# Attempt 2 (r137): attempt 1 (r136) consumed its sole tags and stopped INCOMPLETE at the aggregate CPU budget
# (run 50566202882, no output). Tyler approves the amended budget with the r137 readiness core.
ATTEMPT = 2
ATTEMPT_TAG = "p35-frozen-p33-exploratory-v1-attempt-" + str(ATTEMPT)
TARGET_IDENTITY = {"path": "r39/ic_gate/k4_ciphertext.txt", "file_sha256": P.CANONICAL_SOURCE_SHA,
                   "normalized_sha256": "eea813570c7f1fd3b34674e47b5c3da8948026f5cefee612a0b38ffaa515ceab"}
REF_FIELDS = {"path", "commit", "sha256"}
CORE_FIELDS = {"schema", "state", "round", "authority", "builder", "registration", "qa",
               "source_manifest", "gate_docket", "reader_roster", "runtime"}
GATE_FIELDS = {"p33_original_pooled_and_o3_pass", "p33_chronology_and_overlap_complete",
               "p38_whole_text_risk_review_accepted", "p33_p34_scoped_review_complete"}
ACCESS_DENIALS = {"repository_access", "browser_or_network_tools", "ciphertext_features_scores_keys_access",
                  "custody_seed_or_map_access", "known_letter_access"}
# Amended for attempt 2: wall 16,200 s and 64,800 aggregate CPU-s (4 workers x wall). The frozen P33 per-case cap of
# 300 CPU-s already bounds any interpretable run at 201 x 300 = 60,300 CPU-s, so this cap cannot cut one off.
# Attempt 1 used 7,200 / 21,600 and was stopped at 21,600 CPU-s.
SOLVE_BUDGET = {"max_wall_seconds": 16200, "max_cpu_seconds": 64800, "max_ram_mb": 12288}
# The QA manifest carries the solve budget plus the two integer fields the repository guardrail
# (audit/check_guardrails.py check_budget) requires: 201 inputs and no retries. Found 19 Dec 2026 by Claude when the
# real r136 QA failed CI; an exact SOLVE_BUDGET match could never pass the guardrail.
QA_BUDGET = {**SOLVE_BUDGET, "max_candidates": 201, "max_retries": 0}
# p35_pipeline.py is publication-pinned (draft_implementation/PUBLICATION_CHECKS.sha256) and keeps attempt 1's
# 7,200 / 21,600 BUDGET. Its validate_resources() reads the module-level BUDGET when called, so every P35 adapter
# (all import this module) checks solver resource logs against the amended solve budget.
P.BUDGET = dict(SOLVE_BUDGET)


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identifier(value):
    require(isinstance(value, str) and value.strip()
            and value.strip().casefold() not in {"todo", "tbd", "pending", "placeholder", "unknown", "unassigned"},
            "an actual identifier is required")
    return value


def hex_value(value, n):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{" + str(n) + r"}", value),
            "invalid hexadecimal identity")
    return value


def relative_path(path):
    require(isinstance(path, str), "path must be a string")
    p = PurePosixPath(path)
    require(not p.is_absolute() and p.parts and "\\" not in path and ":" not in path
            and all(part not in {"", ".", ".."} for part in path.split("/"))
            and not any(ord(character) < 32 for character in path), "unsafe evidence path")
    return path


def reference(value):
    require(isinstance(value, dict) and set(value) == REF_FIELDS, "invalid evidence reference fields")
    relative_path(value["path"])
    hex_value(value["commit"], 40)
    hex_value(value["sha256"], 64)
    return value


class Github:
    """Fixed repository and HTTPS API; no update/delete/force-reference operation.

    Read-only checking can use public access. Publishing the reserved claim needs
    the existing workflow's explicit Contents:write capability and GITHUB_TOKEN.
    Tokens and response bodies are never logged by this client.
    """
    def __init__(self):
        self._token = os.environ.get("GITHUB_TOKEN")

    def request(self, method, suffix, body=None, allow_404=False):
        require(method in {"GET", "POST"}, "unsupported GitHub method")
        allowed_get = suffix in {"/git/ref/heads/main", "/git/ref/tags/" + ATTEMPT_TAG}
        allowed_post = suffix in {"/git/blobs", "/git/trees", "/git/commits", "/git/refs"}
        require(allowed_get if method == "GET" else allowed_post, "endpoint outside admission/claim scope")
        require(method == "GET" or self._token, "write capability is unavailable; no attempt may start")
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2026-03-10",
                   "User-Agent": "Kryptos-P35-admission"}
        if self._token:
            headers["Authorization"] = "Bearer " + self._token
        data = P.encode(body) if body is not None else None
        if data is not None:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(API_ROOT + suffix, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return P.parse(response.read())
        except urllib.error.HTTPError as exc:
            if allow_404 and exc.code == 404:
                return None
            raise RuntimeError(f"GitHub {method} {suffix} returned HTTP {exc.code}; no automatic retry") from None

    def live_main(self):
        ref = self.request("GET", "/git/ref/heads/main")
        require(ref.get("ref") == "refs/heads/main" and ref["object"]["type"] == "commit",
                "live main response is not the expected commit reference")
        return hex_value(ref["object"]["sha"], 40)


def merged_blob(reader, ref, current=False):
    reference(ref)
    reader.ancestor(ref["commit"], reader.main)
    raw = reader.read_at(ref["commit"], ref["path"])
    require(P.digest(raw) == ref["sha256"], "committed evidence hash mismatch: " + ref["path"])
    if current:
        require(P.digest(reader.read_at(reader.main, ref["path"])) == ref["sha256"],
                "operative evidence differs on current main: " + ref["path"])
    return raw


def merged_json(reader, ref, current=False):
    doc = P.parse(merged_blob(reader, ref, current))
    require(isinstance(doc, dict), "evidence must be a JSON object")
    return doc


def identity(value):
    require(isinstance(value, dict) and set(value) == {"kind", "identity", "version"}, "invalid identity fields")
    require(value["kind"] in {"model", "person"}, "identity must name a model or person")
    identifier(value["identity"])
    identifier(value["version"])
    return value["kind"], value["identity"].strip().casefold()


def check_roster(reader, roster):
    require(set(roster) == {"schema", "builder", "reviewers"}
            and roster.get("schema") == "p35-reader-roster-v1", "reader roster schema mismatch")
    builder = identity(roster["builder"])
    reviewers = roster.get("reviewers")
    require(isinstance(reviewers, list) and len(reviewers) == 2, "exactly two fixed readers required")
    ids, identities = set(), set()
    for reviewer in reviewers:
        require(set(reviewer) == {"reader_id", "identity", "independence_basis", "access_receipt"},
                "unexpected or missing reader fields")
        ids.add(identifier(reviewer["reader_id"]))
        declared = identity(reviewer["identity"])
        identities.add(declared)
        identifier(reviewer["independence_basis"])
        access = merged_json(reader, reviewer["access_receipt"], current=True)
        require(access.get("schema") == "p35-reader-access-v1"
                and access.get("reader_id") == reviewer["reader_id"]
                and access.get("identity") == reviewer["identity"], "reader access receipt identity mismatch")
        require(access.get("context_mode") == "fresh_no_history" and access.get("tools_attached") == []
                and all(access.get(key) is False for key in ACCESS_DENIALS), "reader access is not restricted")
        identifier(access.get("provider_or_delivery_mechanism"))
        hex_value(access.get("delivery_configuration_sha256"), 64)
        require(isinstance(access.get("prior_exposure_disclosure"), str)
                and bool(access["prior_exposure_disclosure"].strip()), "reader exposure disclosure missing")
        # A committed, externally checked operational receipt is evidence, not
        # something this schema validator can authenticate by itself.
        merged_blob(reader, access["operational_evidence"])
    require(len(ids) == len(identities) == 2 and any(value != builder for value in identities),
            "same-model subsidiary contexts do not supply two independent readers")


def check_source_manifest(reader, ref):
    doc = merged_json(reader, ref, current=True)
    require(set(doc) == {"schema", "solver_files", "adapter_files", "target_identity"}
            and doc.get("schema") == "p35-adopted-source-manifest-v1", "source manifest schema mismatch")
    require(doc["target_identity"] == TARGET_IDENTITY, "published source identity pins changed")
    protocol = reader.read_at(ref["commit"], "audit/p33/PROTOCOL.sha256")
    require(P.digest(protocol) == P.PROTOCOL_SHA, "frozen P33 protocol changed")
    pins = {}
    for line in protocol.decode("ascii").splitlines():
        value, path = line.split(maxsplit=1)
        path = path.lstrip("*")
        require(path not in pins, "duplicate original protocol entry")
        pins[relative_path(path)] = hex_value(value, 64)
    require(len(pins) == 21, "wrong original protocol count")
    pins["audit/p33/PROTOCOL.sha256"] = P.PROTOCOL_SHA
    require(doc.get("solver_files") == pins, "solver allowlist/content pins changed")
    require(P.digest(("\n".join(sorted(pins)) + "\n").encode("ascii")) == P.PATHS_SHA,
            "22-path allowlist hash mismatch")
    adapters = doc.get("adapter_files")
    require(isinstance(adapters, dict) and bool(adapters), "actual adapter pins required")
    mandatory = {ADMISSION_PATH, "audit/p35/launcher/launch.py",
                 "audit/p35/draft_implementation/p35_pipeline.py", "audit/p35/draft_implementation/p35_reference.py",
                 "audit/p35/score_recount_20261219/score_recount.py"}
    require(mandatory <= set(adapters), "adoption/source/recount pins incomplete")
    for path, value in {**pins, **adapters}.items():
        relative_path(path)
        hex_value(value, 64)
        if path in adapters:
            require(path.startswith("audit/p35/") or path.startswith(".github/workflows/p35-"),
                    "adapter path is outside the reviewed P35 code tree")
            require(P.file_sha(ROOT / path) == value, "executed local adapter differs from approved source")
        require(P.digest(reader.read_at(ref["commit"], path)) == value, "source file differs from committed pin")
        require(P.digest(reader.read_at(reader.main, path)) == value, "approved source differs on current main")
    return doc


def check_readiness(reader, readiness_ref):
    require(not reader.run("ls-tree", "--name-only", reader.main, "--", "audit/SEARCH_HOLD.md").strip(),
            "the repository search hold is active")
    ready = merged_json(reader, readiness_ref, current=True)
    require(set(ready) == CORE_FIELDS | {"independent_review"}, "readiness fields incomplete or unexpected")
    require(ready["schema"] == SCHEMA and ready["state"] == "ADOPTED" and ready["authority"] == "D-8",
            "only actual adopted evidence can pass admission")
    require(re.fullmatch(r"r[1-9][0-9]*", ready["round"]), "reserved round number required")
    builder = identity(ready["builder"])
    registration = merged_blob(reader, ready["registration"], current=True)
    require(ready["registration"]["path"] == ready["round"] + "/PREREGISTRATION.md" and registration.strip(),
            "the round's own final registration is required")
    qa = merged_json(reader, ready["qa"], current=True)
    require(ready["qa"]["path"] == ready["round"] + "/QA_MANIFEST.json"
            and qa.get("schema") == "k4-qa-v2" and qa.get("mode") == "blind"
            and qa.get("stage") in {"preregistered", "gate"}, "QA schema/stage/scope mismatch")
    require(qa.get("preregistration_path") == ready["registration"]["path"]
            and qa.get("preregistration_commit") == ready["registration"]["commit"]
            and qa.get("preregistration_sha256") == ready["registration"]["sha256"], "QA registration linkage mismatch")
    require(qa.get("resource_budget") == QA_BUDGET and qa.get("gate_verdict") == "GO", "QA budget or gate not ready")
    require(qa.get("solver_inputs") and isinstance(qa["solver_inputs"], list), "QA input allowlist missing")
    require(len(qa["solver_inputs"]) == len(set(qa["solver_inputs"])), "duplicate QA input allowlist entry")
    for path in qa["solver_inputs"]:
        relative_path(path)
    for key in ("hypothesis", "not_excluded"):
        require(isinstance(qa.get(key), str) and len(qa[key].strip()) >= 15, "concrete QA " + key + " required")
    reader.ancestor(ready["registration"]["commit"], ready["qa"]["commit"])
    require(ready["registration"]["commit"] != ready["qa"]["commit"], "QA must bind an earlier registration commit")
    gate = merged_json(reader, ready["gate_docket"])
    require(gate.get("schema") == "p35-existing-gates-v1" and all(gate.get(key) is True for key in GATE_FIELDS),
            "existing scientific entry conditions are incomplete")
    require(isinstance(gate.get("evidence"), list) and len(gate["evidence"]) > 0, "gate evidence references required")
    for ref in gate["evidence"]:
        merged_blob(reader, ref)
    require(qa.get("synthetic_gate_path") == ready["gate_docket"]["path"], "QA must point to this gate docket")
    sources = check_source_manifest(reader, ready["source_manifest"])
    roster = merged_json(reader, ready["reader_roster"], current=True)
    require(roster.get("builder") == ready["builder"], "builder/reader roster mismatch")
    check_roster(reader, roster)
    runtime = ready["runtime"]
    require(set(runtime) == {"image_id", "image_materialization_evidence", "base_repository_digest",
                             "python_version", "numpy_version", "model_sha256", "workers", "smoke_evidence",
                             "fault_probe_evidence"}, "actual runtime pins and evidence required")
    require(re.fullmatch(r"sha256:[0-9a-f]{64}", runtime["image_id"]), "immutable runtime image ID required")
    require(re.fullmatch(r".+@sha256:[0-9a-f]{64}", runtime["base_repository_digest"]), "immutable base digest required")
    require(re.fullmatch(r"3\.11\.[0-9]+", runtime["python_version"]) and runtime["numpy_version"] == "2.2.6"
            and runtime["model_sha256"] == P.MODEL_SHA and runtime["workers"] == 4, "runtime/model/workers mismatch")
    smoke = merged_json(reader, runtime["smoke_evidence"])
    require(smoke.get("schema") == "p35-single-public-fixture-replay-v1"
            and smoke.get("status") == "COMPLETE" and smoke.get("fixture_id") == "C0051"
            and smoke.get("target_executed") is False and smoke["image"]["id"] == runtime["image_id"]
            and smoke.get("truth_or_seed_read") is False and smoke.get("worker_count") == 4
            and smoke["boundary"]["all_ok"] is True
            and smoke["boundary"]["python"] == runtime["python_version"]
            and smoke["boundary"]["numpy"] == runtime["numpy_version"]
            and smoke["image_build"]["base_repository_digest_used_in_from"] == runtime["base_repository_digest"]
            and smoke["staging"]["model_sha256"] == P.MODEL_SHA
            and smoke["staging"]["source_protocol_sha256"] == P.PROTOCOL_SHA
            and smoke["staging"]["source_path_list_sha256"] == P.PATHS_SHA,
            "runtime does not match completed public smoke")
    faults = merged_json(reader, runtime["fault_probe_evidence"])
    require(faults.get("all_ok") is True and set(faults.get("cases", {})) == {"wall", "cpu", "memory"}
            and all(row.get("all_ok") is True and row.get("surviving_group_members") == []
                    for row in faults["cases"].values()), "resource fault/cleanup evidence incomplete")
    material = merged_json(reader, runtime["image_materialization_evidence"])
    require(set(material) == {"schema", "image_id", "archive_sha256", "archive_bytes", "artifact_id",
                              "artifact_sha256", "artifact_member", "locator", "preservation_attestation"}
            and material.get("schema") == "p35-runtime-storage-v1" and material.get("image_id") == runtime["image_id"],
            "tested runtime image must be durably retrievable")
    hex_value(material.get("archive_sha256"), 64)
    hex_value(material.get("artifact_sha256"), 64)
    require(type(material["archive_bytes"]) is int and material["archive_bytes"] > 0
            and type(material["artifact_id"]) is int and material["artifact_id"] > 0, "actual uploaded artifact identity required")
    relative_path(material["artifact_member"])
    identifier(material.get("locator"))
    preservation = merged_json(reader, material["preservation_attestation"])
    require(preservation.get("schema") == "p35-preserved-runtime-attestation-v1"
            and preservation.get("status") == "READY_FOR_INDEPENDENT_ADOPTION_REVIEW"
            and preservation.get("image_id") == runtime["image_id"]
            and preservation.get("archive_sha256") == material["archive_sha256"]
            and preservation.get("archive_bytes") == material["archive_bytes"]
            and preservation.get("base") == runtime["base_repository_digest"]
            and preservation.get("complete_public_replay") is True
            and preservation.get("target_executed") is False
            and preservation.get("public_replay_fixture") == "C0051"
            and preservation.get("public_replay_receipt_sha256") == runtime["smoke_evidence"]["sha256"],
            "preserved runtime is not the tested immutable image")
    core = {key: value for key, value in ready.items() if key != "independent_review"}
    review = merged_json(reader, ready["independent_review"], current=True)
    require(review.get("schema") == "p35-adoption-review-v1" and review.get("verdict") == "APPROVE_SCOPED_ADOPTION",
            "independent adoption review is not complete")
    require(identity(review["reviewer"]) != builder, "the builder cannot supply its own independent review")
    require(review.get("reviewed_readiness_core_sha256") == P.digest(P.encode(core)),
            "review does not cover this exact adopted core and amendments")
    require(isinstance(review.get("scope_and_amendment_disposition"), str)
            and bool(review["scope_and_amendment_disposition"].strip()), "scoped amendment disposition missing")
    # Merged historical gates may predate the registration. Operative sources,
    # QA, roster and review must exist before the adopted readiness record.
    for key in ("registration", "qa", "source_manifest", "reader_roster", "independent_review"):
        reader.ancestor(ready[key]["commit"], readiness_ref["commit"])
    return {"schema": "p35-readiness-check-v1", "status": "PASS", "round": ready["round"],
            "readiness_ref": readiness_ref, "readiness_core_sha256": P.digest(P.encode(core)),
            "main_checked": reader.main, "checked_utc": now(), "runtime": runtime,
            "source_manifest_sha256": ready["source_manifest"]["sha256"],
            "reader_roster_sha256": ready["reader_roster"]["sha256"], "sources": sources,
            "target_prepared": False, "solver_started": False, "production_workflow_complete": False,
            "limits": "Evidence checks only; identity/access need substantive review and production phase integration is separate."}


def check_custody(reader, ref, inputs_raw):
    commitment = merged_json(reader, ref)
    require(set(commitment) == {"schema", "scope", "null_seed_sha256", "placement_seed_sha256",
                                "private_custody_sha256", "inputs_sha256", "n", "reveal_after"},
            "custody commitment contains unexpected fields or private material")
    require(commitment["schema"] == "p35-adopted-custody-commitment-v1" and commitment["scope"] == SCOPE
            and commitment["n"] == 201 and commitment["reveal_after"] == "WHOLE_TEXT_AND_LAG_BLOCKS_MERGED",
            "custody commitment scope/count/reveal rule mismatch")
    for key in ("placement_seed_sha256", "private_custody_sha256", "inputs_sha256", "null_seed_sha256"):
        hex_value(commitment[key], 64)
    require(commitment["null_seed_sha256"] == P.digest(P.SEED)
            and commitment["inputs_sha256"] == P.digest(inputs_raw), "committed null/input hash mismatch")
    inputs = P.parse(inputs_raw)
    require(set(inputs) == {"menu", "challenges"} and inputs["menu"] == P.MENU, "unexpected solver input fields")
    rows = P.indexed(inputs["challenges"], {f"X{i:03d}" for i in range(201)})
    frequencies = None
    for row in rows.values():
        require(set(row) == {"id", "ciphertext"}, "unexpected case input fields")
        R.letters(row["ciphertext"], 97)
        counts = tuple(row["ciphertext"].count(c) for c in R.AZ)
        require(frequencies is None or counts == frequencies, "input letter multisets differ")
        frequencies = counts
    return commitment


def claim_once(client, reader, readiness_ref, custody_ref, inputs_raw, job):
    """Create the sole durable attempt tag; never update it, delete it, or retry.

    A future reviewed launcher must invoke this function in the same control
    flow immediately before Popen. Failure or uncertain network outcome stops
    that invocation. This function does not start a solver or prove a start.
    """
    require(client.live_main() == reader.main, "live main changed before the attempt claim")
    checked = check_readiness(reader, readiness_ref)
    commitment = check_custody(reader, custody_ref, inputs_raw)
    reader.ancestor(readiness_ref["commit"], custody_ref["commit"])
    require(readiness_ref["commit"] != custody_ref["commit"], "custody must be committed after readiness adoption")
    require(set(job) == {"provider", "repository", "run_id", "run_attempt", "source_commit"}
            and job["provider"] == "github_actions" and job["repository"] == REPOSITORY
            and isinstance(job["run_id"], str) and re.fullmatch(r"[1-9][0-9]*", job["run_id"])
            and type(job["run_attempt"]) is int and job["run_attempt"] == 1,
            "actual first GitHub Actions attempt identity required")
    hex_value(job["source_commit"], 40)
    reader.ancestor(job["source_commit"], reader.main)
    tag = ATTEMPT_TAG
    endpoint = "/git/ref/tags/" + tag
    require(client.request("GET", endpoint, allow_404=True) is None, "this round already has its sole attempt claim")
    claim = {"schema": "p35-attempt-claim-v1", "round": checked["round"], "job": job,
             "readiness_ref": readiness_ref, "custody_ref": custody_ref,
             "readiness_core_sha256": checked["readiness_core_sha256"],
             "inputs_sha256": commitment["inputs_sha256"], "image_id": checked["runtime"]["image_id"],
             "main_checked": reader.main, "claimed_utc": now(), "claim_nonce": secrets.token_hex(32),
             "solver_started": False, "retry_allowed": False}
    raw = P.encode(claim)
    blob = client.request("POST", "/git/blobs", {"content": raw.decode("utf-8"), "encoding": "utf-8"})
    tree = client.request("POST", "/git/trees", {"tree": [{"path": "claim.json", "mode": "100644",
                                                              "type": "blob", "sha": hex_value(blob["sha"], 40)}]})
    commit = client.request("POST", "/git/commits", {"message": "Claim sole P35 " + checked["round"] + " attempt",
                                                     "tree": hex_value(tree["sha"], 40), "parents": [reader.main]})
    claimed_sha = hex_value(commit["sha"], 40)
    require(client.live_main() == reader.main, "live main changed before the atomic attempt claim")
    # GitHub's create-reference endpoint fails if the exact reference exists.
    # This create is the atomic exclusion point if two launchers raced above.
    client.request("POST", "/git/refs", {"ref": "refs/tags/" + tag, "sha": claimed_sha})
    observed = client.request("GET", endpoint)
    require(observed.get("ref") == "refs/tags/" + tag and observed["object"]["sha"] == claimed_sha,
            "published attempt claim could not be verified; do not start")
    require(client.live_main() == reader.main, "live main changed after the claim; keep the claim and do not start")
    return {"schema": "p35-prestart-claim-receipt-v1", "claim": claim, "claim_sha256": P.digest(raw),
            "claim_ref": "refs/tags/" + tag, "claim_commit": claimed_sha,
            "claim_published": True, "solver_started": False, "execution_chronology_proven": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readiness-path", required=True)
    parser.add_argument("--readiness-commit", required=True)
    parser.add_argument("--readiness-sha256", required=True)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    require(not os.path.lexists(args.report), "refusing to overwrite an existing admission report")
    report = {"schema": "p35-readiness-check-v1", "status": "FAIL", "solver_started": False, "errors": []}
    try:
        main_sha = Github().live_main()
        reader = P.GitReader(ROOT, main_sha)
        ref = {"path": args.readiness_path, "commit": args.readiness_commit, "sha256": args.readiness_sha256}
        report = check_readiness(reader, ref)
    except (ValueError, KeyError, TypeError, OSError, RuntimeError) as exc:
        report["errors"].append(type(exc).__name__ + ": " + str(exc))
    P.write_new(args.report, report)
    print(json.dumps({"status": report["status"], "solver_started": False}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
