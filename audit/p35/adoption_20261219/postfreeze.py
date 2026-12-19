#!/usr/bin/env python3
"""Prospective P35 post-solve adapters; no data, model or clues are read on import.

The common production controller admits and bounds each named phase. This file
does not adopt a plan, claim an attempt, start a solver, publish a Git object or
provide a synthetic-scope bypass. Pure helpers support artificial source tests.
"""
import ast
import copy
import json
import os
from pathlib import Path
import string
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import production_contract as C

A, P, R, require = C.A, C.P, C.R, C.require
ROOT = A.ROOT
SOURCE_PATH = "audit/p35/adoption_20261219/postfreeze.py"
IDS = {f"X{i:03d}" for i in range(201)}
PHASES = ("verify", "whole_text_packet", "lag_block_packet", "blind_evaluation", "clue_evaluation")
PARAMETERS = {
    "verify": {"inputs_path", "solver_output", "model_path", "launch_receipt_ref", "launch_stdout_ref", "launch_stderr_ref", "custody_ref"},
    "whole_text_packet": {"output_freeze_ref"},
    "lag_block_packet": {"output_freeze_ref", "whole_text_reviews_ref"},
    "blind_evaluation": {"output_freeze_ref", "whole_text_reviews_ref", "lag_block_reviews_ref", "custody_reveal_ref"},
    "clue_evaluation": {"output_freeze_ref", "whole_text_reviews_ref", "lag_block_reviews_ref", "custody_reveal_ref", "blind_evaluation_ref"},
}
FREEZE_ROLES = {"inputs", "features", "answers", "verified", "score_recount", "w_diagnostic", "resources", "custody_commitment",
                "review_roster", "launch_receipt", "prestart_claim", "solver_log", "features_log", "container_stdout", "container_stderr"}
LOCAL_FREEZE_ROLES = {"inputs", "features", "answers", "verified", "score_recount", "w_diagnostic", "resources",
                      "prestart_claim", "solver_log", "features_log"}
W_SOURCE = "audit/p35/adoption_20261219/w_diagnostic.py"
W_RULE_ID = "p35-w-block-diagnostic-v1-20261219"
# Disposition F2 of Claude's scoped adoption review: Tyler welcomes respelled English (k4kit/CLAUDE.md). The frozen
# draft text in p35_pipeline.py is unchanged (its bytes are bound to the preserved runtime's provenance); the adopted
# reader instructions extend it here, and every packet and review binds this exact text by hash.
RESPELLING_RULE = (" A word spelled unconventionally, for example phonetically or with Germanic spelling, counts as "
                   "explained only if no letter is changed; list every such word in your reason.")
INITIAL_INSTRUCTIONS = P.INITIAL_INSTRUCTIONS + RESPELLING_RULE
BLOCK_INSTRUCTIONS = P.BLOCK_INSTRUCTIONS
MERGED_FREEZE_ROLES = FREEZE_ROLES - LOCAL_FREEZE_ROLES


def write_new(path, value):
    path = Path(path)
    require(not path.is_symlink(), "output symlink refused")
    with path.open("xb") as out:
        out.write(P.encode(value))
        out.flush()
        os.fsync(out.fileno())


def local_path(value, directory=False):
    require(isinstance(value, str) and Path(value).is_absolute(), "absolute local evidence path required")
    path = Path(value)
    require(all(not q.is_symlink() for q in (path, *path.parents)), "local evidence symlink refused")
    path = path.resolve(strict=True)
    require(path.is_dir() if directory else path.is_file(), "local evidence has wrong kind")
    return path


def inputs_by_id(inputs):
    require(set(inputs) == {"menu", "challenges"} and inputs["menu"] == P.MENU, "adopted input schema differs")
    rows = P.indexed(inputs["challenges"], IDS)
    counts = None
    for row in rows.values():
        require(set(row) == {"id", "ciphertext"}, "unexpected adopted challenge field")
        R.letters(row["ciphertext"], 97)
        current = tuple(row["ciphertext"].count(ch) for ch in R.AZ)
        require(counts is None or counts == current, "challenge letter multisets differ")
        counts = current
    return rows


def verify_records(inputs, features, answers, calibration):
    """Full 201-row frozen-menu verification, without changing draft scope flags."""
    cb, fb = inputs_by_id(inputs), P.indexed(features, IDS)
    ab = P.indexed(answers["answers"], IDS)
    require(answers.get("schema") == "p33-answers-v1" and answers.get("solver") == "p33-solver-v2" and
            answers.get("c_star") == .5, "frozen answer schema/classifier threshold differs")
    primaries, auxiliaries, timing = [], [], []
    for cid in sorted(IDS):
        row = fb[cid]
        require(set(row["cands"]) == set(row["secs"]) == R.FEATURE_NAMES, "all eight frozen features are required")
        times = {key: R.number(value) for key, value in row["secs"].items()}
        require(all(value >= 0 for value in times.values()) and sum(times.values()) <= 300,
                "INCOMPLETE/OVER_BUDGET: per-input reported solver CPU exceeds 300 seconds")
        expected = R.classifier_reference(row, calibration)
        require(ab[cid] == expected, "saved classifier differs from independent frozen-rule calculation")
        timing.append({"id": cid, "reported_cpu_seconds": sum(times.values()), "features": times})
        for feature in sorted(R.FEATURE_NAMES):
            candidate = row["cands"][feature]
            family = {"D1W": "D1", "D1O": "D1", "D4O": "D4"}.get(feature, feature)
            require(candidate["family"] == family, "feature-family mismatch")
            ciphertext, witness = R.forward_witness(candidate, cb[cid]["ciphertext"])
            require(ciphertext == cb[cid]["ciphertext"], "incomplete full ciphertext witness")
            if feature == "O3":
                # Exactly the saved winner. No appearance, clue, confidence,
                # score-recount value or auxiliary candidate selects an alternative.
                primary = {"id": cid, "candidate": copy.deepcopy(candidate), "witness": witness,
                           "ciphertext_sha256": P.digest(ciphertext.encode("ascii")),
                           "plaintext_sha256": P.digest(R.letters(candidate["plaintext"], 97).encode("ascii")),
                           "primer_sha256": P.digest(candidate["claim"]["primer"].encode("ascii")),
                           "literal_alphabet": R.alpha(candidate["claim"]["alphabet"]),
                           "equation_version": "p35-scalar-witness-v1",
                           "selection_record": "unchanged features.jsonl cands.O3; no re-ranking",
                           "label": expected["family"], "confidence": expected["confidence"],
                           "o3_confident": expected["family"] == "O3" and expected["confidence"] >= .5}
                primaries.append(primary)
            else:
                auxiliaries.append({"id": cid, "feature": feature, "positions_verified": 97,
                                    "reencrypted": ciphertext, "witness_sha256": P.digest(P.encode(witness))})
    require(len(primaries) == 201 and len(auxiliaries) == 1407, "complete witness counts differ")
    return {"schema": "p35-adopted-verification-v1", "scope": A.SCOPE, "n": 201,
            "primaries": primaries, "auxiliary_witnesses": auxiliaries, "timing": timing,
            "all_witnesses_valid": True, "positions_per_witness": 97, "total_witnesses": 1608,
            "selection_rule": "ONE_UNCHANGED_CANDS_O3_PER_ID", "different_model_review_claimed_by_this_code": False}


