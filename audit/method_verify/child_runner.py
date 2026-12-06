#!/usr/bin/env python3
"""Child process of verify_method.py (audit/method_verify/PROTOCOL.md section 2). Loads one method module with a reduced
set of built-ins and a guarded import, runs it on the job read from stdin, and writes one JSON object to stdout.

It never prints a text other than through that JSON, which only the parent reads. On any exception it reports the
exception's type name (built-in types only), never its message.

Usage (by verify_method.py only): python3 -I child_runner.py MODULE.py < JOB.json"""
import builtins
import importlib.util
import json
import sys

ALLOWED_IMPORTS = frozenset({"math", "itertools", "string", "functools", "collections", "operator"})
SAFE_BUILTINS = (
    "abs", "all", "any", "bool", "bytes", "chr", "dict", "divmod", "enumerate", "filter", "float", "frozenset",
    "hash", "int", "isinstance", "iter", "len", "list", "map", "max", "min", "next", "ord", "pow", "range",
    "reversed", "round", "set", "slice", "sorted", "str", "sum", "tuple", "zip",
    "ArithmeticError", "AssertionError", "Exception", "IndexError", "KeyError", "LookupError",
    "NotImplementedError", "RuntimeError", "StopIteration", "TypeError", "ValueError", "ZeroDivisionError",
    "__build_class__")


def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
    if level != 0 or name.split(".")[0] not in ALLOWED_IMPORTS:
        raise ImportError("import outside the allowed list")
    return builtins.__import__(name, globals, locals, fromlist, level)


def error_name(exc):
    name = type(exc).__name__
    return name if getattr(builtins, name, None) is type(exc) else "custom exception"


def is_text(x):
    return type(x) is str


def run(path, job):
    safe = {n: getattr(builtins, n) for n in SAFE_BUILTINS}
    safe["__import__"] = guarded_import
    spec = importlib.util.spec_from_file_location("claimed_method", path)
    mod = importlib.util.module_from_spec(spec)
    mod.__dict__["__builtins__"] = safe
    spec.loader.exec_module(mod)
    ct = job["ct"]
    pt = mod.decrypt(ct)
    re_ = mod.encrypt(pt) if is_text(pt) else None
    fwd = bwd = 0
    for x in job["randoms"]:
        y = mod.encrypt(x)
        back = mod.decrypt(y) if is_text(y) else None
        fwd += is_text(back) and back == x
        z = mod.decrypt(x)
        forth = mod.encrypt(z) if is_text(z) else None
        bwd += is_text(forth) and forth == x
    return {"error": None, "pt": pt if is_text(pt) else None, "re": re_ if is_text(re_) else None,
            "gen_fwd": int(fwd), "gen_bwd": int(bwd)}


def main():
    job = json.loads(sys.stdin.read())
    try:
        out = run(sys.argv[1], job)
    except BaseException as exc:  # noqa: BLE001 - every failure is reported by type only
        out = {"error": error_name(exc)}
    sys.stdout.write(json.dumps(out))


if __name__ == "__main__":
    main()
