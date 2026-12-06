#!/usr/bin/env python3
"""R133 solver runner: R59's frozen running-key solver (r59/blind/rk_solve.cpp, unchanged) on depth inputs.

Each row is (row_id, letters, X name); the row is solved under the single convention X_VARB with R59's registered
parameters (BEAM 100000, TOPN 2000, LAMBDA 1, POLISH_M 3, POLISH_WORDS 20000). Rows are split into shards per X and run
as a pool of PROCS solver processes. The solver reads only the shard files: no truth, no K4 clue data."""
import hashlib
import json
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORDS = ROOT / "k4kit/data/word_model_orth.tsv"
PARAMS = ["100000", "2000", "1", None, "3", "20000"]   # BEAM TOPN LAMBDA CONVENTION POLISH_M POLISH_WORDS


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check_lm(lm):
    reg = (ROOT / "r59/blind/LM_SHA256").read_text().split()[0]
    if sha(lm) != reg:
        raise SystemExit("language model sha256 does not match r59/blind/LM_SHA256")


def run_rows(rows, workdir, solver, lm, procs=4, shards_per_x=4, words=WORDS):
    """rows: list of (row_id, letters, xname). Returns {row_id: parsed result line}. Refuses an existing workdir."""
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=False)
    ids = [r[0] for r in rows]
    if len(set(ids)) != len(ids):
        raise SystemExit("duplicate row ids")
    jobs = []
    for xname in ("AZ", "KRY"):
        sub = [r for r in rows if r[2] == xname]
        for s in range(shards_per_x):
            part = sub[s::shards_per_x]
            if not part:
                continue
            tsv = workdir / f"shard_{xname}_{s}.tsv"
            tsv.write_text("".join(f"{rid}\t{letters}\n" for rid, letters, _ in part))
            params = list(PARAMS)
            params[3] = f"{xname}_VARB"
            jobs.append(([str(solver), str(lm), str(words), str(tsv), str(tsv.with_suffix(".jsonl"))] + params,
                         tsv.with_suffix(".log")))
    running, queue = [], list(jobs)
    while queue or running:
        while queue and len(running) < procs:
            cmd, log = queue.pop(0)
            running.append(subprocess.Popen(cmd, stderr=open(log, "w"), stdout=subprocess.DEVNULL))
        done = [p for p in running if p.poll() is not None]
        for p in done:
            running.remove(p)
            if p.returncode != 0:
                for q in running:
                    q.wait()
                raise SystemExit("solver failed; see logs in " + str(workdir))
        if not done:
            time.sleep(0.5)
    res = {}
    for cmd, _ in jobs:
        for line in Path(cmd[4]).read_text().splitlines():
            if line.strip():
                j = json.loads(line)
                res[j["id"]] = j
    if set(res) != set(ids):
        raise SystemExit("missing solver results")
    return res