def answer_provenance(answers, raw_inputs, raw_features):
    for key, expected in (("challenges_sha256", P.digest(raw_inputs)), ("features_sha256", P.digest(raw_features)),
                          ("cal_sha256", P.CAL_SHA), ("protocol_sha256", P.PROTOCOL_SHA)):
        require(answers.get(key) == expected, "answer provenance differs: " + key)


def checked_roster(reader, checked):
    readiness = A.merged_json(reader, checked["readiness_ref"])
    roster_ref = readiness["reader_roster"]
    raw = A.merged_blob(reader, roster_ref, current=True)
    require(P.digest(raw) == checked["reader_roster_sha256"], "adopted roster changed")
    roster = P.parse(raw)
    A.check_roster(reader, roster)
    return roster, raw, roster_ref


def verification_phase(parameters, control, client, reader, checked, plan, request):
    inputs_path = local_path(parameters["inputs_path"])
    output = local_path(parameters["solver_output"], directory=True)
    model = local_path(parameters["model_path"])
    # All admission/claim/phase accounting is established by the common caller
    # before this first data read. This adapter adds the complete solve evidence.
    launch = A.merged_json(reader, parameters["launch_receipt_ref"])
    require(launch.get("schema") == "p35-production-launch-v1" and launch.get("status") == "SOLVE_COMPLETE_UNVERIFIED" and
            launch.get("readiness_ref") == request["readiness_ref"] and launch.get("plan_ref") == request["plan_ref"] and
            launch.get("custody_ref") == parameters["custody_ref"] and launch.get("retries") == 0,
            "complete sole-solve launch receipt required")
    preflight_ref = request["predecessors"][C.PHASES.index("preflight")]
    preflight = A.merged_json(reader, preflight_ref)
    require(preflight_ref["path"] == plan["phases"]["preflight"]["receipt_path"] and
            preflight.get("schema") == "p35-production-phase-result-v1" and
            preflight.get("phase") == "preflight" and preflight.get("status") == "COMPLETE" and
            preflight.get("readiness_ref") == request["readiness_ref"] and preflight.get("plan_ref") == request["plan_ref"] and
            launch.get("preflight_receipt_sha256") == preflight_ref["sha256"],
            "launch does not bind the sole completed preflight receipt")
    preflight_result, dispatch = preflight["result"], launch["dispatch"]
    require(preflight_result.get("status") == "COMPLETE" and preflight_result.get("phase") == "preflight" and
            preflight_result.get("dispatch") == dispatch and preflight_result.get("bounded_container_started") is True and
            dispatch.get("status") == "STARTED" and dispatch.get("bounded_container_started") is True and
            dispatch.get("retries") == 0 and dispatch.get("job") == launch["job"] and
            preflight_result.get("image_id") == dispatch.get("image_id") == launch.get("image_id") == checked["runtime"]["image_id"],
            "preflight/launch dispatch, job or runtime identity differs")
    reader.ancestor(preflight_ref["commit"], parameters["launch_receipt_ref"]["commit"])
    resources_raw = (output / "resources.json").read_bytes()
    resources = P.parse(resources_raw)
    P.validate_resources(resources)
    require(launch.get("solver_resources") == resources, "launch/resource receipt mismatch")
    require(launch.get("cleanup", {}).get("exit_code") == 0 and launch.get("container_log_exit_code") == 0,
            "solver cleanup/log preservation incomplete")
    for key in ("launch_stdout_ref", "launch_stderr_ref"):
        require(parameters[key]["commit"] == parameters["launch_receipt_ref"]["commit"], "container logs must share their launch-receipt freeze")
        A.merged_blob(reader, parameters[key])
    raw_inputs = inputs_path.read_bytes()
    inputs = P.parse(raw_inputs)
    inputs_by_id(inputs)
    commitment = A.check_custody(reader, parameters["custody_ref"], raw_inputs)
    require(preflight_result.get("inputs_sha256") == P.digest(raw_inputs), "preflight inputs differ from verified solve inputs")
    claim_commit, claim, claim_hash = C.read_claim(client, A.ATTEMPT_TAG)
    require(claim_commit == dispatch["claim_commit"] and claim.get("schema") == "p35-attempt-claim-v1" and
            claim.get("round") == plan["round"] and claim.get("job") == launch["job"] and
            claim.get("image_id") == launch["image_id"] and
            claim.get("readiness_ref") == request["readiness_ref"] and claim.get("custody_ref") == parameters["custody_ref"] and
            claim.get("inputs_sha256") == P.digest(raw_inputs) and claim.get("retry_allowed") is False,
            "solve does not bind the sole durable pre-start claim")
    run = output / "run"
    for name in ("features.jsonl", "answers.json", "features.log", "solver_log.txt"):
        local_path(str(run / name))
    raw_features, raw_answers = (run / "features.jsonl").read_bytes(), (run / "answers.json").read_bytes()
    require(len(raw_features) <= 64 << 20, "feature artifact exceeds registered recount parser limit")
    features = [P.parse(line) for line in raw_features.splitlines() if line.strip()]
    require(len(features) == 201, "exactly 201 physical feature rows required")
    answers = P.parse(raw_answers)
    answer_provenance(answers, raw_inputs, raw_features)
    cal_raw = reader.read_at(checked["readiness_ref"]["commit"], "audit/p33/solver/CAL.json")
    require(P.digest(cal_raw) == P.CAL_SHA, "frozen calibration pin differs")
    verified = verify_records(inputs, features, answers, P.parse(cal_raw))
    roster, roster_raw, roster_ref = checked_roster(reader, checked)
    recount_source = plan["evaluation"]["score_recount_source"]
    require(checked["sources"]["adapter_files"].get(recount_source["path"]) == recount_source["sha256"] and
            P.file_sha(ROOT / recount_source["path"]) == recount_source["sha256"], "independent recount source not pinned")
    recount_out = control / "LM6_RECOUNT.json"
    require(not os.path.lexists(recount_out), "independent recount output already exists")
    command = [sys.executable, "-I", str(ROOT / recount_source["path"]), "--features", str(run / "features.jsonl"),
               "--model", str(model), "--report", str(recount_out), "--expected-count", "201"]
    with (control / "recount.stdout.txt").open("xb") as stdout, (control / "recount.stderr.txt").open("xb") as stderr:
        # No new session, nested wrapper or added allowance: common phase budget
        # accounts for this child and the verifying parent in one process group.
        completed = subprocess.run(command, stdout=stdout, stderr=stderr)
    recount = P.read(recount_out)
    require(completed.returncode == 0 and recount.get("status") == "PASS" and
            recount.get("rule_id") == "p35-independent-lm6-recount-v1-20261219" and
            recount.get("saved_scores_preserved") is True and recount.get("rows_reordered") is False,
            "independent saved-score recount failed")
    counts = recount["counts"]
    require(all(counts.get(key) == 201 for key in ("expected_rows", "physical_rows", "unique_ids", "validated_candidates", "scores_within_bound")) and
            counts.get("failed_rows") == counts.get("skipped_rows") == 0 and not recount.get("errors"), "score recount is incomplete")
    require(recount["production_model_pin"]["sha256"] == P.MODEL_SHA and
            recount.get("input", {}).get("sha256") == P.digest(raw_features) and
            P.file_sha(run / "features.jsonl") == P.digest(raw_features) and
            P.file_sha(inputs_path) == P.digest(raw_inputs) and P.file_sha(run / "answers.json") == P.digest(raw_answers),
            "model pin or input/output bytes changed during verification")
    w_source = plan["evaluation"]["w_diagnostic_source"]
    require(w_source["path"] == W_SOURCE and checked["sources"]["adapter_files"].get(W_SOURCE) == w_source["sha256"] and
            P.file_sha(ROOT / W_SOURCE) == w_source["sha256"], "W diagnostic source not pinned")
    w_out = control / "W_DIAGNOSTIC.json"
    require(not os.path.lexists(w_out), "W diagnostic output already exists")
    command = [sys.executable, "-I", str(ROOT / W_SOURCE), "--features", str(run / "features.jsonl"),
               "--model", str(model), "--report", str(w_out), "--expected-count", "201"]
    with (control / "w_diagnostic.stdout.txt").open("xb") as stdout, (control / "w_diagnostic.stderr.txt").open("xb") as stderr:
        # Diagnostic only: same bounded phase, no new session or allowance. It decides nothing.
        completed = subprocess.run(command, stdout=stdout, stderr=stderr)
    w_report = P.read(w_out)
    require(completed.returncode == 0 and w_report.get("status") == "PASS" and w_report.get("rule_id") == W_RULE_ID and
            w_report.get("diagnostic_only") is True and w_report.get("input", {}).get("sha256") == P.digest(raw_features) and
            set(w_report.get("rows", {})) == IDS and not w_report.get("errors"), "W diagnostic incomplete")
    verified.update({"inputs_sha256": P.digest(raw_inputs), "features_sha256": P.digest(raw_features),
                     "answers_sha256": P.digest(raw_answers), "model_scores_recomputed": True,
                     "score_recount_sha256": P.file_sha(recount_out), "model_sha256": P.MODEL_SHA,
                     "w_diagnostic_sha256": P.file_sha(w_out),
                     "readiness_ref": request["readiness_ref"], "plan_ref": request["plan_ref"],
                     "custody_ref": parameters["custody_ref"], "roster_sha256": P.digest(roster_raw)})
    write_new(control / "VERIFIED.json", verified)
    write_new(control / "SINGLE_SOLVE_CLAIM.json", {"claim_commit": claim_commit, "claim_sha256": claim_hash, "claim": claim})
    # These descriptions tell the coordinator exactly which immutable bytes the
    # later merged output freeze must bind. No manifest is auto-approved here.
    source_files = {"inputs": inputs_path, "features": run / "features.jsonl", "answers": run / "answers.json",
                    "verified": control / "VERIFIED.json", "score_recount": recount_out, "w_diagnostic": w_out,
                    "resources": output / "resources.json", "prestart_claim": control / "SINGLE_SOLVE_CLAIM.json",
                    "solver_log": run / "solver_log.txt", "features_log": run / "features.log"}
    return {"status": "COMPLETE", "phase": "verify", "n": 201, "witnesses": 1608,
            "verified_sha256": P.file_sha(control / "VERIFIED.json"), "score_recount_sha256": P.file_sha(recount_out),
            "files_to_freeze": {role: {"local_path": str(path), "sha256": P.file_sha(path)} for role, path in source_files.items()},
            "merged_files_to_freeze": {"custody_commitment": parameters["custody_ref"], "review_roster": roster_ref,
                                       "launch_receipt": parameters["launch_receipt_ref"],
                                       "container_stdout": parameters["launch_stdout_ref"], "container_stderr": parameters["launch_stderr_ref"]},
            "model_scores_recomputed": True, "known_letter_reference_loaded": False,
            "next_required_action": "Merge complete output freeze and phase receipt before producing any reader packet"}


