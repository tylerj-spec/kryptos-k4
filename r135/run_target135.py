#!/usr/bin/env python3
"""R135 target (PREREGISTRATION section 6). Runs once, only after the gate's GO and its freeze are committed and
pushed. CRIB_ASSISTED, exact:
  * the K4 ciphertext with the 24 published letters, modes PA and CA, kernel, full corpus;
  * a reference re-check of the full K4 scan in both modes (settings, V and V1 histograms, hit lists);
  * 20 K4 letter-shuffles (seed 1350400), kernel, both modes, as a descriptive null;
  * the group sizes of the ciphertext letters at the 24 positions (for the conditional chance check, section 7).
Hits are recorded by setting only. No decryption is produced.
Usage: python3 -I r135/run_target135.py --raw132 DIR --raw134 DIR --work DIR --out-dir r135/k4"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse  # noqa: E402
import ast  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import corpus135 as C  # noqa: E402
import ref135 as R  # noqa: E402
import scan135 as K  # noqa: E402

CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
SHUFFLE_SEED, N_SHUF = 1350400, 20
N = 97
POS = list(range(21, 34)) + list(range(63, 74))
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
GATE = "r135/holdout/GATE.json"
GATE_LOG = "r135/holdout/GATE_RESOURCE_LOG.json"
GATE_FREEZE = "r135/holdout/GATE_FROZEN.sha256"


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


def verify_manifest(rel):
    entries = {}
    for line in (ROOT / rel).read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        need(sha_file(ROOT / name) == digest, f"{rel}: hash mismatch for {name}")
        entries[name] = digest
    return entries


def committed(rel):
    out = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True)
    need(out.returncode == 0 and out.stdout == (ROOT / rel).read_bytes(), f"{rel} is not committed as on disk")


def prerequisites():
    qa = json.loads((HERE / "QA_MANIFEST.json").read_text())
    need(qa.get("gate_verdict") == "GO" and qa.get("mode") == "crib_assisted", "QA manifest does not say GO")
    need(qa.get("preregistration_sha256") == sha_file(HERE / "PREREGISTRATION.md"), "preregistration hash mismatch")
    verify_manifest("r135/PROTOCOL.sha256")
    source = verify_manifest("r135/SOURCE.sha256")
    gate = json.loads((ROOT / GATE).read_text())
    need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    need(all(gate["source_sha256"][f] == source[f] for f in gate["source_sha256"]), "gate covers other source")
    need(set(gate["source_sha256"]) == set(source), "gate and source manifest list different files")
    need(json.loads((ROOT / GATE_LOG).read_text())["status"] == "COMPLETE", "gate run was not COMPLETE")
    frozen = verify_manifest(GATE_FREEZE)
    need({GATE, GATE_LOG, "r135/PROTOCOL.sha256", "r135/SOURCE.sha256"} <= set(frozen), "incomplete gate freeze")
    for rel in (GATE, GATE_LOG, GATE_FREEZE, "r135/SOURCE.sha256", "r135/PROTOCOL.sha256", "r135/QA_MANIFEST.json"):
        committed(rel)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return head, gate


def observations():
    path = ROOT / "r73/sealed/reveal_k4.py"
    need(sha_file(path) == CLUE_SHA, "published observation source changed")
    found = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)]
    need(len(found) == 1, "expected one literal CLUES assignment")
    obs = {s + i: ch for s, text in found[0] for i, ch in enumerate(text)}
    need(sorted(obs) == POS, "published positions differ from the protocol positions")
    return "".join(obs.get(i, "?") for i in range(N))


def shuffles(ct):
    rng = random.Random(SHUFFLE_SEED)
    out, seen = [], {ct}
    while len(out) < N_SHUF:
        lst = list(ct)
        rng.shuffle(lst)
        s = "".join(lst)
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def kernel_summary(r):
    keys = ("settings", "docs_scanned", "letters_scanned", "checked_positions", "exact", "drop", "min_V", "n_min_V",
            "min_V1", "n_min_V1", "min_V_list", "min_V1_list", "selfchecks", "hits_truncated", "hist_V", "hist_V1",
            "hits")
    return {k: r[k] for k in keys}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw132", type=Path, required=True)
    ap.add_argument("--raw134", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args()
    out = a.out_dir
    need(not (out / "AGGREGATES.json").exists(), "outputs already exist; no overwrite or retry")
    need(ROOT not in a.work.resolve().parents and a.work.resolve() != ROOT, "--work must be outside the repository")
    a.work.mkdir(parents=True, exist_ok=True)
    t0w, t0c = time.time(), time.process_time()
    head, gate = prerequisites()

    docs = C.load(a.raw132, a.raw134)
    s = C.summary(docs)
    corpus = a.work / "corpus135_target.bin"
    s["bin_sha256"] = C.write_bin([t for _, t in docs], corpus)
    need(s["corpus_sha256"] == gate["G0_corpus"]["corpus_sha256"], "corpus differs from the gate's")
    need(s["bin_sha256"] == gate["G0_corpus"]["bin_sha256"], "corpus file differs from the gate's")
    lens, text = C.read_bin(corpus)
    binary, build = K.build(a.work)
    need(build["source_sha256"] == gate["source_sha256"]["r135/onefree135.c"], "kernel source differs from the gate's")
    print("corpus", s["documents"], "documents", s["letters"], "letters", flush=True)

    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == CT_SHA, "ciphertext source hash mismatch")
    ct = raw.decode("ascii").strip()
    need(len(ct) == N and all(c in AZ for c in ct), "invalid ciphertext")
    want = observations()
    groups = sorted(Counter(ct[i] for i in POS).values(), reverse=True)

    k4, recheck = {}, {}
    for mode in ("PA", "CA"):
        t = time.time()
        k = K.scan(binary, mode, ct, want, corpus)
        need(k["docs_scanned"] == s["documents"] and k["settings"] == s["window_starts_per_direction"] * 56,
             "kernel coverage differs from the registration")
        k4[mode] = kernel_summary(k) | {"seconds": round(time.time() - t, 1)}
        print("K4", mode, "settings", k["settings"], "exact", k["exact"], "drop", k["drop"], "min_V", k["min_V"],
              "min_V1", k["min_V1"], k4[mode]["seconds"], "s", flush=True)
        t = time.time()
        r = R.scan(mode, ct, want, lens, text, workers=4)
        dis = K.agree(k, r)
        recheck[mode] = {"disagreements": dis, "reference_settings": r["settings"],
                         "reference_hits": len(r["hits"]), "seconds": round(time.time() - t, 1)}
        print("reference", mode, "disagreements", dis, recheck[mode]["seconds"], "s", flush=True)

    shuf = shuffles(ct)
    need(all(Counter(x) == Counter(ct) for x in shuf), "shuffle frequency mismatch")
    null = []
    for n, x in enumerate(shuf):
        rec = {}
        for mode in ("PA", "CA"):
            r = K.scan(binary, mode, x, want, corpus)
            need(r["settings"] == s["window_starts_per_direction"] * 56, "shuffle coverage differs")
            rec[mode] = {k: r[k] for k in ("settings", "exact", "drop", "min_V", "n_min_V", "min_V1", "n_min_V1",
                                           "selfchecks", "hits_truncated", "hits")}
        rec["ct_group_sizes"] = sorted(Counter(x[i] for i in POS).values(), reverse=True)
        null.append(rec)
        print("null", n + 1, {m: (rec[m]["exact"], rec[m]["drop"], rec[m]["min_V"], rec[m]["min_V1"])
                              for m in ("PA", "CA")}, flush=True)

    out.mkdir(parents=True, exist_ok=True)
    res = {"round": "R135", "head_commit_at_start": head, "ciphertext_sha256": CT_SHA, "clue_source_sha256": CLUE_SHA,
           "corpus": s, "kernel_build": build, "checked_positions": len(POS), "ct_group_sizes": groups,
           "k4": k4, "reference_recheck": recheck,
           "null": {"seed": SHUFFLE_SEED, "n": N_SHUF,
                    "shuffles_sha256": hashlib.sha256("\n".join(shuf).encode()).hexdigest(), "scans": null},
           "wall_s": round(time.time() - t0w, 2), "cpu_s_main_process": round(time.process_time() - t0c, 2)}
    (out / "AGGREGATES.json").write_text(json.dumps(res, indent=1) + "\n")
    print("DONE K4 hits", {m: (k4[m]["exact"], k4[m]["drop"]) for m in k4}, "reference disagreements",
          sum(len(v["disagreements"]) for v in recheck.values()), flush=True)


if __name__ == "__main__":
    main()
