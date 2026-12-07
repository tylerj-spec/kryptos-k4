#!/usr/bin/env python3
"""Tests for the P33 reveal-order checker (reveal_check.py). Synthetic only; no network, no K4 input.

Each case builds a throwaway git repository holding copies of evaluate.py, sealing.py and reveal_check.py, a
PROTOCOL.sha256 over them and a FROZEN.json, then commits a small sealed build (test seed), an oracle answer file and
the seed reveal in some order, and runs the copied checker there.
  correct order                                   -> exit 0, standards met
  reveal committed before the answers             -> refused
  a frozen file edited after the build            -> refused
  wrong seed revealed                             -> refused
  answers committed twice                         -> refused
  answers commit also edits the sealed truth file -> refused
  freeze commit after the build                   -> refused
  build counts differ from FROZEN.json's counts   -> refused
  a development (public-seed) build               -> refused
  answers made from a different challenges.json   -> refused
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import builder as B  # noqa: E402
import sealing as S  # noqa: E402
import test_p33 as T  # noqa: E402

FAILS = []
MENU = "p33-dev-menu-2"
FILES = ("evaluate.py", "sealing.py", "reveal_check.py")


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def sh(repo, *args):
    r = subprocess.run(list(args), cwd=repo, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{args}: {r.stderr}")
    return r.stdout


def commit(repo, msg, paths):
    sh(repo, "git", "add", *paths)
    sh(repo, "git", "commit", "-q", "-m", msg)


def make_case(tmp, name, build, order, frozen_counts=None, answers_from=None):
    repo = Path(tmp) / name
    p33 = repo / "audit" / "p33"
    acc = p33 / "acceptance" / "t1"
    acc.mkdir(parents=True)
    sh(repo, "git", "init", "-q")
    sh(repo, "git", "config", "user.email", "test@example.invalid")
    sh(repo, "git", "config", "user.name", "p33 test")
    sh(repo, "git", "config", "commit.gpgsign", "false")
    for f in FILES:
        shutil.copy(HERE / f, p33 / f)
    challenges, sealed, oracle, seed_hex = build
    frozen = {"menu": MENU, "c_star": 0.9, "cpu_budget_s": 300, "counts": frozen_counts or challenges["counts"],
              "thresholds": {"top1": 0.8, "exact_within_top1": 0.5, "family_min_n": 3, "recoverable_min_n": 10,
                             "negatives_min_n": 10, "max_confident_false": 1}}
    (p33 / "FROZEN.json").write_text(json.dumps(frozen))
    listed = [f"audit/p33/{f}" for f in FILES + ("FROZEN.json",)]
    proto = "".join(f"{hashlib.sha256((repo / x).read_bytes()).hexdigest()}  {x}\n" for x in listed)
    (p33 / "PROTOCOL.sha256").write_text(proto)
    proto_sha = hashlib.sha256(proto.encode()).hexdigest()
    answers = dict(oracle, protocol_sha256=proto_sha,
                   challenges_sha256=hashlib.sha256(json.dumps(answers_from or challenges).encode()).hexdigest())
    rel = "audit/p33/acceptance/t1/"
    steps = {
        "freeze": lambda: commit(repo, "freeze", listed + ["audit/p33/PROTOCOL.sha256"]),
        "build": lambda: ((acc / "challenges.json").write_text(json.dumps(challenges)),
                          (acc / "truth.sealed").write_bytes(sealed),
                          commit(repo, "build", [rel + "challenges.json", rel + "truth.sealed"])),
        "answers": lambda: ((acc / "answers.json").write_text(json.dumps(answers)),
                            commit(repo, "answers", [rel + "answers.json"])),
        "answers_again": lambda: ((acc / "answers.json").write_text(json.dumps(answers, indent=1)),
                                  commit(repo, "answers again", [rel + "answers.json"])),
        "answers_and_truth": lambda: ((acc / "answers.json").write_text(json.dumps(answers)),
                                      (acc / "truth.sealed").write_bytes(sealed + b"\n"),
                                      commit(repo, "answers + truth", [rel + "answers.json", rel + "truth.sealed"])),
        "reveal": lambda: ((acc / "SEED_REVEAL.txt").write_text(seed_hex + "\n"),
                           commit(repo, "reveal", [rel + "SEED_REVEAL.txt"])),
        "reveal_wrong": lambda: ((acc / "SEED_REVEAL.txt").write_text(S.dev_seed("P33_TEST_WRONG").hex() + "\n"),
                                 commit(repo, "reveal", [rel + "SEED_REVEAL.txt"])),
        "edit_frozen": lambda: ((p33 / "evaluate.py").write_text((p33 / "evaluate.py").read_text() + "\n# edit\n"),
                                commit(repo, "edit", ["audit/p33/evaluate.py"])),
    }
    for st in order:
        steps[st]()
    r = subprocess.run([sys.executable, "-I", str(p33 / "reveal_check.py"), str(acc)], cwd=repo,
                       capture_output=True, text=True)
    return r


def main():
    with tempfile.TemporaryDirectory() as tmp:
        docs = B.load_pool(T.synthetic_pool(tmp))
        seed = S.dev_seed("P33_TEST_REVEAL_ONLY")
        counts = {"D1": 3, "D2": 3, "D3": 3, "D4": 3, "O3": 3, "N1": 3, "N2": 3, "N3": 3, "O1": 2, "O2": 2}
        challenges, truth = B.build(seed, docs, counts, "sealed", None, MENU)
        sealed = S.seal(seed, S.canonical(truth))
        build = (challenges, sealed, T.oracle_answers(truth), seed.hex())
        ok = ["freeze", "build", "answers", "reveal"]
        r = make_case(tmp, "ok", build, ok)
        check("correct order: verified and scored (oracle meets the standards)",
              r.returncode == 0 and "reveal order and freeze verified" in r.stdout and "standards met: True" in r.stdout)
        cases = [
            ("reveal before answers", ["freeze", "build", "reveal", "answers"], "not a strict ancestor"),
            ("frozen file edited after the build", ["freeze", "build", "edit_frozen", "answers", "reveal"],
             "differ from PROTOCOL"),
            ("wrong seed revealed", ["freeze", "build", "answers", "reveal_wrong"], "does not match the published"),
            ("answers committed twice", ["freeze", "build", "answers", "answers_again", "reveal"], "exactly once"),
            ("answers commit edits the sealed truth", ["freeze", "build", "answers_and_truth", "reveal"],
             "exactly once"),
            ("freeze after the build", ["build", "freeze", "answers", "reveal"], "freeze commit"),
        ]
        for i, (name, order, why) in enumerate(cases):
            r = make_case(tmp, f"bad{i}", build, order)
            check(f"{name}: refused ({why})", r.returncode != 0 and "REVEAL CHECK FAILED" in r.stdout
                  and why in r.stdout and "standards met" not in r.stdout)
        wrong = dict(counts, N3=4)
        r = make_case(tmp, "bad_counts", build, ok, frozen_counts=wrong)
        check("build counts differ from the frozen counts: refused", r.returncode != 0 and "frozen counts" in r.stdout
              and "standards met" not in r.stdout)
        dch, dtruth = B.build(seed, docs, counts, "dev", "P33_DEV_SEED_X", MENU)
        dev_build = (dch, S.seal(seed, S.canonical(dtruth)), T.oracle_answers(dtruth), seed.hex())
        r = make_case(tmp, "bad_dev", dev_build, ok)
        check("a development (public-seed) build: refused", r.returncode != 0 and "not 'sealed'" in r.stdout
              and "standards met" not in r.stdout)
        other = dict(challenges, challenges=list(reversed(challenges["challenges"])))
        r = make_case(tmp, "bad_chsha", build, ok, answers_from=other)
        check("answers made from a different challenges.json: refused", r.returncode != 0
              and "different challenges.json" in r.stdout and "standards met" not in r.stdout)
    print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