def load_freeze(reader, checked, plan, request, reference):
    require(reference["path"] == plan["evaluation"]["paths"]["output_freeze"], "unregistered output-freeze path")
    manifest = A.merged_json(reader, reference)
    require(set(manifest) == {"schema", "scope", "readiness_ref", "plan_ref", "source_protocol_sha256", "files"} and
            manifest["schema"] == "p35-adopted-output-freeze-v1" and manifest["scope"] == A.SCOPE and
            manifest["readiness_ref"] == request["readiness_ref"] and manifest["plan_ref"] == request["plan_ref"] and
            manifest["source_protocol_sha256"] == P.PROTOCOL_SHA and set(manifest["files"]) == FREEZE_ROLES,
            "complete reviewed output freeze required")
    blobs, used_paths = {}, set()
    for role, item in manifest["files"].items():
        require(set(item) == {"path", "sha256"}, "freeze role fields differ")
        path = A.relative_path(item["path"])
        require(path.startswith(plan["round"] + "/") and path not in used_paths, "freeze paths must be distinct and round-scoped")
        used_paths.add(path)
        A.hex_value(item["sha256"], 64)
        raw = reader.read_at(reference["commit"], path)
        require(P.digest(raw) == item["sha256"], "frozen output bytes differ: " + role)
        blobs[role] = raw
    require(manifest["files"]["verified"]["path"] == plan["evaluation"]["paths"]["verified"] and
            manifest["files"]["score_recount"]["path"] == plan["evaluation"]["paths"]["score_recount"], "planned verification paths changed")
    verification_ref = request["predecessors"][C.PHASES.index("verify")]
    verification_receipt = A.merged_json(reader, verification_ref)
    require(verification_receipt.get("phase") == "verify" and verification_receipt.get("status") == "COMPLETE" and
            verification_receipt["result"].get("verified_sha256") == P.digest(blobs["verified"]) and
            verification_receipt["result"].get("score_recount_sha256") == P.digest(blobs["score_recount"]),
            "output freeze does not bind the sole completed bounded verification phase")
    reader.ancestor(verification_ref["commit"], reference["commit"])
    verified_files = verification_receipt["result"].get("files_to_freeze", {})
    merged_files = verification_receipt["result"].get("merged_files_to_freeze", {})
    require(set(verified_files) == LOCAL_FREEZE_ROLES and set(merged_files) == MERGED_FREEZE_ROLES,
            "verification receipt does not declare all frozen roles")
    for role, item in verified_files.items():
        require(set(item) == {"local_path", "sha256"} and isinstance(item["local_path"], str) and
                Path(item["local_path"]).is_absolute() and item["sha256"] == manifest["files"][role]["sha256"],
                "verification receipt/frozen local role differs: " + role)
    for role, original_ref in merged_files.items():
        A.reference(original_ref)
        reader.ancestor(original_ref["commit"], verification_ref["commit"])
        require(original_ref["sha256"] == manifest["files"][role]["sha256"] and
                A.merged_blob(reader, original_ref) == blobs[role],
                "verification receipt/frozen merged role differs: " + role)
    inputs, verified = P.parse(blobs["inputs"]), P.parse(blobs["verified"])
    inputs_by_id(inputs)
    require(verified.get("schema") == "p35-adopted-verification-v1" and verified.get("scope") == A.SCOPE and
            verified.get("n") == 201 and verified.get("all_witnesses_valid") is True and
            verified.get("total_witnesses") == 1608 and verified.get("model_scores_recomputed") is True and
            verified.get("readiness_ref") == request["readiness_ref"] and verified.get("plan_ref") == request["plan_ref"],
            "frozen verification is not complete")
    for key, role in (("inputs_sha256", "inputs"), ("features_sha256", "features"), ("answers_sha256", "answers"),
                      ("score_recount_sha256", "score_recount"), ("w_diagnostic_sha256", "w_diagnostic"),
                      ("roster_sha256", "review_roster")):
        require(verified.get(key) == P.digest(blobs[role]), "verification/freeze hash differs")
    require(verified.get("model_sha256") == P.MODEL_SHA, "frozen model pin differs")
    P.validate_resources(P.parse(blobs["resources"]))
    answers = P.parse(blobs["answers"])
    answer_provenance(answers, blobs["inputs"], blobs["features"])
    cal_raw = reader.read_at(checked["readiness_ref"]["commit"], "audit/p33/solver/CAL.json")
    require(P.digest(cal_raw) == P.CAL_SHA, "calibration pin differs")
    replayed = verify_records(inputs, [P.parse(line) for line in blobs["features"].splitlines() if line.strip()], answers, P.parse(cal_raw))
    require(all(verified.get(key) == value for key, value in replayed.items()), "frozen primary/witness/classifier was substituted")
    recount = P.parse(blobs["score_recount"])
    require(recount.get("status") == "PASS" and recount.get("saved_scores_preserved") is True and recount.get("rows_reordered") is False and
            recount.get("rule_id") == "p35-independent-lm6-recount-v1-20261219" and
            recount.get("input", {}).get("sha256") == P.digest(blobs["features"]) and
            all(recount["counts"].get(key) == 201 for key in ("expected_rows", "physical_rows", "unique_ids", "validated_candidates", "scores_within_bound")) and
            recount["counts"].get("failed_rows") == recount["counts"].get("skipped_rows") == 0 and not recount.get("errors"),
            "frozen independent model-score recount incomplete")
    w_report = P.parse(blobs["w_diagnostic"])
    require(w_report.get("status") == "PASS" and w_report.get("rule_id") == W_RULE_ID and w_report.get("diagnostic_only") is True and
            w_report.get("input", {}).get("sha256") == P.digest(blobs["features"]) and set(w_report.get("rows", {})) == IDS,
            "frozen W diagnostic incomplete")
    roster, roster_raw, roster_ref = checked_roster(reader, checked)
    require(blobs["review_roster"] == roster_raw, "output freeze contains another roster")
    commitment = A.check_custody(reader, verified["custody_ref"], blobs["inputs"])
    require(P.encode(commitment) == blobs["custody_commitment"], "pre-start custody commitment changed")
    require(verified["custody_ref"]["commit"] != reference["commit"], "custody must precede output freeze")
    reader.ancestor(verified["custody_ref"]["commit"], reference["commit"])
    launch, claim = P.parse(blobs["launch_receipt"]), P.parse(blobs["prestart_claim"])
    require(launch["status"] == "SOLVE_COMPLETE_UNVERIFIED" and launch["readiness_ref"] == request["readiness_ref"] and
            launch["plan_ref"] == request["plan_ref"] and launch["custody_ref"] == verified["custody_ref"] and
            launch["solver_resources"] == P.parse(blobs["resources"]) and
            launch["dispatch"]["claim_commit"] == claim["claim_commit"] and
            P.digest(P.encode(claim["claim"])) == claim["claim_sha256"] and
            claim["claim"]["readiness_ref"] == request["readiness_ref"] and
            claim["claim"]["custody_ref"] == verified["custody_ref"] and claim["claim"]["job"] == launch["job"] and
            claim["claim"]["inputs_sha256"] == P.digest(blobs["inputs"]) and claim["claim"]["retry_allowed"] is False,
            "frozen single-solve evidence differs")
    return manifest, blobs, verified, roster


