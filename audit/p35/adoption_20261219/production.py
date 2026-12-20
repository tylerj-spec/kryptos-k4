#!/usr/bin/env python3
"""Prospective P35 custody preparation and one actual bounded launch integration.

No target/adoption values are bundled. Every entry point fails without actual
merged admission, production plan, source pins and custody/phase evidence.
Preparation belongs to the custodian workspace and stops for verified Library
escrow. Solver launch belongs to its authenticated first Actions attempt.
Importing this module performs no reads of target/model/claims and no execution.
"""
import argparse
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit/p35/launcher"))
import production_contract as C
import launch as L

A, P, R, require = C.A, C.P, C.R, C.require
READINESS_PATH = "audit/p35/adoption_20261219/READINESS.json"
PLAN_PATH = "audit/p35/adoption_20261219/PRODUCTION_PLAN.json"
SCRIPT_PATH = "audit/p35/adoption_20261219/production.py"
WRAPPER = ROOT / "audit/run_bounded_agg.py"
RUNTIME_TRANSFER_WALL_SECONDS = 900


def write_bytes(path, raw, private=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600 if private else 0o644)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    parent = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(parent)
    finally:
        os.close(parent)


def write(path, value, private=False):
    write_bytes(path, P.encode(value), private)


def fresh_external_path(path):
    absolute = Path(path).absolute()
    for parent in (absolute, *absolute.parents):
        require(not parent.is_symlink(), "symlink path refused")
        require(not (parent / ".git").exists(), "phase output must remain outside any Git checkout")
    resolved = absolute.resolve()
    require(not os.path.lexists(resolved) and resolved != ROOT and ROOT not in resolved.parents
            and resolved not in ROOT.parents, "fresh output outside the checkout required")
    return resolved


def workspace_identity():
    binding = {"host": socket.gethostname(), "uid": os.getuid(), "workspace": str(ROOT.resolve())}
    return {"provider": "custodian_workspace", "workspace_binding_sha256": P.digest(P.encode(binding))}


def checked_context(readiness_ref, plan_ref, client=None, *, after_solve=False):
    require(readiness_ref.get("path") == READINESS_PATH and plan_ref.get("path") == PLAN_PATH,
            "only the fixed adopted readiness/plan paths are accepted")
    client = C.Github() if client is None else client
    reader = P.GitReader(ROOT, client.live_main())
    checked, plan = (C.check_plan_after_solve if after_solve else C.check_plan)(reader, readiness_ref, plan_ref)
    require(P.file_sha(WRAPPER) == P.WRAPPER_SHA, "aggregate wrapper changed")
    require(client.live_main() == reader.main, "main moved during admission; nothing may start")
    return client, reader, checked, plan


def construct_records(ciphertext, seed, source_identity, provenance):
    """Pure reviewed stream composition; caller, not this helper, admits a source.

    Tests call this only on fixed public artificial letters/seed. The production
    worker supplies the exact admitted source and its one OS-generated seed.
    """
    R.letters(ciphertext, 97)
    require(isinstance(seed, bytes) and len(seed) == 32 and seed != P.SEED, "invalid private placement seed")
    permutations = [list(range(97))] + [P.permutation(97, P.HashStream(b"/null/", i)) for i in range(1, 201)]
    placement = P.permutation(201, P.HashStream(b"/placement/", seed=seed))
    challenges, mapping = [], []
    for position, source_index in enumerate(placement):
        case_id = f"X{position:03d}"
        vector = permutations[source_index]
        challenges.append({"id": case_id, "ciphertext": "".join(ciphertext[i] for i in vector)})
        mapping.append({"id": case_id, "role": "source" if source_index == 0 else "null",
                        "null_index": source_index, "permutation": vector})
    inputs = {"menu": P.MENU, "challenges": challenges}
    private = {"schema": "p35-adopted-private-custody-v1", "scope": A.SCOPE, "placement_seed_hex": seed.hex(),
               "null_seed_hex": P.SEED.hex(), "mapping": mapping, "source_identity": source_identity,
               "source_provenance": provenance}
    commitment = {"schema": "p35-adopted-custody-commitment-v1", "scope": A.SCOPE,
                  "null_seed_sha256": P.digest(P.SEED), "placement_seed_sha256": P.digest(seed),
                  "private_custody_sha256": P.digest(P.encode(private)), "inputs_sha256": P.digest(P.encode(inputs)),
                  "n": 201, "reveal_after": "WHOLE_TEXT_AND_LAG_BLOCKS_MERGED"}
    require(len(mapping) == 201 and sorted(row["null_index"] for row in mapping) == list(range(201)),
            "incomplete private mapping")
    counts = tuple(ciphertext.count(letter) for letter in R.AZ)
    require(all(tuple(row["ciphertext"].count(letter) for letter in R.AZ) == counts for row in challenges),
            "shuffle multiset mismatch")
    return inputs, private, commitment


def phase_proposal(reader, plan, plan_ref, readiness_ref, request):
    phase = request["phase"]
    return {"schema": "p35-production-phase-claim-v1", "phase": phase, "round": plan["round"],
            "plan_ref": plan_ref, "readiness_ref": readiness_ref, "allocation": plan["phases"][phase],
            "predecessors": [], "job": request["workspace"], "request_sha256": P.digest(P.encode(request)),
            "main_checked": reader.main, "claimed_utc": A.now(), "retry_allowed": False}


