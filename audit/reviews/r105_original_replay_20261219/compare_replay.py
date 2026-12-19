#!/usr/bin/env python3
"""Compare the original R105 replay with frozen results, exempting clock measurements only."""
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CLOCK_KEYS = {"wall_s", "cpu_s", "cpu_after_s"}
RUNTIME_FILES = {
    "audit/run_bounded_agg.py", "r105/run105.py", "r105/solve105.py",
    "r100/autokey100.py", "r33/data/source_carter_mace_1923_google_ocr.txt",
    "k4kit/data/quad_log10.f32",
}


def read(path):
    return json.loads(path.read_text())


def normalize(obj):
    if isinstance(obj, dict):
        return {k: normalize(v) for k, v in obj.items() if k not in CLOCK_KEYS}
    if isinstance(obj, list):
        return [normalize(v) for v in obj]
    return obj


def differences(a, b, path="$", out=None):
    if out is None:
        out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b)):
            if key not in a or key not in b:
                out.append({"path": path + "." + key, "original": a.get(key), "replay": b.get(key)})
            else:
                differences(a[key], b[key], path + "." + key, out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append({"path": path + ".length", "original": len(a), "replay": len(b)})
        for i, (x, y) in enumerate(zip(a, b)):
            differences(x, y, f"{path}[{i}]", out)
    elif a != b or type(a) != type(b):
        out.append({"path": path, "original": a, "replay": b})
    return out


def metrics(obj):
    rows = obj["M1_plants"]["rows"]
    nulls = obj["M2_nulls"]["rows"]
    rec = [r for r in rows if r["letters"] >= 90]
    per_lag = {str(k): v for k, v in sorted(Counter(r["L"] for r in rec).items())}
    decoy_max = max(r["score"] for r in nulls)
    above = sum(r["score"] > decoy_max for r in rec)
    missed_above = sum(r["score"] > decoy_max for r in rows if r["letters"] < 90)
    bars = {"M1_ge35_and_ge5_per_lag": len(rec) >= 35 and all(per_lag.get(str(k), 0) >= 5 for k in range(1, 6)),
            "detection_ge90pct_above_M": bool(rec) and above / len(rec) >= 0.90}
    gates = {key: obj[key] for key in ("G1a_gauge", "G1b_reflection", "G2_stage1_reference", "G3_reencryption")}
    verdict = "GATE_FAILED" if not all(g["pass"] for g in gates.values()) else "GO" if all(bars.values()) else "NO_POWER"
    consistency = {"plant_count": len(rows) == obj["M1_plants"]["plants"],
                   "ge90": len(rec) == obj["M1_plants"]["recovered_ge90"],
                   "per_lag": per_lag == obj["M1_plants"]["recovered_by_lag"],
                   "null_count": len(nulls) == obj["M2_nulls"]["nulls"],
                   "null_max": decoy_max == obj["M2_nulls"]["max_score_M"],
                   "recoveries_above_M": above == obj["M2_nulls"]["recovered_above_M"],
                   "misses_above_M": missed_above == obj["M2_nulls"]["unrecovered_above_M"],
                   "bars": bars == obj["bars"], "verdict": verdict == obj["verdict"]}
    return {"verdict": obj["verdict"], "plants": len(rows),
            "exact_97": sum(r["letters"] == 97 for r in rows),
            "ge95": sum(r["letters"] >= 95 for r in rows),
            "ge90": sum(r["letters"] >= 90 for r in rows),
            "ge80": sum(r["letters"] >= 80 for r in rows),
            "per_lag_ge90": per_lag, "decoy_max_score": decoy_max,
            "recoveries_above_decoy_max": above,
            "unrecovered_above_decoy_max": missed_above,
            "gates": gates, "bars": bars, "internal_consistency": consistency,
            "E1_plants": obj["E1_sigma_unknown"]["plants"],
            "E1_truncated": obj["E1_sigma_unknown"]["truncated"],
            "E1_best_true_sigma": sum(r["best_is_true_sigma"] for r in obj["E1_sigma_unknown"]["rows"]),
            "E1_ge90": sum(r["best_letters"] >= 90 for r in obj["E1_sigma_unknown"]["rows"])}


def main():
    resource = read(HERE / "RESOURCE_LOG.json")
    assert resource["status"] == "COMPLETE", "Incomplete execution is not a valid replay result"
    source = read(HERE / "INPUT_SOURCE_MANIFEST.json")
    runtime = Path(source["runtime"])
    verified_runtime = []
    frozen_read_methods = {}
    for item in source["checked_files"]:
        repository_file = ROOT / item["file"]
        if repository_file.is_file():
            original_bytes = repository_file.read_bytes()
            frozen_read_methods[item["file"]] = "checkout"
        else:
            original_bytes = subprocess.run(["git", "show", "HEAD:" + item["file"]], cwd=ROOT,
                                            check=True, stdout=subprocess.PIPE).stdout
            frozen_read_methods[item["file"]] = "tracked HEAD blob (file absent in checkout)"
        assert hashlib.sha256(original_bytes).hexdigest() == item["sha256"], item["file"]
        p = runtime / item["file"]
        if item["file"] in RUNTIME_FILES:
            assert hashlib.sha256(p.read_bytes()).hexdigest() == item["sha256"], item["file"]
            verified_runtime.append(item["file"])
    assert set(verified_runtime) == RUNTIME_FILES
    assert hashlib.sha256((runtime / "r105/QA_MANIFEST.json").read_bytes()).hexdigest() == source["qa_manifest_sha256"]
    verified_runtime.append("r105/QA_MANIFEST.json")
    original = read(ROOT / "r105/run_v1/RESULTS.json")
    replay = read(HERE / "REPLAY_RESULTS.json")
    diff = differences(normalize(original), normalize(replay))
    original_metrics, replay_metrics = metrics(original), metrics(replay)
    assert all(original_metrics["internal_consistency"].values()), "Original aggregate recount disagrees"
    assert all(replay_metrics["internal_consistency"].values()), "Replay aggregate recount disagrees"
    result = {"scope": "Original fixed R105 synthetic replay only; not a new independent-text test or K4 recovery",
              "status": "MATCH_EXCEPT_CLOCK_FIELDS" if not diff else "NONREPRODUCTION",
              "exempted_clock_fields": sorted(CLOCK_KEYS),
              "original": original_metrics, "replay": replay_metrics,
              "non_timing_differences": diff,
              "frozen_repository_files_reverified": len(source["checked_files"]),
              "frozen_read_methods": frozen_read_methods,
              "runtime_files_reverified": sorted(verified_runtime),
              "resource_status": resource["status"],
              "cpu_seconds": resource["cpu_seconds"], "wall_seconds": resource["wall_seconds"],
              "peak_rss_mb": resource["max_rss_mb"],
              "original_sha256": hashlib.sha256((ROOT / "r105/run_v1/RESULTS.json").read_bytes()).hexdigest(),
              "replay_sha256": hashlib.sha256((HERE / "REPLAY_RESULTS.json").read_bytes()).hexdigest(),
              "comparator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE / "COMPARISON.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "differences": len(diff),
                      "replay_metrics": result["replay"], "resource_status": resource["status"]}, indent=2))


if __name__ == "__main__":
    main()