def whole_packet(verified, roster_raw):
    primaries = P.indexed(verified["primaries"], IDS)
    return {"schema": "p35-adopted-reader-packet-v1", "phase": "WHOLE_TEXT",
            "instructions": INITIAL_INSTRUCTIONS, "instructions_sha256": P.digest(INITIAL_INSTRUCTIONS.encode()),
            "roster_sha256": P.digest(roster_raw), "primary_record_sha256": P.digest(P.encode(verified)),
            "records": [{"id": cid, "plaintext": R.letters(primaries[cid]["candidate"]["plaintext"], 97)} for cid in sorted(IDS)]}


def ordered(reader, older, newer, message):
    require(older["commit"] != newer["commit"], message)
    reader.ancestor(older["commit"], newer["commit"])
    reader.ancestor(newer["commit"], reader.main)


def read_review_doc(reader, plan, reference, phase, freeze_ref, verified_raw, roster_raw):
    key = "whole_text_reviews" if phase == "WHOLE_TEXT" else "lag_block_reviews"
    require(reference["path"] == plan["evaluation"]["paths"][key], "review document path differs")
    doc = A.merged_json(reader, reference)
    instructions = INITIAL_INSTRUCTIONS if phase == "WHOLE_TEXT" else BLOCK_INSTRUCTIONS
    require(doc.get("schema") == "p35-adopted-readability-reviews-v1" and doc.get("scope") == A.SCOPE and
            doc.get("phase") == phase and doc.get("instructions_sha256") == P.digest(instructions.encode()) and
            doc.get("roster_sha256") == P.digest(roster_raw) and doc.get("primary_record_sha256") == P.digest(verified_raw),
            "reviews do not bind the frozen instructions/roster/primaries")
    ordered(reader, freeze_ref, reference, "reviews must follow output freeze")
    P.indexed(doc["records"], IDS)
    return doc