def prepare_intent(readiness_ref, plan_ref, control, private_out):
    client, reader, checked, plan = checked_context(readiness_ref, plan_ref)
    require(not reader.run("status", "--porcelain").strip(), "custodian source checkout must be clean")
    control = fresh_external_path(control)
    private_out = P.private_destination(private_out, control)
    fresh_external_path(private_out)
    endpoint = "/git/ref/heads/" + C.PREPARATION_BRANCH
    require(client.request("GET", endpoint, allow_404=True) is None, "preparation allocation already reserved")
    request = {"schema": "p35-production-request-v1", "phase": "prepare", "readiness_ref": readiness_ref,
               "plan_ref": plan_ref, "control": str(control), "private_out": str(private_out),
               "workspace": workspace_identity(), "main_checked": reader.main}
    control.mkdir(parents=True, mode=0o700, exist_ok=False)
    write(control / "REQUEST.json", request, private=True)
    write(control / "ADMISSION.json", checked)
    write(control / "CLAIM_PROPOSAL.json", phase_proposal(reader, plan, plan_ref, readiness_ref, request))
    return {"status": "AWAITING_CREATE_ONLY_PREPARATION_BRANCH", "branch": C.PREPARATION_BRANCH,
            "claim_payload_sha256": P.file_sha(control / "CLAIM_PROPOSAL.json"),
            "target_opened": False, "placement_seed_created": False}


def validate_remote_preparation(client, reader, plan, request, control):
    require(request["phase"] == "prepare" and request["control"] == str(control.resolve())
            and request["workspace"] == workspace_identity() and request["main_checked"] == reader.main,
            "preparation request/workspace/main changed")
    proposal = P.read(control / "CLAIM_PROPOSAL.json")
    require(set(proposal) == {"schema", "phase", "round", "plan_ref", "readiness_ref", "allocation", "predecessors",
                              "job", "request_sha256", "main_checked", "claimed_utc", "retry_allowed"}
            and proposal["schema"] == "p35-production-phase-claim-v1" and proposal["phase"] == "prepare"
            and proposal["round"] == plan["round"] and proposal["main_checked"] == reader.main
            and proposal["request_sha256"] == P.digest(P.encode(request))
            and proposal["readiness_ref"] == request["readiness_ref"] and proposal["plan_ref"] == request["plan_ref"]
            and proposal["allocation"] == plan["phases"]["prepare"] and proposal["predecessors"] == []
            and proposal["job"] == request["workspace"] and proposal["retry_allowed"] is False,
            "preparation claim proposal changed")
    commit, claim, digest = C.read_claim(client, C.PREPARATION_BRANCH, "heads")
    require(claim == proposal and digest == P.file_sha(control / "CLAIM_PROPOSAL.json"),
            "actual create-only preparation branch does not contain this exact claim")
    return {"claim_ref": "refs/heads/" + C.PREPARATION_BRANCH, "claim_commit": commit,
            "claim_sha256": digest, "claim": claim}


