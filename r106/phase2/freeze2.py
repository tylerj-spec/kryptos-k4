#!/usr/bin/env python3
"""Hash complete or failed output bundles; read later evidence only from Git freezes."""
import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import protocol2 as p

MANIFESTS = {"joint": "JOINT_OUTPUTS.sha256", "baseline": "BASELINE_OUTPUTS.sha256"}


def output_paths(mode):
    root = HERE / p.OUTPUT_NAMES[mode]
    p.need(not root.is_symlink(), "output directory symlink refused")
    paths = set()
    for name in (p.RESOURCE_NAMES[mode], mode + "_ATTEMPT.json"):
        p.need((HERE / name).is_file() and not (HERE / name).is_symlink(), "final resource/attempt receipt absent")
        paths.add("r106/phase2/" + name)
    if not root.exists():
        # Readiness/claim validation can fail before the controller creates its
        # output directory. Preserve that spent attempt and wrapper failure too.
        resource = json.loads((HERE / p.RESOURCE_NAMES[mode]).read_bytes())
        p.need(resource.get("status") == "INCOMPLETE", "absent outputs require a failed wrapper receipt")
        return paths
    p.need(root.is_dir(), "output root is not a directory")
    for path in root.rglob("*"):
        p.need(not path.is_symlink(), "output symlink refused")
        if path.is_file():
            paths.add(path.relative_to(p.ROOT).as_posix())
    return paths


def freeze(mode):
    raw = p.manifest_bytes(output_paths(mode))
    p.write_once(HERE / MANIFESTS[mode], raw)
    return {"mode": mode, "manifest": MANIFESTS[mode], "sha256": p.sha(raw),
            "files": len(raw.splitlines()), "note": "Hash freeze only; commit and push before the next phase"}


class FrozenBundle:
    def __init__(self, revision, mode):
        self.commit, self.mode = p.commit(revision), mode
        self.prefix = "r106/phase2/" + p.OUTPUT_NAMES[mode] + "/"
        raw = p.frozen_blob(self.commit, "r106/phase2/" + MANIFESTS[mode])
        self.manifest_sha256 = p.sha(raw)
        listed = set()
        outer = {"r106/phase2/" + p.RESOURCE_NAMES[mode], "r106/phase2/" + mode + "_ATTEMPT.json"}
        for line in raw.decode("ascii").splitlines():
            match = re.fullmatch(r"[0-9a-f]{64}[ \t]+([^ \t]+)", line)
            p.need(match is not None, "output manifest malformed")
            path = match.group(1)
            p.need((path.startswith(self.prefix) or path in outer) and
                   ".." not in Path(path).parts, "unsafe output manifest path")
            listed.add(path)
        self.pins = p.parse_manifest(raw, listed)
        tree = set(p.git("ls-tree", "-r", "--name-only", self.commit, self.prefix.rstrip("/")).decode().splitlines())
        p.need(listed == tree | outer, "output manifest omits/adds a frozen file")
        self.cache = {path: p.frozen_blob(self.commit, path, h) for path, h in self.pins.items()}

    def raw(self, relative):
        path = self.prefix + relative
        p.need(path in self.cache, "required frozen output absent: " + relative)
        return self.cache[path]

    def read(self, relative):
        return json.loads(self.raw(relative))

    def outer(self, name):
        return json.loads(self.cache["r106/phase2/" + name])


def resource_complete(value, mode):
    budget = {k: p.BUDGETS[mode][k] for k in ("max_wall_seconds", "max_ram_mb", "max_cpu_seconds")}
    p.need(value.get("wrapper") == "audit/run_bounded_agg.py" and value.get("budget") == budget, "wrong aggregate resource receipt")
    for field in ("wall_seconds", "cpu_seconds", "aggregate_peak_rss_mb"):
        p.need(type(value.get(field)) in (int, float) and 0 <= value[field] < float("inf"), "invalid aggregate metric")
    return (value.get("status") == "COMPLETE" and value.get("exit_code") == 0 and value.get("reason") is None and
            value.get("samples", 0) > 0 and value["wall_seconds"] <= budget["max_wall_seconds"] and
            value["cpu_seconds"] <= budget["max_cpu_seconds"] and value["aggregate_peak_rss_mb"] <= budget["max_ram_mb"])


def require_complete(bundle, provenance):
    p.ancestor(provenance["readiness_commit"], bundle.commit)
    resource = bundle.outer(p.RESOURCE_NAMES[bundle.mode])
    p.need(resource_complete(resource, bundle.mode), "frozen resource failure overrides result; sequence stops")
    start, result = bundle.read("STARTED.json"), bundle.read("JOB_RESULT.json")
    p.need(start["mode"] == bundle.mode and start["provenance"]["source_commit"] == provenance["source_commit"] and
           start["provenance"]["readiness_commit"] == provenance["readiness_commit"], "frozen output/source chronology mismatch")
    p.need(result["status"] == "COMPLETE", "frozen job incomplete")
    attempt = bundle.outer(bundle.mode + "_ATTEMPT.json")
    p.need(attempt["command"] == resource["command"] and attempt["mode"] == bundle.mode and
           attempt["readiness_commit"] == provenance["readiness_commit"] and attempt["retry_allowed"] is False,
           "resource/attempt command differs")
    p.need(start["claim_sha256"] == p.sha(bundle.cache["r106/phase2/" + bundle.mode + "_ATTEMPT.json"]), "claim digest differs")
    p.need(not any(path.endswith("/FAILURE.json") for path in bundle.pins), "complete bundle contains a failure")
    return result


def frozen_truth(source_commit):
    pins = p.parse_manifest(p.frozen_blob(source_commit, "r106/phase2/TRUTH.sha256"), p.TRUTH_FILES)
    path = "r106/phase2/public_truth/TRUTH.json"
    return json.loads(p.frozen_blob(source_commit, path, pins[path]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--freeze", choices=tuple(MANIFESTS), required=True)
    args = ap.parse_args()
    print(json.dumps(freeze(args.freeze), sort_keys=True))
