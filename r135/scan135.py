#!/usr/bin/env python3
"""R135 kernel driver: builds r135/onefree135.c, runs it over parts of a corpus file in parallel (up to 4 processes),
and parses and merges its output. Holds no cipher logic. Library module; reads nothing by itself.

The merged result has the reference's convention (r135/ref135.py): settings, V and V1 histograms (int -> count) and hit
tuples of strings (EXACT|DROP, doc, fwd|rev, AZ|KRY, alphabet, operation class, offset, V, V1, drops); plus the kernel's
own totals (exact, drop, min_V, n_min_V, min_V1, n_min_V1, selfchecks, hits_truncated, docs and letters scanned) and up
to MAXLIST settings at each minimum."""
import hashlib
import struct
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "onefree135.c"
CFLAGS = ["-O3", "-march=native", "-Wall", "-Wextra", "-Werror"]
WORKERS = 4
MAXLIST = 50
INT_KEYS = ("corpus_docs", "corpus_letters", "part", "nparts", "docs_scanned", "letters_scanned", "checked_positions",
            "settings", "exact", "drop", "min_V", "n_min_V", "min_V1", "n_min_V1", "selfchecks", "hits_truncated")


def build(workdir):
    """Compile the kernel into workdir; return (binary path, build record)."""
    out = Path(workdir).resolve() / "onefree135"
    subprocess.run(["gcc", *CFLAGS, "-o", str(out), str(SOURCE)], check=True)
    ver = subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    return out, {"gcc": ver, "cflags": " ".join(CFLAGS),
                 "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                 "binary_sha256": hashlib.sha256(out.read_bytes()).hexdigest()}


def parse(text):
    meta, hits, hv, hv1, minv, minv1 = {}, [], {}, {}, [], []
    for line in text.splitlines():
        f = line.split("\t")
        if f[0] == "hit":
            if len(f) != 11:
                raise SystemExit("malformed hit line: " + line)
            hits.append(tuple(f[1:]))
        elif f[0] == "V":
            hv[int(f[1])] = int(f[2])
        elif f[0] == "V1":
            hv1[int(f[1])] = int(f[2])
        elif f[0] == "minV":
            minv.append((int(f[1]), tuple(f[2:])))
        elif f[0] == "minV1":
            minv1.append((int(f[1]), tuple(f[2:])))
        elif f[0] in INT_KEYS:
            meta[f[0]] = int(f[1])
        else:
            raise SystemExit("unknown kernel output line: " + line)
    if set(meta) != set(INT_KEYS):
        raise SystemExit("kernel output incomplete")
    meta["min_V_list"] = [s for v, s in minv if v == meta["min_V"]]
    meta["min_V1_list"] = [s for v, s in minv1 if v == meta["min_V1"]]
    meta.update({"hist_V": hv, "hist_V1": hv1, "hits": hits})
    return meta


def run_part(binary, mode, ct, want, corpus, part, nparts):
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out.tsv"
        p = subprocess.run([str(binary), mode, ct, want, str(corpus), str(out), str(part), str(nparts)],
                           capture_output=True, text=True)
        if p.returncode != 0:
            raise SystemExit(f"kernel failed (exit {p.returncode}): {p.stderr.strip()}")
        return parse(out.read_text())


def merge(parts):
    if not parts:
        raise SystemExit("no kernel parts")
    first = parts[0]
    for r in parts:
        if (r["corpus_docs"], r["corpus_letters"], r["checked_positions"]) != \
                (first["corpus_docs"], first["corpus_letters"], first["checked_positions"]):
            raise SystemExit("kernel parts read different inputs")
    hv, hv1 = Counter(), Counter()
    for r in parts:
        hv.update(r["hist_V"])
        hv1.update(r["hist_V1"])
    mv = min(r["min_V"] for r in parts)
    mv1 = min(r["min_V1"] for r in parts)
    out = {k: sum(r[k] for r in parts) for k in ("docs_scanned", "letters_scanned", "settings", "exact", "drop",
                                                 "selfchecks", "hits_truncated")}
    out.update({"corpus_docs": first["corpus_docs"], "corpus_letters": first["corpus_letters"],
                "checked_positions": first["checked_positions"], "parts": len(parts),
                "min_V": mv, "n_min_V": sum(r["n_min_V"] for r in parts if r["min_V"] == mv),
                "min_V1": mv1, "n_min_V1": sum(r["n_min_V1"] for r in parts if r["min_V1"] == mv1),
                "min_V_list": sorted(s for r in parts if r["min_V"] == mv for s in r["min_V_list"])[:MAXLIST],
                "min_V1_list": sorted(s for r in parts if r["min_V1"] == mv1 for s in r["min_V1_list"])[:MAXLIST],
                "hist_V": {k: hv[k] for k in sorted(hv)}, "hist_V1": {k: hv1[k] for k in sorted(hv1)},
                "hits": sorted(h for r in parts for h in r["hits"])})
    if sum(out["hist_V"].values()) != out["settings"] or sum(out["hist_V1"].values()) != out["settings"]:
        raise SystemExit("kernel histograms do not sum to the setting count")
    if out["exact"] + out["drop"] != len(out["hits"]) and not out["hits_truncated"]:
        raise SystemExit("kernel hit count mismatch")
    return out


def header_lengths(corpus):
    """Document lengths from a corpus file's header (the letters are not read)."""
    with open(corpus, "rb") as f:
        head = f.read(16)
        if head[:8] != b"R135CORP":
            raise SystemExit("bad corpus header")
        nd = struct.unpack("<q", head[8:16])[0]
        return list(struct.unpack(f"<{nd}q", f.read(8 * nd)))


def scan(binary, mode, ct, want, corpus, nparts=32, parts=None):
    """Kernel scan of the documents d with d % nparts in parts (default: all parts), WORKERS processes at a time.
    Parts are dispatched largest first (scheduling only; the merged result does not depend on the order)."""
    parts = list(range(nparts)) if parts is None else list(parts)
    lens = header_lengths(corpus)
    size = {p: sum(n for d, n in enumerate(lens) if d % nparts == p) for p in parts}
    parts.sort(key=lambda p: (-size[p], p))
    with ThreadPoolExecutor(WORKERS) as ex:
        res = list(ex.map(lambda p: run_part(binary, mode, ct, want, corpus, p, nparts), parts))
    return merge(res)


def run_many(jobs):
    """jobs: [(binary, mode, ct, want, corpus, part, nparts)]; results in order, WORKERS processes at a time."""
    with ThreadPoolExecutor(WORKERS) as ex:
        return list(ex.map(lambda j: run_part(*j), jobs))


def agree(k, r):
    """Kernel result vs reference result: the list of fields that differ (empty = agreement)."""
    dis = []
    if k["settings"] != r["settings"]:
        dis.append("settings")
    if {int(a): int(b) for a, b in k["hist_V"].items()} != {int(a): int(b) for a, b in r["hist_V"].items()}:
        dis.append("hist_V")
    if {int(a): int(b) for a, b in k["hist_V1"].items()} != {int(a): int(b) for a, b in r["hist_V1"].items()}:
        dis.append("hist_V1")
    if sorted(tuple(h) for h in k["hits"]) != sorted(tuple(h) for h in r["hits"]):
        dis.append("hits")
    if k.get("hits_truncated"):
        dis.append("kernel_hits_truncated")
    return dis
