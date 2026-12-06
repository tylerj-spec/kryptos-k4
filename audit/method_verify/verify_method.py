#!/usr/bin/env python3
"""Sealed method verifier (audit/method_verify/PROTOCOL.md). Runs one method module's decrypt and encrypt on a
ciphertext in two separate child processes and reports checks V0-V6, a verdict and a label. It prints counts,
booleans and sha256 values only, never a text; the plaintext goes only to a --seal file outside the repository.

Usage:
  K4 (claims only; run under audit/run_bounded_agg.py):
    python3 -I audit/method_verify/verify_method.py --k4 --claim audit/method_verify/claims/Cnnn.md \\
        --module MODULE.py --seal /abs/path/outside/repo [--out SUMMARY.json]
  Any other ciphertext and reference plaintext (files of letters A-Z):
    python3 -I audit/method_verify/verify_method.py --ct CT.txt --ref REF.txt --module MODULE.py [--seal ...]"""
import argparse
import ast
import hashlib
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CHILD = HERE / "child_runner.py"
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

ALLOWED_IMPORTS = frozenset({"math", "itertools", "string", "functools", "collections", "operator"})
BLOCKED = frozenset({
    "open", "exec", "eval", "compile", "globals", "locals", "vars", "dir", "getattr", "setattr", "delattr",
    "hasattr", "input", "breakpoint", "memoryview", "print", "help", "exit", "quit", "type", "format",
    "format_map", "attrgetter", "methodcaller", "Formatter", "Template"})
RANDOM_SEED, N_RANDOM, TIMEOUT = 280001, 20, 120
NEAR_FRACTION = 0.8

K4_CT = "r39/ic_gate/k4_ciphertext.txt"
K4_CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
CLUE_SRC = "r73/sealed/reveal_k4.py"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
K4_POS = list(range(21, 34)) + list(range(63, 74))


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_text(s):
    return sha_bytes(s.encode())


# ---------------------------------------------------------------- V0 static check and V6 key material
def docstring_nodes(tree):
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                ids.add(id(body[0].value))
    return ids


def key_material(tree):
    """Letters in string and bytes literals (docstrings excluded) plus decimal digits of numeric literals."""
    docs, total = docstring_nodes(tree), 0
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or id(node) in docs:
            continue
        v = node.value
        if isinstance(v, str):
            total += sum(c.isalpha() for c in v)
        elif isinstance(v, bytes):
            total += sum(chr(b).isalpha() for b in v)
        elif isinstance(v, bool) or v is None:
            continue
        elif isinstance(v, (int, float, complex)):
            total += sum(c.isdigit() for c in repr(v))
    return total


