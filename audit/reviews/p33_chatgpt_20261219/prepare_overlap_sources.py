#!/usr/bin/env python3
"""Reconstruct pinned R59 training and P33 development text for post-reveal overlap checks.

No K4 input, acceptance secret, language-model tuning or public raw-text output.
Downloaded data stay in the explicitly supplied external directory. Hash mismatches stop.
"""
import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--manifest", required=True)
    a = ap.parse_args()
    data = Path(a.data).resolve()
    assert ROOT not in data.parents and data != ROOT
    for name in ("raw", "nltk", "corpus", "devpool"):
        (data / name).mkdir(parents=True, exist_ok=True)
    script = ROOT / "r59/corpus/build_corpus.py"
    spec = importlib.util.spec_from_file_location("r59_corpus_metadata", script)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    requests = [(m.BASE.format(repo=repo, file=f), data / "raw" / (repo + ".txt"), h)
                for repo, f, h, _ in m.BOOKS]
    requests += [(m.NLTK_URL.format(name=name), data / "nltk" / (name + ".zip"), h)
                 for name, h in m.NLTK.items()]

    def fetch(item):
        url, path, expected = item
        if not path.exists():
            with urllib.request.urlopen(url, timeout=45) as r:
                blob = r.read()
            if hashlib.sha256(blob).hexdigest() != expected:
                raise RuntimeError("source hash mismatch: " + path.name)
            path.write_bytes(blob)
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        assert actual == expected, path.name
        print("verified", path.name, flush=True)
        return {"file": path.name, "url": url, "sha256": actual, "bytes": path.stat().st_size}

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        sources = list(pool.map(fetch, requests))
    subprocess.run([sys.executable, "-I", str(script), "build", str(data / "raw"),
                    str(data / "corpus"), str(data / "nltk")], cwd=ROOT, check=True)
    # The historical P33 development pool consists of these same six pinned raw books.
    for repo, _, _, role in m.BOOKS:
        if role != "train":
            shutil.copyfile(data / "raw" / (repo + ".txt"), data / "devpool" / (repo + ".txt"))
    train = data / "corpus/train.txt"
    assert len(train.read_text().strip()) == 23373368
    result = {"scope": "Post-reveal source reconstruction only; no K4 or solver execution",
              "corpus_builder_sha256": hashlib.sha256(script.read_bytes()).hexdigest(),
              "train_sha256": hashlib.sha256(train.read_bytes()).hexdigest(),
              "training_letters": len(train.read_text().strip()), "sources": sources,
              "development_books": sorted(p.name for p in (data / "devpool").glob("*.txt"))}
    Path(a.manifest).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("Pinned training/development sources verified; manifest saved.", flush=True)


if __name__ == "__main__":
    main()
