#!/usr/bin/env python3
"""P33 reveal-order checker and public evaluation (DESIGN 9.4, Option L). Standard library + this directory only.

An acceptance directory audit/p33/acceptance/<label>/ is filled in this order, each step its own commit on main:
  A  the builder commits challenges.json and truth.sealed      (built on the builder's own computer from a secret seed)
  B  the solver commits answers.json                            (the frozen solver's output on the ciphertexts only)
  C  the builder commits SEED_REVEAL.txt                        (the 64-hex seed, after B is on main)
This script checks, from git history alone, that the order held and that nothing frozen moved:
  1. challenges.json, truth.sealed, answers.json and SEED_REVEAL.txt were each committed exactly once;
  2. A (both build files) is a strict ancestor of B, and B a strict ancestor of C;
  3. B changes only answers.json (+ an optional solver_log.txt) in the directory; C changes only SEED_REVEAL.txt;
  4. every file listed in PROTOCOL.sha256 still matches it, and neither PROTOCOL.sha256 nor any listed file changed
     after the freeze commit F, which is a strict ancestor of A;
  5. answers.json names the sha256 of PROTOCOL.sha256 that was frozen;
  6. the revealed seed matches the commitment published in challenges.json (A);
  7. the build is a sealed build of the frozen menu with the frozen counts, and the answers were made from this
     challenges.json (when answers.json records its sha256, as run_frozen.py does).
Only then is the sealed truth opened and scored with the frozen c* and thresholds in FROZEN.json.

  python3 -I audit/p33/reveal_check.py audit/p33/acceptance/<label> [--out evaluation.json] [--no-history]
--no-history skips checks 1-5 (local dry runs only; a CI run never passes it).
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import evaluate as E  # noqa: E402
import sealing as S  # noqa: E402

PROTOCOL = HERE / "PROTOCOL.sha256"
FROZEN = HERE / "FROZEN.json"


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if r.returncode not in (0, 1):
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r


def commits_touching(path):
    out = git("log", "--format=%H", "--", str(path)).stdout.split()        # simplified history (merges pruned)
    return out


def is_strict_ancestor(a, b):
    return a != b and git("merge-base", "--is-ancestor", a, b).returncode == 0


def changed_files(commit):
    out = git("diff-tree", "--no-commit-id", "--name-only", "-r", "-m", "--root", commit).stdout.split()
    return sorted(set(out))


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def protocol_entries():
    rows = []
    for line in PROTOCOL.read_text().splitlines():
        if line.strip():
            h, name = line.split(maxsplit=1)
            rows.append((h, name.lstrip("*").strip()))
    return rows


def fail(msgs, text):
    msgs.append(text)
    print("FAIL " + text)


def history_checks(d, msgs):
    rel = d.relative_to(ROOT)
    names = {k: rel / k for k in ("challenges.json", "truth.sealed", "answers.json", "SEED_REVEAL.txt")}
    one = {}
    for k, p in names.items():
        cs = commits_touching(p)
        if len(cs) != 1:
            fail(msgs, f"{p} must be committed exactly once (found {len(cs)} commits)")
        one[k] = cs[-1] if cs else None
    if any(v is None for v in one.values()):
        return
    a1, a2, b, c = one["challenges.json"], one["truth.sealed"], one["answers.json"], one["SEED_REVEAL.txt"]
    for a in (a1, a2):
        if not is_strict_ancestor(a, b):
            fail(msgs, f"build commit {a[:12]} is not a strict ancestor of the answers commit {b[:12]}")
    if not is_strict_ancestor(b, c):
        fail(msgs, f"answers commit {b[:12]} is not a strict ancestor of the reveal commit {c[:12]}")
    allowed_b = {str(rel / "answers.json"), str(rel / "solver_log.txt")}
    extra_b = [f for f in changed_files(b) if f not in allowed_b]
    if extra_b:
        fail(msgs, f"answers commit also changes {extra_b}")
    extra_c = [f for f in changed_files(c) if f != str(rel / "SEED_REVEAL.txt")]
    if extra_c:
        fail(msgs, f"reveal commit also changes {extra_c}")
    fz = commits_touching(PROTOCOL.relative_to(ROOT))
    if not fz:
        fail(msgs, "PROTOCOL.sha256 is not committed")
        return
    f = fz[0]                                         # the latest commit that touched PROTOCOL.sha256
    for a in (a1, a2):
        if not is_strict_ancestor(f, a):
            fail(msgs, f"freeze commit {f[:12]} is not a strict ancestor of the build commit {a[:12]}")
    listed = [name for _, name in protocol_entries()]
    moved = git("log", "--format=%H", f"{f}..HEAD", "--", *listed).stdout.split()
    if moved:
        fail(msgs, f"files listed in PROTOCOL.sha256 changed after the freeze: {[m[:12] for m in moved]}")
    print(f"order: freeze {f[:12]} < build {a1[:12]}/{a2[:12]} < answers {b[:12]} < reveal {c[:12]}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--out")
    ap.add_argument("--no-history", action="store_true")
    a = ap.parse_args(argv)
    d = Path(a.dir).resolve()
    msgs = []
    for k in ("challenges.json", "truth.sealed", "answers.json", "SEED_REVEAL.txt"):
        if not (d / k).exists():
            raise SystemExit(f"missing {d / k}")
    bad = [name for h, name in protocol_entries() if sha256_file(ROOT / name) != h]
    if bad:
        fail(msgs, f"files differ from PROTOCOL.sha256: {bad}")
    if not a.no_history:
        history_checks(d, msgs)
    frozen = json.loads(FROZEN.read_text())
    answers = json.loads((d / "answers.json").read_text())
    proto_sha = sha256_file(PROTOCOL)
    if answers.get("protocol_sha256") != proto_sha:
        fail(msgs, "answers.json does not name the frozen PROTOCOL.sha256")
    challenges = json.loads((d / "challenges.json").read_text())
    if challenges.get("menu") != frozen["menu"]:
        fail(msgs, f"build menu {challenges.get('menu')} is not the frozen menu {frozen['menu']}")
    if challenges.get("seed_kind") != "sealed":
        fail(msgs, f"build seed kind is {challenges.get('seed_kind')!r}, not 'sealed'")
    if "counts" in frozen and challenges.get("counts") != frozen["counts"]:
        fail(msgs, f"build counts {challenges.get('counts')} are not the frozen counts {frozen['counts']}")
    if "challenges_sha256" in answers and answers["challenges_sha256"] != sha256_file(d / "challenges.json"):
        fail(msgs, "answers.json was made from a different challenges.json")
    seed = S.seed_from_hex((d / "SEED_REVEAL.txt").read_text())
    if S.seed_commitment(seed) != challenges["seed_commitment"]:
        fail(msgs, "revealed seed does not match the published commitment")
    if msgs:
        print(f"REVEAL CHECK FAILED ({len(msgs)} problems); the truth is not scored")
        return 1
    print("reveal order and freeze verified; opening the sealed truth")
    args = ["--challenges", str(d / "challenges.json"), "--sealed", str(d / "truth.sealed"),
            "--seed-file", str(d / "SEED_REVEAL.txt"), "--answers", str(d / "answers.json"),
            "--c-star", str(frozen["c_star"])]
    th = frozen["thresholds"]
    args += ["--top1", str(th["top1"]), "--exact-within-top1", str(th["exact_within_top1"]),
             "--family-min-n", str(th["family_min_n"]), "--recoverable-min-n", str(th["recoverable_min_n"]),
             "--negatives-min-n", str(th["negatives_min_n"]), "--max-confident-false", str(th["max_confident_false"])]
    if a.out:
        args += ["--out", a.out]
    return E.main(args) or 0


if __name__ == "__main__":
    sys.exit(main())
