#!/usr/bin/env python3
"""Prospective production contract, Actions identity and fixed phase accounting.

No target access, randomness, network request or remote claim occurs on import.
No actual production plan is supplied. Existing admission source is unchanged.
"""
import base64
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import admission as A

P, R, require = A.P, A.R, A.require
ROOT = A.ROOT
PHASES = ("prepare", "preflight", "verify", "whole_text_packet", "lag_block_packet",
          "blind_evaluation", "clue_evaluation")
COMBINED = {"max_wall_seconds": 1800, "max_cpu_seconds": 1800, "max_ram_mb": 2048}
PREFIX = "p35-frozen-p33-exploratory-v1-"
PREPARATION_BRANCH = "p35-input-preparation-v1-attempt-" + str(A.ATTEMPT)
SOURCE_PATHS = {"audit/p35/adoption_20261219/production_contract.py",
                "audit/p35/adoption_20261219/production.py", "audit/p35/adoption_20261219/postfreeze.py",
                "audit/p35/adoption_20261219/workflow_entry.py",
                "audit/p35/launcher/materialize_runtime.py"}
# Private custody providers and their escrow schemas. Tyler, 19 Dec 2026 18:09 CST, chose a folder on his own
# computer (reached through the Claude desktop-app link) instead of ChatGPT's Library. Both need the same exact-bytes
# save, readback digest, file/version identity and custodian evidence.
STORAGE_PROVIDERS = {"owner_chatgpt_library": "p35-private-library-escrow-v1",
                     "owner_device_folder": "p35-private-device-escrow-v1"}
EVALUATION_PATHS = {"verified", "score_recount", "output_freeze", "whole_text_packet", "whole_text_reviews",
                    "lag_block_packet", "lag_block_reviews", "custody_reveal", "blind_evaluation", "clue_evaluation"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, newurl):
        return None


class Github(A.Github):
    """Fixed-repository metadata and create-only audit claims; never reruns jobs."""
    def request(self, method, suffix, body=None, allow_404=False):
        fixed = {"/git/ref/heads/main", "/git/ref/tags/" + A.ATTEMPT_TAG,
                 "/git/ref/heads/" + PREPARATION_BRANCH}
        phase = re.fullmatch(r"/git/ref/tags/" + PREFIX + r"(" + "|".join(PHASES) + r")-attempt-" + str(A.ATTEMPT), suffix)
        objects = re.fullmatch(r"/git/(commits|trees|blobs)/[0-9a-f]{40}", suffix)
        actions = re.fullmatch(r"/actions/runs/[1-9][0-9]*/attempts/1(?:/jobs\?per_page=100&page=[1-9][0-9]*)?", suffix)
        require((method == "GET" and (suffix in fixed or phase or objects or actions))
                or (method == "POST" and suffix in {"/git/blobs", "/git/trees", "/git/commits", "/git/refs"}),
                "request outside production metadata/create-only claim scope")
        require(method == "GET" or self._token, "claim write capability is unavailable")
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2026-03-10",
                   "User-Agent": "Kryptos-P35-production"}
        if self._token:
            headers["Authorization"] = "Bearer " + self._token
        data = P.encode(body) if body is not None else None
        if data is not None:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(A.API_ROOT + suffix, data=data, headers=headers, method=method)
        try:
            with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
                return P.parse(response.read())
        except urllib.error.HTTPError as exc:
            if allow_404 and exc.code == 404:
                return None
            raise RuntimeError(f"GitHub {method} {suffix} HTTP {exc.code}; no retry") from None


