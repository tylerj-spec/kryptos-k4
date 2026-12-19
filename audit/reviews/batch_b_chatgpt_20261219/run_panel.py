#!/usr/bin/env python3
"""Execute frozen S105 on input-only cases. Never opens truth or reviewer text."""
import os

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import argparse
import hashlib
import importlib.util
import json
import random
import sys
import time
from pathlib import Path

SOURCE_SHA256 = "ba31ac473b072280c198b326690fb242591aed25681a673f676dad77a13368c0"
MODEL_SHA256 = "d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", required=True)
    ap.add_argument("--inputs", required=True)
    ap.add_argument("--inputs-sha256", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    runtime = Path(args.runtime).resolve()
    source = runtime / "r105/solve105.py"
    model = runtime / "k4kit/data/quad_log10.f32"
    assert sha(source) == SOURCE_SHA256
    assert sha(model) == MODEL_SHA256
    assert sha(args.inputs) == args.inputs_sha256
    inputs = json.loads(Path(args.inputs).read_text())
    assert inputs["schema"] == "r105-independent-panel-inputs-v1"
    cases = inputs["cases"]
    assert len(cases) == 80 and len({x["id"] for x in cases}) == 80
    for case in cases:
        assert set(case) == {"id", "ciphertext", "B", "L", "s1", "s2", "solver_seed"}
        assert len(case["ciphertext"]) == 97 and set(case["ciphertext"]) <= set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        assert sorted(case["B"]) == list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        assert case["L"] in range(1, 6) and case["s1"] in (-1, 1) and case["s2"] in (-1, 1)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    assert not (out / "answers.json").exists() and not (out / "progress.jsonl").exists()
    spec = importlib.util.spec_from_file_location("frozen_s105", source)
    solver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(solver)
    rows, timings = [], []
    start_wall, start_cpu = time.monotonic(), time.process_time()
    for index, case in enumerate(cases):
        before = time.process_time()
        answer = solver.solve(case["ciphertext"], case["B"], case["L"],
                              case["s1"], case["s2"], random.Random(case["solver_seed"]))
        A, plaintext = answer["A"], answer["plaintext"]
        assert sorted(A) == list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") and len(plaintext) == 97
        # Primer is an independent additive rank, exactly as in the R105/R100 convention.
        primer = [(case["B"].index(case["ciphertext"][i]) -
                   case["s1"] * A.index(plaintext[i])) % 26 for i in range(case["L"])]
        rows.append({"id": case["id"], **answer, "primer": primer})
        timings.append({"id": case["id"], "cpu_seconds": time.process_time() - before})
        with (out / "progress.jsonl").open("a") as log:
            log.write(json.dumps({"completed": index + 1, **timings[-1]}) + "\n")
        print(f"completed {index + 1}/80: {case['id']}", flush=True)
    result = {"schema": "r105-independent-panel-answers-v1",
              "inputs_sha256": sha(args.inputs), "source_sha256": sha(source),
              "model_sha256": sha(model), "answers": rows}
    (out / "answers.json").write_text(json.dumps(result, indent=2) + "\n")
    (out / "execution.json").write_text(json.dumps({
        "python": sys.version, "numpy": solver.np.__version__, "timings": timings,
        "cpu_seconds": time.process_time() - start_cpu,
        "wall_seconds": time.monotonic() - start_wall,
        "answers_sha256": sha(out / "answers.json")}, indent=2) + "\n")
    print("answers_sha256", sha(out / "answers.json"), flush=True)


if __name__ == "__main__":
    main()