def reviewer_rows(record, roster):
    designated = {row["reader_id"]: row for row in roster["reviewers"]}
    reviews = record.get("reviews")
    require(isinstance(reviews, list) and len(reviews) == 2, "two designated reader records required")
    rows = {}
    for review in reviews:
        ident = review.get("reader_id")
        require(ident in designated and ident not in rows and review.get("identity") == designated[ident]["identity"],
                "reader identity/version differs from fixed roster")
        require(review.get("verdict") in {"PASS", "FAIL", "NOT_ESTABLISHED"} and
                isinstance(review.get("reason"), str) and review["reason"].strip() and
                isinstance(review.get("prior_exposure"), str) and bool(review["prior_exposure"].strip()) and
                type(review.get("target_recognized")) is bool and type(review.get("access_breach")) is bool,
                "reader verdict/reason/exposure/access disclosure missing")
        rows[ident] = review
    require(set(rows) == set(designated), "missing designated reader")
    return rows


def check_segmentation(review, plaintext):
    segmentation = review.get("segmentation")
    if review["verdict"] == "PASS" or segmentation is not None:
        require(isinstance(segmentation, str), "segmentation must be literal text")
        allowed = set(R.AZ + R.AZ.lower() + string.punctuation + " \t\r\n")
        require(set(segmentation) <= allowed, "reading may add only ASCII spacing/punctuation/case")
        require("".join(ch for ch in segmentation.upper() if ch in R.AZ) == plaintext, "reading repairs, drops or reorders letters")
    unexplained = review.get("unexplained_positions")
    require(isinstance(unexplained, list) and all(type(i) is int and 0 <= i < 97 for i in unexplained) and
            unexplained == sorted(set(unexplained)), "unexplained positions must be explicit distinct indices")
    if review["verdict"] == "PASS":
        require(unexplained == [], "PASS cannot leave unexplained characters")


def initial_reviews(reader, plan, freeze_ref, reference, verified, blobs, roster):
    doc = read_review_doc(reader, plan, reference, "WHOLE_TEXT", freeze_ref, blobs["verified"], blobs["review_roster"])
    packet_ref = A.reference(doc["packet_ref"])
    require(packet_ref["path"] == plan["evaluation"]["paths"]["whole_text_packet"], "initial review packet path differs")
    ordered(reader, freeze_ref, packet_ref, "reader packet must follow output freeze")
    # The immutable packet may be published with its judgments; it must already
    # be the exact fixed packet and cannot postdate that judgment freeze.
    reader.ancestor(packet_ref["commit"], reference["commit"])
    require(A.merged_blob(reader, packet_ref) == P.encode(whole_packet(verified, blobs["review_roster"])), "reviewed initial packet differs")
    primaries, records = P.indexed(verified["primaries"], IDS), P.indexed(doc["records"], IDS)
    for cid in sorted(IDS):
        for review in reviewer_rows(records[cid], roster).values():
            check_segmentation(review, primaries[cid]["candidate"]["plaintext"])
    return doc


def lag_packet(verified, roster_raw, whole_ref, whole):
    primaries, first = P.indexed(verified["primaries"], IDS), P.indexed(whole["records"], IDS)
    records = []
    for cid in sorted(IDS):
        candidate = primaries[cid]["candidate"]
        lag, text = candidate["claim"]["lag"], candidate["plaintext"]
        records.append({"id": cid, "plaintext": text, "lag": lag,
                        "blocks": [{"start": i, "end": min(i + lag, 97), "text": text[i:min(i + lag, 97)]} for i in range(0, 97, lag)],
                        "frozen_initial_reviews": first[cid]["reviews"]})
    return {"schema": "p35-adopted-reader-packet-v1", "phase": "LAG_BLOCKS",
            "instructions": BLOCK_INSTRUCTIONS, "instructions_sha256": P.digest(BLOCK_INSTRUCTIONS.encode()),
            "roster_sha256": P.digest(roster_raw), "primary_record_sha256": P.digest(P.encode(verified)),
            "whole_text_reviews_ref": whole_ref, "records": records}