def static_check(source):
    """V0. Returns (ok, reasons, key_material). Reasons name only fixed categories and blocked names, never
    module text."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return False, ["does not parse"], 0
    reasons = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] not in ALLOWED_IMPORTS:
                    reasons.add("import outside the allowed list")
        elif isinstance(node, ast.ImportFrom):
            if node.level != 0 or (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                reasons.add("import outside the allowed list")
            for a in node.names:
                if a.name == "*" or a.name.startswith("_") or a.name in BLOCKED:
                    reasons.add("blocked imported name")
        elif isinstance(node, ast.Name):
            if node.id in BLOCKED:
                reasons.add(f"blocked name: {node.id}")
            elif node.id.startswith("__"):
                reasons.add("name starting with __")
        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("_"):
                reasons.add("attribute starting with _")
            elif node.attr in BLOCKED:
                reasons.add(f"blocked attribute: {node.attr}")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name.startswith("__"):
                reasons.add("definition named with __")
    top = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    for f in ("encrypt", "decrypt"):
        if f not in top:
            reasons.add(f"no top-level {f}()")
    return not reasons, sorted(reasons), key_material(tree)


# ---------------------------------------------------------------- child runs
def random_strings(n):
    rng = random.Random(RANDOM_SEED)
    return ["".join(rng.choice(AZ) for _ in range(n)) for _ in range(N_RANDOM)]


def run_child(module, ct, randoms, timeout):
    job = json.dumps({"ct": ct, "randoms": randoms})
    with tempfile.TemporaryDirectory() as wd:
        try:
            r = subprocess.run([sys.executable, "-I", str(CHILD), str(module)], input=job, capture_output=True,
                               text=True, cwd=wd, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"error": "Timeout"}
    if r.returncode != 0:
        return {"error": "child process failed"}
    try:
        out = json.loads(r.stdout)
    except ValueError:
        return {"error": "unreadable child output"}
    return out if isinstance(out, dict) else {"error": "unreadable child output"}


# ---------------------------------------------------------------- seal
def check_seal_path(seal):
    """The seal must be an absolute path outside the repository that does not exist yet."""
    p = Path(seal)
    need(p.is_absolute(), "--seal must be an absolute path")
    rp = p.parent.resolve() / p.name
    need(rp != ROOT and ROOT not in rp.parents, "--seal must be outside the repository")
    need(not rp.exists() and not p.is_symlink(), "--seal already exists; a seal is never overwritten")
    need(rp.parent.is_dir(), "--seal's directory does not exist")
    return rp


def write_seal(path, text):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(text + "\n")


# ---------------------------------------------------------------- verification
def verify(module, ct, ref, seal=None, timeout=TIMEOUT):
    """Checks V0-V6 for one module. ref maps 0-based positions to letters. Returns a summary without any text."""
    module = Path(module).resolve()
    src = module.read_bytes()
    seal_path = check_seal_path(seal) if seal else None
    n = len(ct)
    out = {"module_sha256": sha_bytes(src), "ct_sha256": sha_text(ct), "n": n, "n_ref": len(ref)}
    ok, reasons, km = static_check(src.decode("utf-8", "replace"))
    out.update(key_material=km, label="PLAINTEXT-ONLY" if km >= n else "METHOD")
    if not ok:
        out.update(verdict="REFUSED", refused=reasons)
        return out
    randoms = random_strings(n)
    a, b = (run_child(module, ct, randoms, timeout) for _ in range(2))
    errors = sorted({x["error"] for x in (a, b) if x.get("error")})
    if errors:
        out.update(verdict="ERROR", errors=errors)
        return out
    pt = a.get("pt")
    well = isinstance(pt, str) and len(pt) == n and all(c in AZ for c in pt)
    checks = {
        "V1_well_formed": well,
        "V2_exact_reencryption": well and a.get("re") == ct,
        "V3_cipher": a.get("gen_fwd") == N_RANDOM and a.get("gen_bwd") == N_RANDOM,
        "V4_deterministic": (a.get("pt"), a.get("re"), a.get("gen_fwd"), a.get("gen_bwd")) ==
                            (b.get("pt"), b.get("re"), b.get("gen_fwd"), b.get("gen_bwd")),
    }
    stable = checks["V4_deterministic"]
    agree = sum(pt[i] == ch for i, ch in ref.items()) if well else 0
    near_bar = math.ceil(NEAR_FRACTION * len(ref))
    checks["V5_agreement"] = well and agree == len(ref)
    failed = [k.split("_")[0] for k, v in checks.items() if not v]
    structural = all(checks[k] for k in ("V1_well_formed", "V2_exact_reencryption", "V3_cipher", "V4_deterministic"))
    if structural and agree == len(ref):
        verdict = "MATCH"
    elif structural and agree >= near_bar:
        verdict = "NEAR"
    else:
        verdict = "FAIL"
    out.update(checks=checks, failed=failed, verdict=verdict, near_bar=near_bar,
               agree=agree if stable else None,
               cipher_tests={"decrypt_encrypt": a.get("gen_fwd"), "encrypt_decrypt": a.get("gen_bwd"),
                             "of": N_RANDOM},
               pt_sha256=sha_text(pt) if (well and stable) else None)
    if verdict == "NEAR":
        out["disagreeing_positions_0based"] = sorted(i for i, ch in ref.items() if pt[i] != ch)
    if seal_path is not None and well and stable:
        write_seal(seal_path, pt)
        out["sealed"] = True
    else:
        out["sealed"] = False
    return out


# ---------------------------------------------------------------- K4 mode
def committed(path):
    rel = str(Path(path).resolve().relative_to(ROOT))
    r = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=ROOT, capture_output=True)
    need(r.returncode == 0, f"{rel} is not committed")
    d = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel], cwd=ROOT)
    need(d.returncode == 0, f"{rel} differs from the committed version")


def published_letters():
    path = ROOT / CLUE_SRC
    need(sha_bytes(path.read_bytes()) == CLUE_SHA, "published-letter source changed")
    found = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)]
    need(len(found) == 1, "expected one literal CLUES assignment")
    obs = {s + i: ch for s, text in found[0] for i, ch in enumerate(text)}
    need(sorted(obs) == K4_POS, "published positions differ from the protocol positions")
    return obs


def k4_inputs(claim, module, seal):
    """Every refusal here comes before any K4 file is read."""
    need(claim is not None and Path(claim).is_file(), "K4 mode needs a claim record (--claim)")
    need(Path(claim).resolve().parent == HERE / "claims", "the claim record must be in audit/method_verify/claims/")
    committed(claim)
    m = re.findall(r"^Module sha256:\s*([0-9a-f]{64})\s*$", Path(claim).read_text(), re.M)
    need(len(m) == 1, "the claim record must state exactly one 'Module sha256:' line")
    need(sha_bytes(Path(module).read_bytes()) == m[0], "the module does not match the claim record")
    need(seal is not None, "K4 mode needs --seal")
    check_seal_path(seal)
    raw = (ROOT / K4_CT).read_bytes()
    need(sha_bytes(raw) == K4_CT_SHA, "K4 ciphertext source hash mismatch")
    ct = raw.decode("ascii").strip()
    need(len(ct) == 97 and all(c in AZ for c in ct), "invalid K4 ciphertext")
    return ct, published_letters()


def read_letters(path):
    s = Path(path).read_text().strip()
    need(s and all(c in AZ for c in s), f"{path} must hold letters A-Z only")
    return s


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", required=True, type=Path)
    ap.add_argument("--k4", action="store_true")
    ap.add_argument("--claim", type=Path)
    ap.add_argument("--ct", type=Path)
    ap.add_argument("--ref", type=Path)
    ap.add_argument("--seal")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    if a.k4:
        need(a.ct is None and a.ref is None, "--k4 takes no --ct or --ref")
        ct, ref = k4_inputs(a.claim, a.module, a.seal)
        mode = "K4"
    else:
        need(a.ct is not None and a.ref is not None, "give --k4, or both --ct and --ref")
        ct, r = read_letters(a.ct), read_letters(a.ref)
        need(len(r) <= len(ct), "the reference is longer than the ciphertext")
        ref, mode = dict(enumerate(r)), "reference"
    summary = {"mode": mode, **verify(a.module, ct, ref, seal=a.seal)}
    text = json.dumps(summary, indent=1, sort_keys=True) + "\n"
    if a.out:
        a.out.write_text(text)
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