def authenticated_job(client, reader, plan, phase, environment=None):
    env = os.environ if environment is None else environment
    workflow = plan["workflow"]
    require(phase != "prepare", "custodian preparation is not an Actions job")
    expected = workflow["launch_job"]
    require(env.get("GITHUB_ACTIONS") == "true" and env.get("GITHUB_REPOSITORY") == A.REPOSITORY
            and env.get("GITHUB_SERVER_URL") == "https://github.com"
            and env.get("GITHUB_API_URL") == "https://api.github.com"
            and env.get("GITHUB_REF") == "refs/heads/main"
            and env.get("GITHUB_EVENT_NAME") == workflow["event"]
            and env.get("GITHUB_RUN_ATTEMPT") == "1", "actual first reviewed main-workflow attempt required")
    run_id = env.get("GITHUB_RUN_ID", "")
    require(re.fullmatch(r"[1-9][0-9]*", run_id), "invalid actual Actions run ID")
    sha = A.hex_value(env.get("GITHUB_SHA"), 40)
    require(env.get("GITHUB_WORKFLOW_REF") == A.REPOSITORY + "/" + workflow["path"] + "@refs/heads/main"
            and env.get("GITHUB_WORKFLOW_SHA") == sha and env.get("GITHUB_JOB") == expected["id"]
            and env.get("GITHUB_REPOSITORY_ID") == str(workflow["repository_id"]), "workflow/environment identity mismatch")
    require(reader.run("rev-parse", "HEAD").decode().strip() == sha,
            "checkout source differs from the authenticated workflow source")
    require(not reader.run("status", "--porcelain").strip(), "production checkout must be clean")
    reader.ancestor(sha, reader.main)
    run = client.request("GET", f"/actions/runs/{run_id}/attempts/1")
    require(run.get("id") == int(run_id) and run.get("run_attempt") == 1 and run.get("head_sha") == sha
            and run.get("head_branch") == "main" and run.get("event") == workflow["event"]
            and run.get("status") == "in_progress" and run.get("conclusion") is None
            and run.get("workflow_id") == workflow["id"]
            and run.get("path", "").split("@", 1)[0] == workflow["path"]
            and run.get("repository", {}).get("full_name") == A.REPOSITORY
            and run.get("repository", {}).get("id") == workflow["repository_id"]
            and run.get("head_repository", {}).get("full_name") == A.REPOSITORY,
            "live Actions run does not authenticate this workflow/source/attempt")
    jobs, total, page = [], None, 1
    while total is None or len(jobs) < total:
        doc = client.request("GET", f"/actions/runs/{run_id}/attempts/1/jobs?per_page=100&page={page}")
        require(type(doc.get("total_count")) is int and doc["total_count"] >= 1
                and (total is None or total == doc["total_count"]), "job pagination changed or is incomplete")
        total = doc["total_count"]
        batch = doc.get("jobs")
        require(isinstance(batch, list) and batch and len(batch) <= 100 and page <= 20,
                "missing or excessive job pagination")
        jobs.extend(batch)
        page += 1
    require(len(jobs) == total and len({row["id"] for row in jobs}) == total, "duplicate or incomplete Actions jobs")
    current = [row for row in jobs if row.get("name") == expected["name"]]
    require(len(current) == 1 and current[0].get("run_id") == int(run_id)
            and current[0].get("head_sha") == sha and current[0].get("status") == "in_progress"
            and current[0].get("conclusion") is None, "configured Actions job is not uniquely running")
    identity = {"provider": "github_actions", "repository": A.REPOSITORY, "run_id": run_id,
                "run_attempt": 1, "source_commit": sha}
    evidence = {"schema": "p35-actions-identity-v1", "job": identity, "numeric_job_id": current[0]["id"],
                "workflow_id": workflow["id"], "workflow_path": workflow["path"],
                "run_response_sha256": P.digest(P.encode(run)), "jobs_response_sha256": P.digest(P.encode(jobs)),
                "checked_utc": A.now(), "main_checked": reader.main}
    return identity, evidence