def all_reviews(reader, plan, parameters, verified, blobs, roster):
    freeze_ref, whole_ref, blocks_ref = (parameters[k] for k in ("output_freeze_ref", "whole_text_reviews_ref", "lag_block_reviews_ref"))
    whole = initial_reviews(reader, plan, freeze_ref, whole_ref, verified, blobs, roster)
    blocks = read_review_doc(reader, plan, blocks_ref, "LAG_BLOCKS", freeze_ref, blobs["verified"], blobs["review_roster"])
    ordered(reader, whole_ref, blocks_ref, "block reviews must follow initial reviews")
    require(blocks.get("whole_text_reviews_ref") == whole_ref, "block review binds different initial judgments")
    packet_ref = A.reference(blocks["packet_ref"])
    require(packet_ref["path"] == plan["evaluation"]["paths"]["lag_block_packet"], "lag packet path differs")
    ordered(reader, whole_ref, packet_ref, "lag packet must follow frozen initial judgments")
    reader.ancestor(packet_ref["commit"], blocks_ref["commit"])
    require(A.merged_blob(reader, packet_ref) == P.encode(lag_packet(verified, blobs["review_roster"], whole_ref, whole)), "reviewed lag packet differs")
    first, last, primaries = P.indexed(whole["records"], IDS), P.indexed(blocks["records"], IDS), P.indexed(verified["primaries"], IDS)
    outcomes = {}
    for cid in sorted(IDS):
        initial, final = reviewer_rows(first[cid], roster), reviewer_rows(last[cid], roster)
        lag = primaries[cid]["candidate"]["claim"]["lag"]
        spans = [[i, min(i + lag, 97)] for i in range(0, 97, lag)]
        passed, breaches, recognized = [], [], []
        for ident in sorted(initial):
            before, after = initial[ident], final[ident]
            require(after.get("segmentation") == before.get("segmentation"), "lag review changes frozen segmentation")
            require(after.get("lag_blocks") == spans and isinstance(after.get("unexplained_counts"), list) and
                    len(after["unexplained_counts"]) == len(spans) and
                    all(type(n) is int and 0 <= n <= hi - lo for n, (lo, hi) in zip(after["unexplained_counts"], spans)),
                    "every lag block needs an explicit unexplained-character count")
            if after["verdict"] == "PASS":
                require(before["verdict"] == "PASS" and after["unexplained_counts"] == [0] * len(spans),
                        "block PASS cannot repair an initial failure or unexplained suffix")
            # F5: an access breach (forbidden repository/tool/target/custody/clue access) invalidates the review. Merely
            # recognising Kryptos content does not: both reader models know the published clue words from training (a
            # disclosed prior exposure), so a correct K4 reading would almost surely be recognised. Treating recognition
            # as a breach would make a true solution unreachable. Recognition is recorded and reported, never hidden.
            breach = before["access_breach"] or after["access_breach"]
            breaches.append(breach)
            recognized.append(before["target_recognized"] or after["target_recognized"])
            passed.append(before["verdict"] == after["verdict"] == "PASS" and not breach)
        outcomes[cid] = {"whole_text_and_blocks_pass": all(passed), "access_breach": any(breaches),
                         "target_recognized": any(recognized)}
    return whole, blocks, outcomes


def reconstruct_custody(inputs, private, commitment, expected_identity, expected_readiness_ref):
    """Pure validation; artificial tests supply their own declared toy identity."""
    require(private["source_identity"] == expected_identity, "private source identity differs from admitted identity")
    provenance = private["source_provenance"]
    require(set(provenance) == {"source_commit_checked", "readiness_ref"} and
            provenance["readiness_ref"] == expected_readiness_ref, "private source provenance differs")
    A.hex_value(provenance["source_commit_checked"], 40)
    mapping, cb = P.indexed(private["mapping"], IDS), inputs_by_id(inputs)
    originals = [cid for cid, row in mapping.items() if row.get("role") == "source"]
    require(len(originals) == 1, "custody must identify exactly one source")
    source_id = originals[0]
    require(P.digest(cb[source_id]["ciphertext"].encode("ascii")) == expected_identity["normalized_sha256"],
            "revealed normalized source identity differs")
    seed = bytes.fromhex(private["placement_seed_hex"])
    from production import construct_records  # only after reveal gates in production
    expected_inputs, expected_private, expected_commitment = construct_records(cb[source_id]["ciphertext"], seed,
        private["source_identity"], private["source_provenance"])
    require(expected_inputs == inputs and expected_private == private and expected_commitment == commitment,
            "private mapping/permutations do not reconstruct the complete original preparation")
    return source_id


def reveal_source(reader, plan, parameters, inputs, commitment_raw, readiness_ref, custody_ref):
    reveal_ref, blocks_ref = parameters["custody_reveal_ref"], parameters["lag_block_reviews_ref"]
    require(reveal_ref["path"] == plan["evaluation"]["paths"]["custody_reveal"], "unregistered custody reveal path")
    ordered(reader, blocks_ref, reveal_ref, "custody reveal must be a distinct later merged commit")
    reader.absent_in_history(reveal_ref["path"], blocks_ref["commit"])
    reveal = A.merged_json(reader, reveal_ref)
    require(set(reveal) == {"schema", "scope", "commitment_sha256", "private_custody"} and
            reveal["schema"] == "p35-adopted-custody-reveal-v1" and reveal["scope"] == A.SCOPE and
            reveal["commitment_sha256"] == P.digest(commitment_raw), "custody reveal does not bind the original commitment")
    private, commitment = reveal["private_custody"], P.parse(commitment_raw)
    require(set(private) == {"schema", "scope", "placement_seed_hex", "null_seed_hex", "mapping", "source_identity", "source_provenance"} and
            private["schema"] == "p35-adopted-private-custody-v1" and private["scope"] == A.SCOPE and
            P.digest(P.encode(private)) == commitment["private_custody_sha256"], "private custody bytes differ")
    seed = bytes.fromhex(private["placement_seed_hex"])
    require(len(seed) == 32 and seed != P.SEED and private["null_seed_hex"] == P.SEED.hex() and
            P.digest(seed) == commitment["placement_seed_sha256"] and P.digest(P.SEED) == commitment["null_seed_sha256"] and
            P.digest(P.encode(inputs)) == commitment["inputs_sha256"], "custody seed/input commitment differs")
    source_id = reconstruct_custody(inputs, private, commitment, A.TARGET_IDENTITY, readiness_ref)
    reader.ancestor(readiness_ref["commit"], private["source_provenance"]["source_commit_checked"])
    reader.ancestor(private["source_provenance"]["source_commit_checked"], custody_ref["commit"])
    return source_id, private


