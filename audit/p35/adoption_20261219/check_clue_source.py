#!/usr/bin/env python3
"""F3 check (Claude's scoped adoption review): prove that the recommended `clue_reference` loads through the unchanged
production loader `postfreeze.load_published_positions` and equals both existing canonical definitions of K4's 24
published letters. Reads only those public published-letter definitions; no K4 ciphertext, candidate or model.
It is NOT part of the artificial-only QA suites and must never be mounted in a solver phase.

  python3 -I audit/p35/adoption_20261219/check_clue_source.py COMMIT OUT.json
"""
import ast
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import postfreeze as F  # noqa: E402

P = F.P
RECOMMENDED = {"path": "r42/sealed/reveal.py", "format": "python_literal_positions", "symbol": "CLUES", "index_base": 0}


class LocalReader:
    def __init__(self, main):
        self.main = main

    def read_at(self, commit, path):
        return subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{path}"], capture_output=True, check=True).stdout

    def ancestor(self, older, newer):
        r = subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", older, newer])
        if r.returncode != 0:
            raise ValueError("not an ancestor")


def expanded(path, symbol):
    """Evaluate the two non-literal canonical definitions in an empty namespace (only `enumerate`/`dict` needed)."""
    tree = ast.parse((ROOT / path).read_text())
    ns = {"__builtins__": {"enumerate": enumerate, "dict": dict}}
    for node in tree.body:
        targets = [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)]
        call_on = (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and
                   isinstance(node.value.func, ast.Attribute) and isinstance(node.value.func.value, ast.Name) and
                   node.value.func.value.id == symbol)
        if symbol in targets or call_on:
            exec(compile(ast.Module([node], []), path, "exec"), ns)
    return sorted(ns[symbol].items())


def main():
    commit, out = sys.argv[1], Path(sys.argv[2])
    reader = LocalReader(commit)
    raw = reader.read_at(commit, RECOMMENDED["path"])
    metadata = {**RECOMMENDED, "commit": commit, "sha256": P.digest(raw)}
    loaded = F.load_published_positions(reader, metadata)
    strictblind = expanded("strictblind/sealed/common.py", "CLUES")
    r53 = expanded("r53/sealed/evaluate.py", "CONFIRMED")
    doc = {"schema": "p35-f3-clue-source-check-v1", "recommended_clue_reference": metadata,
           "loads_through_production_loader": True, "positions": len(loaded),
           "equals_strictblind_common_CLUES": loaded == strictblind, "equals_r53_evaluate_CONFIRMED": loaded == r53,
           "note": "0-based positions 21-33 and 63-73; values not reproduced here"}
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: doc[k] for k in ("positions", "equals_strictblind_common_CLUES", "equals_r53_evaluate_CONFIRMED")}))
    return 0 if len(loaded) == 24 and loaded == strictblind == r53 else 1


if __name__ == "__main__":
    sys.exit(main())