def check_plan(reader, readiness_ref, plan_ref):
    checked = A.check_readiness(reader, readiness_ref)
    plan = A.merged_json(reader, plan_ref, current=True)
    require(set(plan) == {"schema", "scope", "round", "workflow", "phases", "custody_storage",
                          "custody_commitment_path", "escrow_receipt_path", "evaluation"}
            and plan["schema"] == "p35-production-plan-v1" and plan["scope"] == A.SCOPE
            and plan["round"] == checked["round"], "actual reviewed production plan required")
    adapters = checked["sources"]["adapter_files"]
    require(adapters.get(plan_ref["path"]) == plan_ref["sha256"] and SOURCE_PATHS <= set(adapters),
            "production plan/source is not pinned in the independently reviewed manifest")
    reader.ancestor(plan_ref["commit"], readiness_ref["commit"])
    workflow = plan["workflow"]
    require(set(workflow) == {"path", "id", "repository_id", "launch_job", "event"}
            and workflow["path"].startswith(".github/workflows/p35-") and workflow["path"] in adapters
            and workflow["event"] in {"push", "workflow_dispatch"}
            and type(workflow["id"]) is int and workflow["id"] > 0
            and type(workflow["repository_id"]) is int and workflow["repository_id"] > 0,
            "actual pinned production workflow identity required")
    A.relative_path(workflow["path"])
    for key in ("launch_job",):
        require(set(workflow[key]) == {"id", "name"}, "workflow job identity fields changed")
        A.identifier(workflow[key]["id"])
        A.identifier(workflow[key]["name"])
    require(set(plan["phases"]) == set(PHASES), "complete fixed phase set required")
    totals = {"max_wall_seconds": 0, "max_cpu_seconds": 0}
    receipt_paths = set()
    for name in PHASES:
        phase = plan["phases"][name]
        require(set(phase) == {"resource_budget", "workers", "retries", "adapter", "receipt_path"},
                "phase contract fields changed")
        b = phase["resource_budget"]
        require(set(b) == set(COMBINED) and all(type(b[k]) is int and b[k] > 0 for k in b)
                and b["max_ram_mb"] == 2048 and type(phase["workers"]) is int and 1 <= phase["workers"] <= 2
                and type(phase["retries"]) is int and phase["retries"] == 0, "invalid fixed phase allocation")
        require(phase["adapter"] in adapters, "a required production phase implementation is not reviewed/pinned")
        expected_adapter = "audit/p35/adoption_20261219/" + ("production.py" if name in {"prepare", "preflight"} else "postfreeze.py")
        require(phase["adapter"] == expected_adapter, "phase does not name its actual fixed entrypoint source")
        for key in totals:
            totals[key] += b[key]
        path = A.relative_path(phase["receipt_path"])
        require(path.startswith(plan["round"] + "/") and path not in receipt_paths, "invalid/reused phase receipt path")
        receipt_paths.add(path)
    require(all(totals[key] <= COMBINED[key] for key in totals), "phase allocations exceed the combined contract")
    for key in ("custody_commitment_path", "escrow_receipt_path"):
        require(A.relative_path(plan[key]).startswith(plan["round"] + "/"), "round-specific custody evidence required")
    storage = A.merged_json(reader, plan["custody_storage"])
    require(storage.get("schema") == "p35-private-storage-arrangement-v1" and storage.get("provider") in STORAGE_PROVIDERS
            and storage.get("retention_rule") == "THROUGH_BOTH_REVIEW_FREEZES_AND_LATER_REVEAL",
            "actual reviewed private storage arrangement required")
    A.hex_value(storage.get("private_folder_receipt_sha256"), 64)
    A.identity(storage["custodian"])
    A.merged_blob(reader, storage["operational_evidence"])
    validate_evaluation_contract(reader, plan, adapters)
    return checked, plan