def blind_result(verified, source_id, review_outcomes, evidence, w_report=None):
    primaries = P.indexed(verified["primaries"], IDS)
    scores = {cid: R.number(row["candidate"]["lm6"]) for cid, row in primaries.items()}
    null_ids = sorted(IDS - {source_id})
    score_tail = sum(scores[cid] >= scores[source_id] for cid in null_ids)
    p_score = (1 + score_tail) / 201
    primary = primaries[source_id]
    confident = primary["label"] == "O3" and primary["confidence"] >= .5
    clean = not any(row["access_breach"] for row in review_outcomes.values())
    signal = confident and p_score <= .01
    readable = review_outcomes[source_id]["whole_text_and_blocks_pass"]
    # F1: W is reported beside the reader verdicts and decides nothing. A reader PASS with a W FAIL (or the reverse)
    # is a disagreement that goes to Tyler with the block scores before the clue phase.
    w_rows = (w_report or {}).get("rows", {})
    w_source = w_rows.get(source_id)
    w_fields = {"w_diagnostic_available": w_source is not None,
                "w_source": w_source, "w_null_pass_count": sum(1 for cid in null_ids if w_rows.get(cid, {}).get("pass")),
                "w_reader_disagreement": w_source is not None and bool(w_source["pass"]) != bool(readable),
                "w_decides_outcome": False}
    return {"schema": "p35-adopted-blind-evaluation-v1", **w_fields, "scope": A.SCOPE, "status": "COMPLETE",
            "source_id": source_id, "n_nulls": 200, "source_saved_lm6": scores[source_id],
            "score_tail_count_ge": score_tail, "score_rank_strict": 1 + sum(scores[cid] > scores[source_id] for cid in null_ids),
            "p_score": p_score, "label": primary["label"], "confidence": primary["confidence"],
            "classifier_and_score_signal": signal, "whole_text_and_blocks_pass": readable,
            "review_access_clean": clean, "all_97_witness_positions_verified": True,
            "source_recognized_by_a_reader": bool(review_outcomes[source_id]["target_recognized"]),
            "null_recognized_by_a_reader": sum(1 for cid in null_ids if review_outcomes[cid]["target_recognized"]),
            "known_letter_reference_loaded": False, "candidate_for_independent_verification": False,
            "disposition": "PENDING_SECONDARY_CLUE_CHECK" if signal and readable and clean else
                           "INVALID_REVIEW_ACCESS" if not clean else "NO_SIGNAL_WITH_THIS_SEARCH",
            "null_records": [{"id": cid, "saved_lm6": scores[cid], "label": primaries[cid]["label"],
                              "confidence": primaries[cid]["confidence"], **review_outcomes[cid]} for cid in null_ids],
            "evidence": evidence, "limitations": "Exploratory fixed search; no family exclusion, plaintext uniqueness or verified-solution claim"}


def load_published_positions(reader, metadata):
    """Called only after output/reviews/reveal reconstruction, in clue phase.

    The declared literal is parsed, never imported or executed. A source whose
    representation is not an approved literal fails; no fallback opens others.
    """
    require(set(metadata) == {"commit", "path", "sha256", "format", "symbol", "index_base"}, "canonical reference metadata differs")
    raw = A.merged_blob(reader, {key: metadata[key] for key in ("commit", "path", "sha256")})
    if metadata["format"] == "json_positions":
        value = P.parse(raw)[metadata["symbol"]]
    elif metadata["format"] == "python_literal_positions":
        tree = ast.parse(raw.decode("utf-8"), filename=metadata["path"])
        matches = []
        for node in tree.body:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
            if any(isinstance(target, ast.Name) and target.id == metadata["symbol"] for target in targets):
                matches.append(node.value)
        require(len(matches) == 1, "canonical positions assignment is missing/ambiguous")
        value = ast.literal_eval(matches[0])
    else:
        raise ValueError("unsupported canonical literal representation")
    entries = list(value.items()) if isinstance(value, dict) else value
    require(isinstance(entries, (list, tuple)), "canonical positions must be literal pairs or a mapping")
    require(type(metadata["index_base"]) is int and metadata["index_base"] in (0, 1), "canonical index base differs")
    positions = {}
    for entry in entries:
        require(isinstance(entry, (list, tuple)) and len(entry) == 2, "canonical position entry differs")
        index, letters = entry
        require(type(index) is int and isinstance(letters, str) and letters and set(letters) <= set(R.AZ), "invalid literal position/letters")
        for offset, ch in enumerate(letters):
            at = index - metadata["index_base"] + offset
            require(0 <= at < 97 and at not in positions, "canonical position overlap/out-of-range")
            positions[at] = ch
    require(len(positions) == 24, "exactly 24 published positions required")
    return sorted(positions.items())


def clue_disposition(blind, matches):
    """F4. Returns (disposition, candidate, owner_decision_required_d3) for the one fixed source primary."""
    require(type(matches) is int and 0 <= matches <= 24, "match count out of range")
    eligible = blind["classifier_and_score_signal"] and blind["whole_text_and_blocks_pass"] and blind["review_access_clean"]
    if not blind["review_access_clean"]:
        return "INVALID_REVIEW_ACCESS", False, False
    if not eligible:
        return "NO_SIGNAL_WITH_THIS_SEARCH", False, False
    if matches == 24:
        return "CANDIDATE_FOR_INDEPENDENT_VERIFICATION", True, False
    # An eligible reading that disagrees with any confirmed position is a REJECTED CONFIGURATION (draft §9;
    # r53/BLIND_RULES.md item 4). 20-23/24 is still rejected, but Tyler is told under D-3; no claim is made.
    return "REJECTED_CONFIGURATION", False, matches >= 20


