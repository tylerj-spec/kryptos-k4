#!/usr/bin/env python3
"""Main-push entry for the reviewed P35 workflow; no dispatch record is supplied.

This file is inert on import. It reads only one small metadata dispatch record
before admission. Scientific files remain unread until the bounded phase.
"""
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import production as D
import postfreeze as F

A, C, P, require = D.A, D.C, D.P, D.require
EXECUTION_PATH = "audit/p35/adoption_20261219/EXECUTE.json"
SOURCE_PATH = "audit/p35/adoption_20261219/workflow_entry.py"
FIELDS = {"schema", "phase", "readiness_ref", "plan_ref", "predecessors", "parameters"}


def round_path(plan, value):
    relative = A.relative_path(value)
    require(relative.startswith(plan["round"] + "/"), "workflow scientific paths must belong to the adopted round")
    return str(P.safe_path(D.ROOT, relative))


def dispatch(raw, runner_temp):
    require(isinstance(raw, bytes) and len(raw) <= 16384, "small dispatch metadata required")
    doc = P.parse(raw)
    require(set(doc) == FIELDS and doc["schema"] == "p35-main-phase-dispatch-v1"
            and doc["phase"] in C.PHASES[1:], "only a fixed Actions phase may be dispatched")
    for key in ("readiness_ref", "plan_ref"):
        A.reference(doc[key])
    require(isinstance(doc["predecessors"], list), "ordered predecessor metadata required")
    for reference in doc["predecessors"]:
        A.reference(reference)
    phase = doc["phase"]
    client, reader, checked, plan = D.checked_context(doc["readiness_ref"], doc["plan_ref"],
                                                     after_solve=phase in C.PHASES[2:])
    C.authenticated_job(client, reader, plan, phase)
    require(plan["workflow"]["event"] == "push", "this entry is restricted to the reviewed main-push workflow")
    require(reader.read_at(reader.main, EXECUTION_PATH) == raw, "dispatch is not the exact current-main record")
    require(checked["sources"]["adapter_files"].get(SOURCE_PATH) == P.file_sha(__file__),
            "workflow entry is not the reviewed pinned source")
    temp = Path(runner_temp)
    require(temp.is_absolute() and temp.is_dir() and not temp.is_symlink(), "actual runner temporary directory required")
    model = str(temp / "p35-model/lm6.bin")
    control = temp / ("p35-production-" + phase)
    parameters = doc["parameters"]
    require(isinstance(parameters, dict), "dispatch parameters must be an object")
    if phase == "preflight":
        require(set(parameters) == {"custody_ref", "escrow_ref", "prepared_path"}
                and len(doc["predecessors"]) == 1, "preflight dispatch parameters differ")
        for key in ("custody_ref", "escrow_ref"):
            A.reference(parameters[key])
        return D.launch(doc["readiness_ref"], doc["plan_ref"], parameters["custody_ref"], parameters["escrow_ref"],
                        doc["predecessors"][0], round_path(plan, parameters["prepared_path"]), model, control)
    expected = F.PARAMETERS[phase] - ({"model_path"} if phase == "verify" else set())
    require(set(parameters) == expected, "later-phase dispatch parameters differ")
    arguments = dict(parameters)
    for key, value in arguments.items():
        if key.endswith("_ref"):
            A.reference(value)
    if phase == "verify":
        for key in ("inputs_path", "solver_output"):
            arguments[key] = round_path(plan, arguments[key])
        arguments["model_path"] = model
    return D.later_phase(phase, doc["readiness_ref"], doc["plan_ref"], doc["predecessors"], arguments, control)


def main():
    receipt = {"schema": "p35-workflow-entry-result-v1", "status": "INCOMPLETE", "automatic_retries": 0}
    runner_temp = os.environ.get("RUNNER_TEMP", "")
    require(runner_temp and Path(runner_temp).is_absolute(), "RUNNER_TEMP is unavailable")
    try:
        path = P.safe_path(D.ROOT, EXECUTION_PATH)
        require(path.stat().st_size <= 16384, "dispatch metadata exceeds its size limit")
        result = dispatch(path.read_bytes(), runner_temp)
        receipt["status"] = result["status"]
    except Exception as exc:
        receipt["error"] = type(exc).__name__ + ": " + str(exc)
    D.write(Path(runner_temp) / "P35_ENTRY_RESULT.json", receipt)
    print(P.encode(receipt).decode(), end="", flush=True)
    return 0 if receipt["status"] in {"COMPLETE", "SOLVE_COMPLETE_UNVERIFIED"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