def validate_evaluation_contract(reader, plan, adapters):
    evaluation = plan["evaluation"]
    require(set(evaluation) == {"schema", "paths", "score_recount_source", "w_diagnostic_source", "clue_reference"}
            and evaluation["schema"] == "p35-postfreeze-contract-v1"
            and set(evaluation["paths"]) == EVALUATION_PATHS, "complete fixed evaluation contract required")
    paths = list(evaluation["paths"].values())
    require(len(set(paths)) == len(paths), "evaluation paths must be distinct")
    for path in paths:
        require(A.relative_path(path).startswith(plan["round"] + "/"), "evaluation evidence must belong to this round")
    score = evaluation["score_recount_source"]
    require(set(score) == {"path", "sha256"}
            and score["path"] == "audit/p35/score_recount_20261219/score_recount.py"
            and adapters.get(score["path"]) == score["sha256"], "saved-score auditor must be the reviewed source")
    w_source = evaluation["w_diagnostic_source"]
    require(set(w_source) == {"path", "sha256"}
            and w_source["path"] == "audit/p35/adoption_20261219/w_diagnostic.py"
            and adapters.get(w_source["path"]) == w_source["sha256"], "W diagnostic must be the reviewed source")
    clue = evaluation["clue_reference"]
    require(set(clue) == {"path", "commit", "sha256", "format", "symbol", "index_base"}
            and clue["format"] in {"json_positions", "python_literal_positions"}
            and type(clue["index_base"]) is int and clue["index_base"] in {0, 1}
            and isinstance(clue["symbol"], str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", clue["symbol"]),
            "canonical clue-source metadata format required")
    A.reference({key: clue[key] for key in A.REF_FIELDS})
    reader.ancestor(clue["commit"], reader.main)
    # Deliberately do NOT call read_at/merged_blob on the clue reference here.


class AdoptionSnapshot:
    """Real historic tree used only to recheck already-adopted evidence later.

    This is not reported as live main. The caller separately checks live main,
    unchanged operative source/review records and the legitimate evolving QA.
    """
    def __init__(self, reader, commit):
        reader.ancestor(commit, reader.main)
        self.reader, self.main = reader, commit

    def read_at(self, commit, path):
        return self.reader.read_at(commit, path)

    def ancestor(self, older, newer):
        return self.reader.ancestor(older, newer)

    def run(self, *args):
        return self.reader.run(*args)


def check_plan_after_solve(reader, readiness_ref, plan_ref):
    snapshot = AdoptionSnapshot(reader, readiness_ref["commit"])
    checked, plan = check_plan(snapshot, readiness_ref, plan_ref)
    require(not reader.run("ls-tree", "--name-only", reader.main, "--", "audit/SEARCH_HOLD.md").strip(),
            "current search hold blocks interpretation")
    ready = A.merged_json(reader, readiness_ref, current=True)
    A.merged_blob(reader, plan_ref, current=True)
    for key in ("registration", "source_manifest", "reader_roster", "independent_review"):
        A.merged_blob(reader, ready[key], current=True)
    A.check_source_manifest(reader, ready["source_manifest"])
    A.check_roster(reader, A.merged_json(reader, ready["reader_roster"]))
    current_qa = P.parse(reader.read_at(reader.main, ready["qa"]["path"]))
    require(current_qa.get("schema") == "k4-qa-v2" and current_qa.get("mode") == "blind"
            and current_qa.get("stage") in {"preregistered", "gate", "frozen", "validated"}
            and current_qa.get("preregistration_path") == ready["registration"]["path"]
            and current_qa.get("preregistration_sha256") == ready["registration"]["sha256"]
            and current_qa.get("preregistration_commit") == ready["registration"]["commit"]
            and current_qa.get("resource_budget") == A.QA_BUDGET and current_qa.get("gate_verdict") == "GO",
            "current QA changed original registration/scope/budget")
    checked["adoption_snapshot_commit"] = snapshot.main
    checked["adoption_snapshot_main_checked"] = checked["main_checked"]
    checked["main_checked"] = reader.main
    checked["evaluation_current_main"] = reader.main
    checked["current_qa_sha256"] = P.digest(P.encode(current_qa))
    checked["current_qa_stage"] = current_qa["stage"]
    return checked, plan


def check_resources(log, budget):
    require(log.get("status") == "COMPLETE" and log.get("exit_code") == 0 and log.get("reason") is None
            and log.get("budget") == budget
            and log.get("wrapper") == "audit/run_bounded_agg.py"
            and "aggregate" in log.get("semantics", "").lower(), "incomplete or mismatched phase resource evidence")
    for key, limit in (("wall_seconds", "max_wall_seconds"), ("cpu_seconds", "max_cpu_seconds"),
                       ("aggregate_peak_rss_mb", "max_ram_mb")):
        require(0 <= R.number(log.get(key)) <= budget[limit], "phase resource allocation exceeded")
    return log


def phase_ref(phase):
    return ("heads", PREPARATION_BRANCH) if phase == "prepare" else ("tags", PREFIX + phase + "-attempt-" + str(A.ATTEMPT))


def read_claim(client, tag, kind="tags"):
    require(kind in {"heads", "tags"}, "unsupported claim reference kind")
    reference = client.request("GET", "/git/ref/" + kind + "/" + tag)
    require(reference.get("ref") == "refs/" + kind + "/" + tag and reference.get("object", {}).get("type") == "commit",
            "missing immutable phase claim")
    commit_sha = A.hex_value(reference["object"]["sha"], 40)
    commit = client.request("GET", "/git/commits/" + commit_sha)
    tree = client.request("GET", "/git/trees/" + A.hex_value(commit["tree"]["sha"], 40))
    require(tree.get("truncated") is False and len(tree.get("tree", [])) == 1, "unexpected claim tree")
    entry = tree["tree"][0]
    require(entry.get("path") == "claim.json" and entry.get("type") == "blob" and entry.get("mode") == "100644",
            "unexpected claim payload")
    blob = client.request("GET", "/git/blobs/" + A.hex_value(entry["sha"], 40))
    require(blob.get("encoding") == "base64", "unexpected claim encoding")
    raw = base64.b64decode("".join(blob["content"].split()), validate=True)
    claim = P.parse(raw)
    require(raw == P.encode(claim), "claim payload is not canonical")
    return commit_sha, claim, P.digest(raw)


def prior_phases(client, reader, plan, plan_ref, phase, references, *, readiness_ref):
    names = PHASES[:PHASES.index(phase)]
    require(len(references) == len(names), "missing or extra predecessor phase receipts")
    prior = []
    for name, ref in zip(names, references):
        require(ref["path"] == plan["phases"][name]["receipt_path"], "phase receipt path/order mismatch")
        receipt = A.merged_json(reader, ref)
        require(receipt.get("schema") == "p35-production-phase-result-v1" and receipt.get("status") == "COMPLETE"
                and receipt.get("phase") == name and receipt.get("plan_ref") == plan_ref
                and receipt.get("readiness_ref") == readiness_ref
                and receipt.get("predecessors") == prior and receipt.get("retries") == 0,
                "missing/failed/mismatched predecessor phase")
        check_resources(receipt["resources"], plan["phases"][name]["resource_budget"])
        resource_path = str(Path(ref["path"]).with_name("RESOURCES.json"))
        resource_raw = reader.read_at(ref["commit"], resource_path)
        require(P.digest(resource_raw) == receipt.get("resource_log_sha256")
                and P.parse(resource_raw) == receipt["resources"] and receipt.get("surviving_workers") == []
                and receipt.get("wrapper_stopped") is True,
                "phase resource/cleanup receipt is missing or changed")
        kind, claim_name = phase_ref(name)
        actual_sha, claim, raw_sha = read_claim(client, claim_name, kind)
        require(receipt.get("claim_commit") == actual_sha and receipt.get("claim_sha256") == raw_sha
                and claim.get("schema") == "p35-production-phase-claim-v1"
                and claim.get("phase") == name and claim.get("round") == plan["round"]
                and claim.get("plan_ref") == plan_ref and claim.get("readiness_ref") == readiness_ref
                and claim.get("retry_allowed") is False
                and claim.get("request_sha256") == receipt.get("request_sha256")
                and claim.get("predecessors") == prior and claim.get("allocation") == plan["phases"][name],
                "phase result does not bind its sole durable claim")
        reader.ancestor(A.hex_value(claim.get("main_checked"), 40), ref["commit"])
        for previous in prior:
            reader.ancestor(previous["commit"], claim["main_checked"])
        prior.append(ref)
    return prior


def claim_phase(client, reader, plan, plan_ref, readiness_ref, phase, predecessors, job, request_sha256):
    require(phase in PHASES and client.live_main() == reader.main, "phase/main mismatch before claim")
    prior_phases(client, reader, plan, plan_ref, phase, predecessors, readiness_ref=readiness_ref)
    kind, tag = phase_ref(phase)
    endpoint = "/git/ref/" + kind + "/" + tag
    require(client.request("GET", endpoint, allow_404=True) is None, "phase allocation already claimed; no retry")
    claim = {"schema": "p35-production-phase-claim-v1", "phase": phase, "round": plan["round"],
             "plan_ref": plan_ref, "readiness_ref": readiness_ref, "allocation": plan["phases"][phase],
             "predecessors": predecessors, "job": job, "request_sha256": A.hex_value(request_sha256, 64),
             "main_checked": reader.main, "claimed_utc": A.now(), "retry_allowed": False}
    raw = P.encode(claim)
    blob = client.request("POST", "/git/blobs", {"content": raw.decode(), "encoding": "utf-8"})
    tree = client.request("POST", "/git/trees", {"tree": [{"path": "claim.json", "mode": "100644", "type": "blob",
                                                         "sha": A.hex_value(blob["sha"], 40)}]})
    commit = client.request("POST", "/git/commits", {"message": "Claim sole P35 phase " + phase,
                                                     "tree": A.hex_value(tree["sha"], 40), "parents": [reader.main]})
    sha = A.hex_value(commit["sha"], 40)
    require(client.live_main() == reader.main, "main changed before phase reservation")
    client.request("POST", "/git/refs", {"ref": "refs/" + kind + "/" + tag, "sha": sha})
    require(read_claim(client, tag, kind) == (sha, claim, P.digest(raw)) and client.live_main() == reader.main,
            "phase claim uncertain; retain it and do not start")
    return {"claim_ref": "refs/" + kind + "/" + tag, "claim_commit": sha, "claim_sha256": P.digest(raw), "claim": claim}


def check_escrow(reader, plan, custody_ref, escrow_ref, prepared_result):
    require(custody_ref["path"] == plan["custody_commitment_path"]
            and escrow_ref["path"] == plan["escrow_receipt_path"], "wrong custody or escrow path")
    commitment = A.merged_json(reader, custody_ref)
    escrow = A.merged_json(reader, escrow_ref)
    require(set(escrow) == {"schema", "provider", "storage_arrangement", "private_custody_sha256",
                            "saved_bytes", "readback_sha256", "private_save_receipt_sha256", "custodian",
                            "file_identity_sha256", "version_identity_sha256",
                            "completed_utc"}
            and escrow["provider"] in STORAGE_PROVIDERS and escrow["schema"] == STORAGE_PROVIDERS[escrow["provider"]]
            and escrow["storage_arrangement"] == plan["custody_storage"]
            and escrow["private_custody_sha256"] == commitment.get("private_custody_sha256")
            and escrow["readback_sha256"] == escrow["private_custody_sha256"]
            and escrow["private_custody_sha256"] == prepared_result.get("private_custody_sha256")
            and type(escrow["saved_bytes"]) is int and escrow["saved_bytes"] == prepared_result.get("private_custody_bytes"),
            "private custody has not been saved and verified through the actual storage workflow")
    storage = A.merged_json(reader, plan["custody_storage"])
    require(storage.get("provider") == escrow["provider"], "escrow provider differs from the adopted storage arrangement")
    require(escrow["custodian"] == storage["custodian"], "wrong escrow custodian")
    A.hex_value(escrow["private_save_receipt_sha256"], 64)
    A.hex_value(escrow["file_identity_sha256"], 64)
    A.hex_value(escrow["version_identity_sha256"], 64)
    A.identifier(escrow["completed_utc"])
    reader.ancestor(escrow_ref["commit"], custody_ref["commit"])
    return escrow
