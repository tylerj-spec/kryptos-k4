#!/usr/bin/env python3
"""Read-only integrity/reproduction check of the supplemental panel. Never calls S105 or reads K4."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REGISTRATION = "2057f2296311149e358a1ad060c59ac25113f414"
PROSPECTIVE = "d8e8e86cd1a8d1797fa47d26730b5300666d2b82"
ANSWERS = "f022e53e406435275a9491a8ebc5c057586379a7"
ANSWER_MERGE = "f193923bfe70875731b377e1af78dd4bc048d85c"
REVEAL = "4ee8b95854fbea040c5539e30a8f3dfa41acf96b"
RESULT_SHA256 = "80be1d803c29881de4faddf6f0bbf4bbb8febad0e1844e904fa30aaa7b70ed10"


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return sha_bytes(path.read_bytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--git-ca", help="Optional trusted CA file for local lazy Git object retrieval")
    args = ap.parse_args()
    base = Path(__file__).resolve().parent
    root = base.parents[2]
    relative = str(base.relative_to(root))
    git_prefix = ["git"] + (["-c", f"http.sslCAInfo={args.git_ca}"] if args.git_ca else [])

    def git(*command, check=True):
        return subprocess.run(git_prefix + list(command), cwd=root, check=check, capture_output=True)

    def git_bytes(commit, path):
        return git("show", f"{commit}:{path}").stdout

    def registered_file(commit, path):
        assert git_bytes(commit, path) == (root / path).read_bytes(), (commit, path)

    def check_manifest(path):
        checked = []
        for line in path.read_text().splitlines():
            expected, relpath = line.split(None, 1)
            target = (root / relpath).resolve()
            assert target.is_relative_to(root)
            assert sha(target) == expected, relpath
            checked.append(relpath)
        return checked

    # Ancestry and absence in the earlier trees establish separate recorded phases.
    chronology = ((REGISTRATION, PROSPECTIVE), (PROSPECTIVE, ANSWERS),
                  (ANSWERS, ANSWER_MERGE), (ANSWER_MERGE, REVEAL))
    for before, after in chronology:
        assert before != after
        git("merge-base", "--is-ancestor", before, after)
    answer_path = relative + "/panel_run/answers.json"
    truth_path = relative + "/panel_reveal/truth.json"
    # An arbitrary Git failure is not evidence that an artifact was absent.
    # Tree listing must succeed; only an empty exact-path listing proves absence.
    for commit, path in ((REGISTRATION, answer_path), (ANSWERS, truth_path),
                         (ANSWER_MERGE, truth_path)):
        assert not git("ls-tree", "-r", "--name-only", commit, "--", path).stdout.strip(), (commit, path)

    registered_file(REGISTRATION, relative + "/PANEL_FREEZE.sha256")
    registration_files = check_manifest(base / "PANEL_FREEZE.sha256")
    assert len(registration_files) == 7
    for path in registration_files:
        registered_file(REGISTRATION, path)
    commitments = json.loads((base / "COMMITMENTS.json").read_text())
    assert sha_bytes(git_bytes(REGISTRATION, "r105/solve105.py")) == commitments["solver_source_sha256"]
    assert sha_bytes(git_bytes(REGISTRATION, "k4kit/data/quad_log10.f32")) == commitments["model_sha256"]

    delivery = json.loads((base / "ANSWER_FREEZE_DELIVERY.json").read_text())
    registered_file(ANSWERS, relative + "/ANSWER_FREEZE_DELIVERY.json")
    assert len(delivery["files"]) == 8
    for item in delivery["files"]:
        path = root / item["path"]
        assert path.stat().st_size == item["size_bytes"] and sha(path) == item["sha256"]
        registered_file(ANSWERS, item["path"])
    check_manifest(base / "panel_run/OUTPUTS.sha256")
    reveal_files = check_manifest(base / "panel_reveal/REVEAL.sha256")
    assert len(reveal_files) == 3
    registered_file(REVEAL, relative + "/panel_reveal/REVEAL.sha256")
    for path in reveal_files:
        registered_file(REVEAL, path)
    assert sha(base / "inputs.json") == commitments["inputs_sha256"]
    assert sha(base / "panel_reveal/truth.json") == commitments["truth_sha256"]
    assert sha(base / "panel_reveal/TEXTS.txt") == commitments["texts_sha256"]
    inputs = json.loads((base / "inputs.json").read_text())
    truth = json.loads((base / "panel_reveal/truth.json").read_text())
    answers = json.loads((base / "panel_run/answers.json").read_text())
    ids = []
    for rows in (inputs["cases"], truth["cases"], answers["answers"]):
        item_ids = [row["id"] for row in rows]
        assert len(item_ids) == len(set(item_ids)) == 80
        ids.append(set(item_ids))
    assert ids[0] == ids[1] == ids[2]
    assert truth["inputs_sha256"] == answers["inputs_sha256"] == commitments["inputs_sha256"]
    assert truth["texts_sha256"] == commitments["texts_sha256"]
    assert answers["source_sha256"] == commitments["solver_source_sha256"]
    assert answers["model_sha256"] == commitments["model_sha256"]
    resource = json.loads((base / "panel_run/RESOURCE_LOG.json").read_text())
    budget = json.loads((base / "RESOURCE_MANIFEST.json").read_text())["resource_budget"]
    assert resource["status"] == "COMPLETE"
    assert resource["wall_seconds"] <= budget["max_wall_seconds"]
    assert resource["cpu_seconds"] <= budget["max_cpu_seconds"]
    assert resource["aggregate_peak_rss_mb"] <= budget["max_ram_mb"]
    result_path = base / "panel_result/RESULTS.json"
    assert sha(result_path) == RESULT_SHA256
    result = json.loads(result_path.read_text())

    with tempfile.TemporaryDirectory(prefix="s105-panel-integrity-") as temporary:
        temp = Path(temporary)
        replay_result = temp / "EVALUATED.json"
        command = [sys.executable, "-I", str(base / "evaluate_panel.py"),
                   "--inputs", str(base / "inputs.json"),
                   "--truth", str(base / "panel_reveal/truth.json"),
                   "--answers", str(base / "panel_run/answers.json"),
                   "--answers-sha256", sha(base / "panel_run/answers.json"),
                   "--truth-sha256", commitments["truth_sha256"],
                   "--resource-log", str(base / "panel_run/RESOURCE_LOG.json"),
                   "--out", str(replay_result)]
        subprocess.run(command, check=True, capture_output=True)
        assert replay_result.read_bytes() == result_path.read_bytes(), "Frozen evaluator result differs"

        # Root's independently written recount has a fixed relative-path interface.
        # Copy only its declared input files into temp so tracked artifacts stay read-only.
        root_recount = temp / "root_recount"
        for relpath in ("recount_panel.py", "COMMITMENTS.json", "inputs.json",
                        "panel_reveal/truth.json", "panel_reveal/TEXTS.txt",
                        "panel_run/answers.json", "panel_result/RESULTS.json"):
            target = root_recount / relpath
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(base / relpath, target)
        subprocess.run([sys.executable, "-I", str(root_recount / "recount_panel.py")],
                       check=True, capture_output=True)
        assert (root_recount / "panel_result/ROOT_RECOUNT.json").read_bytes() == (base / "panel_result/ROOT_RECOUNT.json").read_bytes()

    check_manifest(base / "panel_result/RESULT_ARTIFACTS.sha256")
    report = {"scope": "Integrity and arithmetic replay only; no solver rerun and no K4 input",
              "integrity_status": "PASS", "scientific_verdict": result["verdict"],
              "scientific_gates": result["gates"],
              "scientific_all_registered_bars_pass": all(result["gates"].values()),
              "k4_solution_claim": False, "registration_files_checked": len(registration_files),
              "answer_delivery_files_checked": len(delivery["files"]),
              "unique_matching_ids": 80, "git_phase_ancestry_and_prior_absence_verified": True,
              "registration_commit": REGISTRATION, "prospective_disposition_commit": PROSPECTIVE,
              "answer_commit": ANSWERS, "answer_merge_commit": ANSWER_MERGE, "reveal_commit": REVEAL,
              "frozen_evaluator_byte_identical": True, "independent_recount_byte_identical": True,
              "results_sha256": RESULT_SHA256,
              "counts": {key: result["M1"][key] for key in ("exact_97", "ge95", "ge90", "ge80")}}
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