def bounded_phase(phase, request, plan, claim, control, predecessors, worker_environment=None):
    require(phase in C.PHASES, "unknown production phase")
    control = Path(control)
    write(control / "PHASE_STARTED.json", {"phase": phase, "utc": A.now(), "claim_commit": claim["claim_commit"],
                                           "retry_allowed": False, "worker_pid_not_yet_created": True})
    write(control / "PHASE_BUDGET.json", {"resource_budget": plan["phases"][phase]["resource_budget"]})
    write(control / "PHASE_CLAIM.json", claim)
    command = [sys.executable, "-B", "-I", str(WRAPPER), "--manifest", str(control / "PHASE_BUDGET.json"),
               "--log", str(control / "RESOURCES.json"), "--", sys.executable, "-B", "-I", str(Path(__file__).resolve()),
               "phase-worker", "--control", str(control)]
    result = {"schema": "p35-production-phase-result-v1", "status": "INCOMPLETE", "phase": phase,
              "plan_ref": request["plan_ref"], "readiness_ref": request["readiness_ref"],
              "predecessors": predecessors, "claim_commit": claim["claim_commit"], "claim_sha256": claim["claim_sha256"],
              "request_sha256": P.digest(P.encode(request)),
              "started_utc": A.now(), "retries": 0, "errors": [], "command": command}
    process = None
    worker_environment = dict(os.environ if worker_environment is None else worker_environment)
    worker_environment.update({name: "1" for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")})
    worker_environment["GOMAXPROCS"] = "1"
    try:
        with (control / "worker.stdout.txt").open("x") as stdout, (control / "worker.stderr.txt").open("x") as stderr:
            process = subprocess.Popen(command, stdout=stdout, stderr=stderr, env=worker_environment)
            result["wrapper_pid"] = process.pid
            process.wait(timeout=plan["phases"][phase]["resource_budget"]["max_wall_seconds"] + 15)
        result["resources"] = P.read(control / "RESOURCES.json")
        result["resource_log_sha256"] = P.file_sha(control / "RESOURCES.json")
        require(process.returncode == 0, "bounded phase returned nonzero")
        C.check_resources(result["resources"], plan["phases"][phase]["resource_budget"])
        result["result"] = P.read(control / "WORKER_RESULT.json")
        require(result["result"].get("status") == "COMPLETE", "phase worker result incomplete")
        result["status"] = "COMPLETE"
    except Exception as exc:
        result["errors"].append(type(exc).__name__ + ": " + str(exc))
        if (control / "RESOURCES.json").is_file() and "resources" not in result:
            result["resources"] = P.read(control / "RESOURCES.json")
            result["resource_log_sha256"] = P.file_sha(control / "RESOURCES.json")
    finally:
        result["wrapper_child_cleanup"] = {}
        try:
            cleanup_owned_wrapper_children(process, result["wrapper_child_cleanup"])
        except Exception as exc:
            result["status"] = "INCOMPLETE"
            result["errors"].append("owned child cleanup: " + type(exc).__name__ + ": " + str(exc))
        try:
            identity = P.read(control / "WORKER_STARTED.json") if (control / "WORKER_STARTED.json").is_file() else None
            result["worker_identity"] = identity
            require(identity is not None, "phase worker start proof missing")
            if identity:
                require(type(identity["pid"]) is int and identity["pid"] > 1 and identity["pgid"] == identity["pid"]
                        and isinstance(identity["start_ticks"], str) and identity["start_ticks"].isdigit(),
                        "invalid recorded phase process-group identity")
                try:
                    observed = Path(f"/proc/{identity['pid']}/stat").read_text()
                    require(observed[observed.rindex(")") + 2:].split()[19] == identity["start_ticks"],
                            "worker process identity reused; cannot signal it")
                except FileNotFoundError:
                    pass  # A surviving original group retains its PGID in the kernel.
                try:
                    os.killpg(identity["pgid"], signal.SIGKILL)
                except ProcessLookupError:
                    pass
                for _ in range(10):
                    survivors = group_survivors(identity["pgid"])
                    if not survivors:
                        break
                    time.sleep(.05)
                result["surviving_workers"] = survivors
                require(not survivors, "phase worker group survived cleanup")
        except Exception as exc:
            result["status"] = "INCOMPLETE"
            result["errors"].append("cleanup: " + type(exc).__name__ + ": " + str(exc))
        # A missing/invalid child receipt must not skip termination of the
        # wrapper we actually spawned. The missing child proof still fails the
        # phase; it never becomes a claim that zero child survivors were seen.
        try:
            if process is not None and process.poll() is None:
                process.kill()
                process.wait(timeout=5)
            result["wrapper_stopped"] = process is None or process.poll() is not None
            require(result["wrapper_stopped"], "aggregate wrapper survived cleanup")
        except Exception as exc:
            result["status"] = "INCOMPLETE"
            result["errors"].append("wrapper cleanup: " + type(exc).__name__ + ": " + str(exc))
        result["finished_utc"] = A.now()
        write(control / "PHASE_RESULT.json", result)
    require(result["status"] == "COMPLETE", "phase incomplete; allocation remains spent and no retry is allowed")
    return result


def process_info(pid):
    raw = Path(f"/proc/{pid}/stat").read_text()
    fields = raw[raw.rindex(")") + 2:].split()
    return {"pid": pid, "state": fields[0], "ppid": int(fields[1]),
            "pgid": int(fields[2]), "start_ticks": fields[19]}


def direct_children_of(pid):
    children = []
    for token in Path(f"/proc/{pid}/task/{pid}/children").read_text().split():
        try:
            child = process_info(int(token))
        except FileNotFoundError:
            continue
        require(child["ppid"] == pid, "wrapper child ancestry changed before cleanup")
        children.append(child)
    return children


def cleanup_owned_wrapper_children(process, report=None):
    """Use actual kernel parentage, independently of WORKER_STARTED.json.

    The live wrapper is stopped before its direct children are inspected, so it
    cannot launch another worker between enumeration and termination. Only a
    proven child session is group-signalled; a pre-session child is stopped and
    killed individually, never through the controller's own process group.
    """
    report = {} if report is None else report
    report.update({"wrapper_running": False, "children": []})
    if process is None or process.poll() is not None:
        return report
    report["wrapper_running"] = True
    require(type(process.pid) is int and process.pid > 1, "invalid owned wrapper PID")
    os.kill(process.pid, signal.SIGSTOP)
    wrapper = process_info(process.pid)
    for _ in range(20):
        if wrapper["state"] in {"T", "t", "Z"}:
            break
        time.sleep(.01)
        wrapper = process_info(process.pid)
    stopped = wrapper["state"] in {"T", "t", "Z"}
    report["wrapper_stop_observed"] = stopped
    for child in direct_children_of(process.pid):
        entry = {"identity": child, "survivors": []}
        report["children"].append(entry)
        try:
            os.kill(child["pid"], signal.SIGSTOP)
            actual = process_info(child["pid"])
        except ProcessLookupError:
            continue
        except FileNotFoundError:
            continue
        require(actual["start_ticks"] == child["start_ticks"] and actual["ppid"] == process.pid,
                "owned child identity changed; cannot signal it")
        if actual["pgid"] == child["pid"]:
            try:
                os.killpg(child["pid"], signal.SIGKILL)
            except ProcessLookupError:
                pass
            for _ in range(10):
                entry["survivors"] = group_survivors(child["pid"])
                if not entry["survivors"]:
                    break
                time.sleep(.05)
        else:
            # This child has not yet run the pinned wrapper's setsid setup;
            # no phase code can run in that state because its parent check
            # requires pid == pgid == sid before doing any target work.
            os.kill(child["pid"], signal.SIGKILL)
            try:
                remaining = process_info(child["pid"])
                entry["survivors"] = [] if remaining["state"] == "Z" else [remaining]
            except FileNotFoundError:
                pass
        require(not entry["survivors"], "proven wrapper child survived cleanup")
    require(stopped, "wrapper stop was not observed; cleanup is unresolved")
    return report


def group_survivors(pgid):
    members = []
    for path in Path("/proc").iterdir():
        if not path.name.isdigit():
            continue
        try:
            raw = (path / "stat").read_text()
            fields = raw[raw.rindex(")") + 2:].split()
            if int(fields[2]) == pgid and fields[0] != "Z":
                members.append({"pid": int(path.name), "start_ticks": fields[19]})
        except (FileNotFoundError, ProcessLookupError):
            continue
    return members


def prepare(control):
    control = Path(control).resolve(strict=True)
    request = P.read(control / "REQUEST.json")
    write(control / "PREPARATION_ENTRY.json", {"entered_utc": A.now(), "retry_allowed": False,
                                               "request_sha256": P.digest(P.encode(request))})
    client, reader, checked, plan = checked_context(request["readiness_ref"], request["plan_ref"])
    claim = validate_remote_preparation(client, reader, plan, request, control)
    require(not os.path.lexists(control / "PHASE_STARTED.json"), "preparation already started; never retry")
    require(not os.path.lexists(request["private_out"]), "private destination already reserved; never redraw")
    return bounded_phase("prepare", request, plan, claim, control, [])


def require_bounded_parent(control, budget):
    require(os.getpid() == os.getpgrp() == os.getsid(0), "phase worker must lead its aggregate process group")
    parent = Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0")
    required = {str(WRAPPER).encode(), str(control / "PHASE_BUDGET.json").encode(),
                str(control / "RESOURCES.json").encode()}
    require(required <= set(parent) and P.file_sha(WRAPPER) == P.WRAPPER_SHA,
            "phase worker is not launched by the pinned aggregate wrapper")
    require(P.read(control / "PHASE_BUDGET.json") == {"resource_budget": budget}, "phase allocation changed")


def prepare_worker(request, control, reader, plan):
    private_out = P.private_destination(request["private_out"], control)
    fresh_external_path(private_out)
    private_out.mkdir(parents=True, mode=0o700, exist_ok=False)
    # First and only target-file read in the preparation path, after admission,
    # actual branch claim, bounded-parent proof and fresh private reservation.
    raw = P.safe_path(ROOT, A.TARGET_IDENTITY["path"]).read_bytes()
    require(P.digest(raw) == A.TARGET_IDENTITY["file_sha256"], "canonical source bytes changed")
    ciphertext = R.letters(raw.decode("ascii").strip(), 97)
    require(P.digest(ciphertext.encode("ascii")) == A.TARGET_IDENTITY["normalized_sha256"],
            "normalized canonical source identity changed")
    seed = secrets.token_bytes(32)  # One draw. A failure is never followed by a redraw.
    inputs, private, commitment = construct_records(ciphertext, seed, A.TARGET_IDENTITY,
                                                    {"source_commit_checked": reader.main,
                                                     "readiness_ref": request["readiness_ref"]})
    private_raw = P.encode(private)
    write_bytes(private_out / "custody.json", private_raw, private=True)
    public = control / "prepared"
    public.mkdir(mode=0o700, exist_ok=False)
    write(public / "solver_inputs/challenges.json", inputs)
    write(public / "custody_commitment.json", commitment)
    return {"status": "COMPLETE", "phase": "prepare", "inputs_sha256": commitment["inputs_sha256"],
            "private_custody_sha256": P.digest(private_raw), "private_custody_bytes": len(private_raw),
            "custody_commitment_sha256": P.digest(P.encode(commitment)), "n": 201,
            "duplicate_ciphertext_count": 201 - len({row["ciphertext"] for row in inputs["challenges"]}),
            "private_escrow_complete": False, "commitment_not_yet_merged": True,
            "next_required_action": "Custodian saves exact private bytes to the adopted private storage and verifies readback.",
            "solver_started": False, "placement_seed_draws": 1}


def materialization_matches(reader, checked, material):
    runtime = checked["runtime"]
    storage = A.merged_json(reader, runtime["image_materialization_evidence"])
    require(material.get("schema") == "p35-runtime-materialization-v1" and material.get("status") == "COMPLETE"
            and material.get("platform") == "linux/amd64" and material.get("image_id") == runtime["image_id"]
            and material.get("artifact_id") == storage["artifact_id"]
            and material.get("zip_sha256") == storage["artifact_sha256"]
            and material.get("archive_member") == storage["artifact_member"]
            and material.get("archive_sha256") == storage["archive_sha256"]
            and material.get("archive_bytes") == storage["archive_bytes"],
            "actual runtime transfer differs from the adopted image/storage")


def runtime_worker(control):
    """Target-free transfer worker, separate from all seven experimental phases."""
    control = Path(control).resolve(strict=True)
    request = P.read(control / "REQUEST.json")
    require(request.get("schema") == "p35-production-request-v1" and request.get("phase") == "preflight"
            and request.get("control") == str(control), "invalid runtime prerequisite request")
    client, reader, checked, plan = checked_context(request["readiness_ref"], request["plan_ref"])
    job, identity = C.authenticated_job(client, reader, plan, "preflight")
    require(job == request["job"], "runtime prerequisite Actions identity changed")
    import materialize_runtime as M
    material = M.materialize(out=control / "materialization", scratch=control / "runtime_transfer_scratch")
    materialization_matches(reader, checked, material)
    write(control / "RUNTIME_WORKER_RESULT.json", {"status": "COMPLETE", "job": job,
          "materialization_receipt_sha256": P.file_sha(control / "materialization/MATERIALIZATION_RECEIPT.json"),
          "target_opened": False, "solver_started": False})


def runtime_prerequisite(reader, checked, control):
    """One 900-second wall deadline; no claim about Docker-daemon CPU or RAM."""
    control = Path(control)
    command = [sys.executable, "-B", "-I", str(Path(__file__).resolve()), "runtime-worker", "--control", str(control)]
    receipt = {"schema": "p35-runtime-transfer-deadline-v1", "status": "INCOMPLETE", "errors": [],
               "max_wall_seconds": RUNTIME_TRANSFER_WALL_SECONDS, "started_utc": A.now(),
               "target_opened": False, "solver_started": False, "automatic_retries": 0,
               "process_group_cpu_ram_accounted": False, "docker_daemon_cpu_ram_accounted": False}
    process, material, start_ticks = None, None, None
    start = time.monotonic()
    environment = dict(os.environ)
    environment["GOMAXPROCS"] = "1"
    try:
        with (control / "runtime.stdout.txt").open("x") as stdout, (control / "runtime.stderr.txt").open("x") as stderr:
            process = subprocess.Popen(command, stdout=stdout, stderr=stderr, env=environment, start_new_session=True)
            receipt["worker_pid"] = process.pid
            try:
                stat = Path(f"/proc/{process.pid}/stat").read_text()
                start_ticks = stat[stat.rindex(")") + 2:].split()[19]
            except FileNotFoundError:
                pass
            process.wait(timeout=RUNTIME_TRANSFER_WALL_SECONDS)
        require(process.returncode == 0, "runtime transfer worker failed")
        worker = P.read(control / "RUNTIME_WORKER_RESULT.json")
        material_path = control / "materialization/MATERIALIZATION_RECEIPT.json"
        require(worker.get("status") == "COMPLETE"
                and worker.get("materialization_receipt_sha256") == P.file_sha(material_path),
                "runtime transfer result does not bind the original receipt")
        material = P.read(material_path)
        materialization_matches(reader, checked, material)
        receipt["materialization_receipt_sha256"] = P.file_sha(material_path)
        receipt["status"] = "COMPLETE"
    except Exception as exc:
        receipt["errors"].append(type(exc).__name__ + ": " + str(exc))
    finally:
        try:
            if process is not None:
                try:
                    stat = Path(f"/proc/{process.pid}/stat").read_text()
                    require(start_ticks is not None and stat[stat.rindex(")") + 2:].split()[19] == start_ticks,
                            "runtime worker identity reused; cannot signal it")
                except FileNotFoundError:
                    pass
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                if process.poll() is None:
                    process.wait(timeout=5)
                for _ in range(10):
                    survivors = group_survivors(process.pid)
                    if not survivors:
                        break
                    time.sleep(.05)
                receipt["surviving_client_workers"] = survivors
                require(not survivors, "runtime client group survived cleanup")
        except Exception as exc:
            receipt["status"] = "INCOMPLETE"
            receipt["errors"].append("cleanup: " + type(exc).__name__ + ": " + str(exc))
        receipt["wall_seconds"] = time.monotonic() - start
        receipt["finished_utc"] = A.now()
        if receipt["wall_seconds"] > RUNTIME_TRANSFER_WALL_SECONDS:
            receipt["status"] = "INCOMPLETE"
            receipt["errors"].append("runtime prerequisite wall-clock deadline exceeded")
        receipt["docker_image_state_may_be_partial"] = receipt["status"] != "COMPLETE"
        write(control / "RUNTIME_TRANSFER_DEADLINE.json", receipt)
    require(receipt["status"] == "COMPLETE", "runtime prerequisite incomplete; do not make a solver claim")
    return material


def preflight_worker(request, control, client, reader, checked, plan):
    job, identity = C.authenticated_job(client, reader, plan, "preflight")
    C.prior_phases(client, reader, plan, request["plan_ref"], "preflight", request["predecessors"],
                   readiness_ref=request["readiness_ref"])
    preparation = A.merged_json(reader, request["predecessors"][0])
    C.check_escrow(reader, plan, request["custody_ref"], request["escrow_ref"], preparation["result"])
    material = P.read(control / "materialization/MATERIALIZATION_RECEIPT.json")
    materialization_matches(reader, checked, material)
    image = L.resolve_image(checked["runtime"]["image_id"])
    require(image["id"] == checked["runtime"]["image_id"], "actual loaded runtime ID changed")
    # Prepared ciphertexts are first read here, after actual adoption, merged
    # predecessor, verified private escrow and runtime materialization checks.
    prepared = Path(request["prepared"]).resolve(strict=True)
    inputs_raw = (prepared / "solver_inputs/challenges.json").read_bytes()
    commitment = A.check_custody(reader, request["custody_ref"], inputs_raw)
    require(P.file_sha(prepared / "custody_commitment.json") == request["custody_ref"]["sha256"]
            and P.digest(inputs_raw) == preparation["result"]["inputs_sha256"], "prepared batch changed")
    model = Path(request["model"]).resolve(strict=True)
    require(model.is_file() and not Path(request["model"]).is_symlink() and P.file_sha(model) == P.MODEL_SHA,
            "actual exact model unavailable")
    stage, output = control / "stage", control / "solver_output"
    stage.mkdir(exist_ok=False)
    output.mkdir(exist_ok=False)
    P.copy_pinned_files(ROOT, stage / "source", checked["sources"]["solver_files"])
    P.copy_pinned_files(ROOT, stage / "monitor", {"audit/run_bounded_agg.py": P.WRAPPER_SHA})
    write_bytes(stage / "inputs/challenges.json", inputs_raw)
    write(stage / "inputs/resources.json", {"resource_budget": A.SOLVE_BUDGET})
    boundary = L.boundary_checks(stage, model, output, image["id"])
    write(control / "BOUNDARY.json", boundary)
    require(boundary["all_ok"] and boundary["python"] == checked["runtime"]["python_version"]
            and boundary["numpy"] == checked["runtime"]["numpy_version"], "actual worker boundary/runtime failed")
    staging = {"schema": "p35-production-stage-v1", "source_pins": checked["sources"]["solver_files"],
               "source_path_list_sha256": P.PATHS_SHA, "inputs_sha256": P.digest(inputs_raw),
               "model_sha256": P.MODEL_SHA, "image_id": image["id"], "custody_ref": request["custody_ref"],
               "escrow_ref": request["escrow_ref"], "resources_sha256": P.file_sha(stage / "inputs/resources.json"),
               "boundary_sha256": P.file_sha(control / "BOUNDARY.json"), "solver_started": False}
    write(stage / "STAGING_RECEIPT.json", staging)
    result = {"status": "COMPLETE", "phase": "preflight", "stage": str(stage), "output": str(output),
            "model": str(model), "image_id": image["id"], "inputs_sha256": commitment["inputs_sha256"],
            "staging_receipt_sha256": P.file_sha(stage / "STAGING_RECEIPT.json"),
            "solver_subprocess_start_separately_observed": False}
    result["dispatch"] = dispatch_once(client, reader, checked, request, plan, job, result, control)
    result["bounded_container_started"] = result["dispatch"]["bounded_container_started"]
    return result


def phase_worker(control):
    control = Path(control).resolve(strict=True)
    request = P.read(control / "REQUEST.json")
    require(request["schema"] == "p35-production-request-v1" and request["control"] == str(control),
            "invalid phase worker request")
    phase = request["phase"]
    require(phase in C.PHASES, "unknown production phase")
    require_bounded_parent(control, P.read(control / "PHASE_BUDGET.json")["resource_budget"])
    stat = Path(f"/proc/{os.getpid()}/stat").read_text()
    write(control / "WORKER_STARTED.json", {"pid": os.getpid(), "pgid": os.getpgrp(),
                                            "start_ticks": stat[stat.rindex(")") + 2:].split()[19],
                                            "utc": A.now()})
    client, reader, checked, plan = checked_context(request["readiness_ref"], request["plan_ref"],
                                                   after_solve=phase in C.PHASES[2:])
    require_bounded_parent(control, plan["phases"][phase]["resource_budget"])
    saved = P.read(control / "PHASE_CLAIM.json")
    kind, name = C.phase_ref(phase)
    commit, claim, digest = C.read_claim(client, name, kind)
    require(commit == saved["claim_commit"] and digest == saved["claim_sha256"] and claim == saved["claim"]
            and claim["schema"] == "p35-production-phase-claim-v1" and claim["phase"] == phase
            and claim["allocation"] == plan["phases"][phase] and claim["plan_ref"] == request["plan_ref"]
            and claim["readiness_ref"] == request["readiness_ref"]
            and claim["request_sha256"] == P.digest(P.encode(request)), "phase claim/request proof failed")
    if phase == "prepare":
        validate_remote_preparation(client, reader, plan, request, control)
        result = prepare_worker(request, control, reader, plan)
    elif phase == "preflight":
        result = preflight_worker(request, control, client, reader, checked, plan)
    else:
        C.authenticated_job(client, reader, plan, phase)
        C.prior_phases(client, reader, plan, request["plan_ref"], phase, request["predecessors"],
                       readiness_ref=request["readiness_ref"])
        import postfreeze
        result = postfreeze.run_phase(phase, request=request, control=control, client=client,
                                      reader=reader, checked=checked, plan=plan)
    write(control / "WORKER_RESULT.json", result)


def container_state(name):
    result = subprocess.run(["docker", "inspect", "--format", "{{json .State}}", name],
                            capture_output=True, text=True, timeout=10)
    require(result.returncode == 0, "cannot inspect the sole worker container")
    return P.parse(result.stdout)


def dispatch_once(client, reader, checked, request, plan, job, data, control):
    """Claim and dispatch exactly once INSIDE the allocated preflight worker."""
    stage, output, model = map(Path, (data["stage"], data["output"], data["model"]))
    require(not list(output.iterdir()), "worker output is not initially empty")
    require(P.file_sha(model) == P.MODEL_SHA and P.file_sha(stage / "inputs/challenges.json") == data["inputs_sha256"]
            and P.file_sha(stage / "STAGING_RECEIPT.json") == data["staging_receipt_sha256"], "staged/model bytes changed")
    for name, expected in checked["sources"]["solver_files"].items():
        require(P.file_sha(P.safe_path(stage / "source", name)) == expected, "staged frozen source changed")
    require(P.file_sha(stage / "monitor/audit/run_bounded_agg.py") == P.WRAPPER_SHA
            and P.read(stage / "inputs/resources.json") == {"resource_budget": A.SOLVE_BUDGET},
            "staged monitor/budget changed")
    current_job, identity = C.authenticated_job(client, reader, plan, "preflight")
    require(current_job == job, "Actions identity changed before dispatch")
    write(control / "ACTIONS_PRESTART_IDENTITY.json", identity)
    claim = A.claim_once(client, reader, request["readiness_ref"], request["custody_ref"],
                         (stage / "inputs/challenges.json").read_bytes(), job)
    write(control / "PRESTART_CLAIM.json", claim)
    name = "p35-" + plan["round"] + "-" + job["run_id"]
    base = L.docker_base(stage, model, output, checked["runtime"]["image_id"])
    command = ["docker", "create", "--name", name, *base[3:], "python3", "-B", "-I",
               "/m/audit/run_bounded_agg.py", "--manifest", "/in/resources.json", "--log", "/out/resources.json",
               "--", "python3", "-B", "-I", "/w/audit/p33/solver/run_frozen.py", "/in/challenges.json",
               "/out/run", "--lm6", "/model/lm6.bin", "--procs", "4"]
    dispatch = {"schema": "p35-production-dispatch-v1", "status": "INCOMPLETE", "job": job,
                "image_id": checked["runtime"]["image_id"], "container_name": name, "create_command": command,
                "claim_commit": claim["claim_commit"], "bounded_container_started": False,
                "solver_subprocess_start_separately_observed": False, "retries": 0, "errors": []}
    try:
        created = subprocess.run(command, capture_output=True, text=True, timeout=30)
        require(created.returncode == 0, "container creation failed; sole attempt remains spent")
        dispatch["container_id"] = created.stdout.strip()
        require(container_state(name).get("Status") == "created", "worker started before dispatch intent")
        require(client.live_main() == reader.main, "main changed before worker start")
        write(control / "DISPATCH_INTENT.json", {"utc": A.now(), "container_id": dispatch["container_id"],
                                                 "claim_commit": claim["claim_commit"], "start_calls_allowed": 1})
        # This is the sole Docker start operation. No retry/resume path exists.
        started = subprocess.run(["docker", "start", name], capture_output=True, text=True, timeout=30)
        require(started.returncode == 0, "Docker start failed or uncertain; do not repeat")
        state = container_state(name)
        require(state.get("StartedAt") and not state["StartedAt"].startswith("0001-"), "no observed worker start")
        dispatch.update({"status": "STARTED", "bounded_container_started": True,
                         "container_started_at": state["StartedAt"], "observed_state": state,
                         "observed_utc": A.now()})
        write(control / "CONTAINER_STARTED.json", dispatch)
    except Exception as exc:
        dispatch["errors"].append(type(exc).__name__ + ": " + str(exc))
    finally:
        write(control / "DISPATCH_RESULT.json", dispatch)
    require(dispatch["status"] == "STARTED", "dispatch incomplete; preserve claim and force cleanup")
    return dispatch


def cleanup_container(name):
    result = subprocess.run(["docker", "rm", "-f", name], capture_output=True, text=True, timeout=15)
    return {"exit_code": result.returncode, "stdout_sha256": P.digest(result.stdout.encode("utf-8")),
            "stderr_sha256": P.digest(result.stderr.encode("utf-8")),
            "stdout_bytes": len(result.stdout.encode("utf-8")), "stderr_bytes": len(result.stderr.encode("utf-8"))}


def observe_solver(preflight, request, checked, job, control):
    """Observe an already-started container; this function cannot start a worker."""
    data, dispatch = preflight["result"], preflight["result"]["dispatch"]
    output, name = Path(data["output"]), dispatch["container_name"]
    receipt = {"schema": "p35-production-launch-v1", "status": "INCOMPLETE", "job": job,
               "readiness_ref": request["readiness_ref"], "plan_ref": request["plan_ref"],
               "custody_ref": request["custody_ref"], "escrow_ref": request["escrow_ref"],
               "dispatch": dispatch, "preflight_receipt_sha256": P.file_sha(control / "PHASE_RESULT.json"),
               "image_id": checked["runtime"]["image_id"], "retries": 0, "errors": [],
               "independent_output_verification_complete": False, "known_letter_evaluation_started": False}
    stop = threading.Event()
    heartbeat = threading.Thread(target=L.heartbeat, args=(stop, name, control / "heartbeat.jsonl", time.time()), daemon=True)
    heartbeat.start()
    try:
        waited = subprocess.run(["docker", "wait", name], capture_output=True, text=True,
                                timeout=A.SOLVE_BUDGET["max_wall_seconds"] + 30)
        require(waited.returncode == 0 and waited.stdout.strip() == "0", "sole container did not complete successfully")
        receipt["container_final_state"] = container_state(name)
        receipt["solver_resources"] = P.read(output / "resources.json")
        C.check_resources(receipt["solver_resources"], A.SOLVE_BUDGET)
        require(all((output / "run" / filename).is_file() for filename in
                    ("features.jsonl", "features.log", "answers.json", "solver_log.txt")), "frozen runner output missing")
        receipt["status"] = "SOLVE_COMPLETE_UNVERIFIED"
    except Exception as exc:
        receipt["errors"].append(type(exc).__name__ + ": " + str(exc))
    finally:
        stop.set()
        heartbeat.join(timeout=5)
        try:
            with (control / "container.stdout.txt").open("x") as stdout, (control / "container.stderr.txt").open("x") as stderr:
                logs = subprocess.run(["docker", "logs", name], stdout=stdout, stderr=stderr, timeout=15)
            receipt["container_log_exit_code"] = logs.returncode
            require(logs.returncode == 0, "container log retention incomplete")
        except Exception as exc:
            receipt["status"] = "INCOMPLETE"
            receipt["errors"].append("logs: " + type(exc).__name__ + ": " + str(exc))
        try:
            receipt["cleanup"] = cleanup_container(name)
            require(receipt["cleanup"]["exit_code"] == 0, "container cleanup incomplete")
        except Exception as exc:
            receipt["status"] = "INCOMPLETE"
            receipt["errors"].append("cleanup: " + type(exc).__name__ + ": " + str(exc))
        receipt["finished_utc"] = A.now()
        receipt["retained_output_paths"] = {str(path.relative_to(output)): {"bytes": path.stat().st_size}
                                             for path in sorted(output.rglob("*")) if path.is_file()}
        receipt["output_content_hashing_deferred_to_bounded_verification"] = True
        write(control / "LAUNCH_RECEIPT.json", receipt)
    return receipt


def launch(readiness_ref, plan_ref, custody_ref, escrow_ref, preparation_ref, prepared, model, control):
    client, reader, checked, plan = checked_context(readiness_ref, plan_ref)
    job, identity = C.authenticated_job(client, reader, plan, "preflight")
    C.prior_phases(client, reader, plan, plan_ref, "preflight", [preparation_ref], readiness_ref=readiness_ref)
    preparation = A.merged_json(reader, preparation_ref)
    C.check_escrow(reader, plan, custody_ref, escrow_ref, preparation["result"])
    control = fresh_external_path(control)
    control.mkdir(parents=True, mode=0o700, exist_ok=False)
    phase_claimed = False
    try:
        write(control / "ACTIONS_IDENTITY.json", identity)
        write(control / "ADMISSION.json", checked)
        request = {"schema": "p35-production-request-v1", "phase": "preflight", "readiness_ref": readiness_ref,
                   "plan_ref": plan_ref, "control": str(control), "custody_ref": custody_ref, "escrow_ref": escrow_ref,
                   "predecessors": [preparation_ref], "prepared": str(Path(prepared).resolve()),
                   "model": str(Path(model).resolve()), "job": job}
        write(control / "REQUEST.json", request)
        # This target-free prerequisite has its own wall deadline even though
        # the enclosing Actions job must allow the longer scientific solve.
        runtime_prerequisite(reader, checked, control)
        claim = C.claim_phase(client, reader, plan, plan_ref, readiness_ref, "preflight", [preparation_ref], job,
                              P.digest(P.encode(request)))
        phase_claimed = True
        preflight = bounded_phase("preflight", request, plan, claim, control, [preparation_ref])
        return observe_solver(preflight, request, checked, job, control)
    except Exception as exc:
        result = {"schema": "p35-production-entry-failure-v1", "status": "INCOMPLETE", "job": job,
                  "readiness_ref": readiness_ref, "plan_ref": plan_ref, "finished_utc": A.now(),
                  "error": type(exc).__name__ + ": " + str(exc), "retries": 0,
                  "execution_status": "Consult retained dispatch/claim receipts; never infer a safe retry."}
        if phase_claimed:
            try:
                result["cleanup"] = cleanup_container("p35-" + plan["round"] + "-" + job["run_id"])
            except Exception as cleanup_error:
                result["cleanup_error"] = type(cleanup_error).__name__ + ": " + str(cleanup_error)
        write(control / "ENTRY_FAILURE.json", result)
        return result


def ref_argument(value):
    ref = P.parse(value)
    return A.reference(ref)


def later_phase(phase, readiness_ref, plan_ref, predecessors, parameters, control):
    require(phase in C.PHASES[2:] and isinstance(parameters, dict), "fixed later phase and parameters object required")
    client, reader, checked, plan = checked_context(readiness_ref, plan_ref, after_solve=True)
    job, identity = C.authenticated_job(client, reader, plan, phase)
    C.prior_phases(client, reader, plan, plan_ref, phase, predecessors, readiness_ref=readiness_ref)
    control = fresh_external_path(control)
    control.mkdir(parents=True, mode=0o700, exist_ok=False)
    write(control / "ACTIONS_IDENTITY.json", identity)
    write(control / "ADMISSION.json", checked)
    request = {"schema": "p35-production-request-v1", "phase": phase, "control": str(control),
               "readiness_ref": readiness_ref, "plan_ref": plan_ref, "predecessors": predecessors,
               "parameters": parameters, "job": job}
    write(control / "REQUEST.json", request)
    claim = C.claim_phase(client, reader, plan, plan_ref, readiness_ref, phase, predecessors, job,
                          P.digest(P.encode(request)))
    return bounded_phase(phase, request, plan, claim, control, predecessors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    intent = sub.add_parser("prepare-intent")
    intent.add_argument("--readiness-ref", required=True, type=ref_argument)
    intent.add_argument("--plan-ref", required=True, type=ref_argument)
    intent.add_argument("--control", required=True)
    intent.add_argument("--private-out", required=True)
    for name in ("prepare", "phase-worker", "runtime-worker"):
        p = sub.add_parser(name)
        p.add_argument("--control", required=True)
    run = sub.add_parser("launch")
    for name in ("readiness", "plan", "custody", "escrow", "preparation"):
        run.add_argument("--" + name + "-ref", required=True, type=ref_argument)
    for name in ("prepared", "model", "control"):
        run.add_argument("--" + name, required=True)
    later = sub.add_parser("phase")
    later.add_argument("--phase", required=True, choices=C.PHASES[2:])
    later.add_argument("--readiness-ref", required=True, type=ref_argument)
    later.add_argument("--plan-ref", required=True, type=ref_argument)
    later.add_argument("--predecessors", required=True, type=P.parse)
    later.add_argument("--parameters", required=True, type=P.parse)
    later.add_argument("--control", required=True)
    args = parser.parse_args()
    if args.command == "prepare-intent":
        result = prepare_intent(args.readiness_ref, args.plan_ref, args.control, args.private_out)
    elif args.command == "prepare":
        result = prepare(args.control)
    elif args.command == "phase-worker":
        phase_worker(args.control)
        return 0
    elif args.command == "runtime-worker":
        runtime_worker(args.control)
        return 0
    elif args.command == "phase":
        result = later_phase(args.phase, args.readiness_ref, args.plan_ref, args.predecessors, args.parameters, args.control)
    else:
        result = launch(args.readiness_ref, args.plan_ref, args.custody_ref, args.escrow_ref,
                        args.preparation_ref, args.prepared, args.model, args.control)
    print(json.dumps({"status": result["status"], "retries": 0}), flush=True)
    return 0 if result["status"] in {"COMPLETE", "AWAITING_CREATE_ONLY_PREPARATION_BRANCH", "SOLVE_COMPLETE_UNVERIFIED"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
