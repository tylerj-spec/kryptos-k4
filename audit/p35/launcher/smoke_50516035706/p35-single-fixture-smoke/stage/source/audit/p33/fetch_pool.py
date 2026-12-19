#!/usr/bin/env python3
"""P33 acceptance plaintext pool: fresh public-domain English books chosen by the seed (DESIGN.md sections 3 and 9).

Run by the BUILDER only (Tyler, on a computer this session cannot reach). The seed picks Project Gutenberg ebook
numbers uniformly from a registered range, skipping every number that appears anywhere in this repository
(exclusion scan below), and keeps the first `--n-docs` that download, declare "Language: English" and have at
least `--min-letters` letters after the licence boilerplate is removed.

  P33_SEED=$(cat ~/p33_seed.txt) python3 -I audit/p33/fetch_pool.py --seed-env P33_SEED --out ~/p33_pool

Prints counts only (never an ebook number or text), so its output may be pasted anywhere. The files it writes stay on
the builder's computer; their sha256 manifest goes into the sealed truth record and is published after the reveal.
"""
import argparse
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import builder as B  # noqa: E402
import sealing as S  # noqa: E402

ID_RANGE = (1000, 74999)
SCAN_SUFFIXES = {".json", ".tsv", ".md", ".py", ".txt", ".csv", ".yml", ".yaml"}
ID_PATTERNS = [
    re.compile(r"book:[^\s\"',]*?_(\d{1,5})\b"),
    re.compile(r"(?:pg|PG)(\d{1,5})\b"),
    re.compile(r"(?:ebooks|epub|files)/(\d{1,5})\b"),
    re.compile(r"[Ee][Bb]ook\s*#\s*(\d{1,5})\b"),
    re.compile(r"[Gg]utenberg[^\n]{0,40}?\b(\d{4,5})\b"),
    re.compile(r"#\s?(\d{3,5})\b"),
    re.compile(r"[A-Za-z]_(\d{3,5})\b"),
]
URLS = ("https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt",)
USER_AGENT = "p33-builder/1 (research test-set construction)"


def excluded_ids(root=ROOT):
    """Every ebook number in ID_RANGE mentioned anywhere in the repository (over-exclusion is harmless)."""
    out = set()
    for p in Path(root).rglob("*"):
        if not p.is_file() or p.suffix.lower() not in SCAN_SUFFIXES or ".git" in p.parts:
            continue
        try:
            if p.stat().st_size > 20_000_000:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for rx in ID_PATTERNS:
            for m in rx.finditer(text):
                n = int(m.group(1))
                if ID_RANGE[0] <= n <= ID_RANGE[1]:
                    out.add(n)
    return out


def fetch(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except Exception:  # noqa: BLE001  (fall back to the system curl, e.g. a macOS Python without certificates)
        try:
            return subprocess.run(["curl", "-sSfL", "--max-time", str(timeout), "-A", USER_AGENT, url],
                                  capture_output=True, check=True).stdout
        except Exception:  # noqa: BLE001
            return None


def letters(text):
    return sum(c.isascii() and c.isalpha() for c in text)


def acceptable(raw, min_letters):
    text = raw.decode("utf-8", errors="replace")
    head = text[:6000]
    if not re.search(r"^Language:\s*English\s*$", head, re.M):
        return None
    body = B.strip_gutenberg(text)
    if len(body) == len(text) or letters(body) < min_letters:
        return None
    return text


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--seed-env")
    g.add_argument("--seed-file")
    g.add_argument("--dev-seed")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-docs", type=int, default=40)
    ap.add_argument("--min-letters", type=int, default=30000)
    ap.add_argument("--max-attempts", type=int, default=400)
    ap.add_argument("--delay", type=float, default=1.5)
    a = ap.parse_args(argv)
    if a.seed_env:
        seed = S.seed_from_hex(os.environ.get(a.seed_env, ""))
    elif a.seed_file:
        seed = S.seed_from_hex(Path(a.seed_file).expanduser().read_text())
    else:
        seed = S.dev_seed(a.dev_seed)
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    excl = excluded_ids()
    rng = S.DRBG(seed, "pool")
    tried, kept = set(), 0
    for _ in range(a.max_attempts):
        if kept >= a.n_docs:
            break
        n = rng.randint(*ID_RANGE)
        if n in excl or n in tried:
            continue
        tried.add(n)
        raw = None
        for u in URLS:
            raw = fetch(u.format(n=n))
            if raw:
                break
        time.sleep(a.delay)
        text = acceptable(raw, a.min_letters) if raw else None
        if text is None:
            continue
        (out / f"g{n}.txt").write_text(text, encoding="utf-8")
        kept += 1
    print(f"P33 pool: kept {kept} of {len(tried)} tried ebook numbers ({len(excl)} excluded by the repository scan)")
    return 0 if kept >= a.n_docs else 1


if __name__ == "__main__":
    sys.exit(main())