def run_phase(phase, *, request, control, client, reader, checked, plan):
    require(phase in PHASES and request.get("phase") == phase, "unsupported post-solve phase")
    require(plan["phases"][phase]["adapter"] == SOURCE_PATH and
            checked["sources"]["adapter_files"].get(SOURCE_PATH) == P.file_sha(__file__), "post-solve adapter is not the reviewed pinned source")
    parameters = request.get("parameters")
    require(isinstance(parameters, dict) and set(parameters) == PARAMETERS[phase], "phase parameters differ")
    for key, value in parameters.items():
        if key.endswith("_ref"):
            A.reference(value)
    control = Path(control).resolve(strict=True)
    require(control.is_dir() and os.getpgrp() == os.getpid(), "bounded same-group phase controller required")
    if phase == "verify":
        return verification_phase(parameters, control, client, reader, checked, plan, request)
    if phase in ("whole_text_packet", "lag_block_packet"):
        reader.absent_in_history(plan["evaluation"]["paths"]["custody_reveal"], reader.main)
    manifest, blobs, verified, roster = load_freeze(reader, checked, plan, request, parameters["output_freeze_ref"])
    if phase == "whole_text_packet":
        packet = whole_packet(verified, blobs["review_roster"])
        write_new(control / "WHOLE_TEXT_PACKET.json", packet)
        return {"status": "COMPLETE", "phase": phase, "packet_sha256": P.digest(P.encode(packet)),
                "planned_packet_path": plan["evaluation"]["paths"][phase], "n": 201,
                "known_letter_reference_loaded": False, "custody_mapping_loaded": False}
    if phase == "lag_block_packet":
        whole = initial_reviews(reader, plan, parameters["output_freeze_ref"], parameters["whole_text_reviews_ref"], verified, blobs, roster)
        packet = lag_packet(verified, blobs["review_roster"], parameters["whole_text_reviews_ref"], whole)
        write_new(control / "LAG_BLOCK_PACKET.json", packet)
        return {"status": "COMPLETE", "phase": phase, "packet_sha256": P.digest(P.encode(packet)),
                "planned_packet_path": plan["evaluation"]["paths"][phase], "n": 201,
                "whole_text_reviews_ref": parameters["whole_text_reviews_ref"],
                "known_letter_reference_loaded": False, "custody_mapping_loaded": False}
    whole, blocks, reviews = all_reviews(reader, plan, parameters, verified, blobs, roster)
    source_id, private = reveal_source(reader, plan, parameters, P.parse(blobs["inputs"]), blobs["custody_commitment"],
                                      request["readiness_ref"], verified["custody_ref"])
    evidence = {key: parameters[key] for key in ("output_freeze_ref", "whole_text_reviews_ref", "lag_block_reviews_ref", "custody_reveal_ref")}
    blind = blind_result(verified, source_id, reviews, evidence, P.parse(blobs["w_diagnostic"]))
    if phase == "blind_evaluation":
        write_new(control / "BLIND_EVALUATION.json", blind)
        return {"status": "COMPLETE", "phase": phase, "report_sha256": P.digest(P.encode(blind)),
                "planned_report_path": plan["evaluation"]["paths"][phase], "source_id": source_id,
                "p_score": blind["p_score"], "disposition": blind["disposition"], "known_letter_reference_loaded": False}
    blind_ref = parameters["blind_evaluation_ref"]
    require(blind_ref["path"] == plan["evaluation"]["paths"]["blind_evaluation"], "blind-evaluation path differs")
    ordered(reader, parameters["custody_reveal_ref"], blind_ref, "blind evaluation must follow validated custody reveal")
    require(A.merged_blob(reader, blind_ref) == P.encode(blind), "merged blind evaluation does not match frozen evidence")
    # This is the first canonical published-letter source read in the sequence.
    positions = load_published_positions(reader, plan["evaluation"]["clue_reference"])
    primaries = P.indexed(verified["primaries"], IDS)
    matches = {cid: sum(primary["candidate"]["plaintext"][i] == ch for i, ch in positions) for cid, primary in primaries.items()}
    null_ids = sorted(IDS - {source_id})
    disposition, candidate, owner_d3 = clue_disposition(blind, matches[source_id])
    report = {"schema": "p35-adopted-clue-evaluation-v1", "scope": A.SCOPE, "status": "COMPLETE",
              "source_id": source_id, "matches": matches[source_id], "published_positions": 24,
              "secondary_match_tail_count_ge": sum(matches[cid] >= matches[source_id] for cid in null_ids),
              "p_matches_secondary": (1 + sum(matches[cid] >= matches[source_id] for cid in null_ids)) / 201,
              "p_score": blind["p_score"], "classifier_and_score_signal": blind["classifier_and_score_signal"],
              "whole_text_and_blocks_pass": blind["whole_text_and_blocks_pass"], "review_access_clean": blind["review_access_clean"],
              "all_97_witness_positions_verified": True, "candidate_for_independent_verification": candidate,
              "disposition": disposition,
              "owner_decision_required_d3": owner_d3, "w_reader_disagreement": blind.get("w_reader_disagreement"),
              "clue_reference": plan["evaluation"]["clue_reference"], "blind_evaluation_ref": blind_ref,
              "evidence": evidence, "null_records": [{"id": cid, "matches": matches[cid]} for cid in null_ids],
              "limitations": "Secondary exploratory diagnostic. This is never VERIFIED SOLUTION, a probability of truth, or a general family exclusion."}
    write_new(control / "CLUE_EVALUATION.json", report)
    return {"status": "COMPLETE", "phase": phase, "report_sha256": P.digest(P.encode(report)),
            "planned_report_path": plan["evaluation"]["paths"][phase], "disposition": report["disposition"],
            "candidate_for_independent_verification": candidate, "known_letter_reference_loaded": True}
