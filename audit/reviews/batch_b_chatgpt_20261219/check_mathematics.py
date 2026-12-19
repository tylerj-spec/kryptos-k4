#!/usr/bin/env python3
"""Independent synthetic specification checks of R102/R104/R105. No K4 or text corpus reads."""
import os

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import argparse
import ast
import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path

import numpy as np

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SIGNS = tuple(itertools.product((-1, 1), repeat=2))


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def encrypt(pt, A, B, mode, lag, s1, s2, constant, primer):
    a, b = ({ch: i for i, ch in enumerate(alpha)} for alpha in (A, B))
    f = a if mode == "A" else b if mode == "B" else {ch: i for i, ch in enumerate(AZ)}
    return "".join(B[(s1 * a[p] + (primer[i] if i < lag else s2 * f[pt[i - lag]] + constant)) % 26]
                   for i, p in enumerate(pt))


def brute_two_letters(ct, pt, lag, s1, s2, mode):
    # Independent exhaustive witness search. Shift each free alphabet so rank(A)=0;
    # constant absorbs both shifts for every F mode. Two distinct visible letters
    # then require rank(B) in 1..25 in each independent alphabet.
    for ar in range(1, 26):
        a = {"A": 0, "B": ar}
        for br in range(1, 26):
            b = {"A": 0, "B": br}
            f = a if mode == "A" else b if mode == "B" else {"A": 0, "B": 1}
            values = {(b[ct[i]] - s1 * a[pt[i]] - s2 * f[pt[i - lag]]) % 26
                      for i in range(lag, len(ct))}
            if len(values) == 1:
                return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    rng = random.Random(202612190102)
    s102 = module(root / "r102/s3b102.py", "r102_reference")
    source = root / "r105/solve105.py"
    # Extract unchanged algebra functions by AST so no corpus or score table is
    # loaded. This tests original function bodies; it does not patch the solver.
    names = {"chain_ranks", "apply_offsets", "subchains", "sumsq_grid", "gauge_truth"}
    tree = ast.parse(source.read_text())
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert len(functions) == len(names)
    namespace = {"np": np}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), "exec"), namespace)
    report = {"schema": "batch-b-independent-mathematics-v1", "seed": 202612190102,
              "scope": "Synthetic equations and exact finite checks; not a solver-recovery or K4 result"}
    start = time.process_time()

    # Independently evaluate every numeric equation against the cipher definition.
    equations = cases = nonunit_coefficients = 0
    for mode, signs, lag in itertools.product(("A", "B", "AZ"), SIGNS, (1, 2, 5, 13)):
        s1, s2 = signs
        A, B = "".join(rng.sample(AZ, 26)), "".join(rng.sample(AZ, 26))
        pt = "".join(rng.choice("AABBCD") for _ in range(97))
        ct = "".join(rng.choice("AABBCD") for _ in range(97))
        hypothesis = [p if rng.random() > 0.2 else None for p in pt]
        constant = rng.randrange(26)
        assignment = [A.index(ch) for ch in AZ] + [B.index(ch) for ch in AZ] + [constant, 1]
        rows = s102.rows(ct, hypothesis, lag, s1, s2, mode)
        positions = [i for i in range(lag, 97) if hypothesis[i] is not None and hypothesis[i - lag] is not None]
        assert len(rows) == len(positions)
        f = A if mode == "A" else B if mode == "B" else AZ
        for row, i in zip(rows, positions):
            expected = (B.index(ct[i]) - s1 * A.index(pt[i]) - s2 * f.index(pt[i - lag]) - constant) % 26
            actual = sum(coefficient * value for coefficient, value in zip(row, assignment)) % 26
            assert actual == expected
            equations += 1
            nonunit_coefficients += sum(v % 26 in (2, 24) for v in row[:53])
        cases += 1
    report["equation_builder"] = {"cases": cases, "equations": equations, "mismatches": 0,
                                  "nonunit_plus_or_minus_two_coefficients": nonunit_coefficients}

    # Primary CRT solver versus complete search over a separate finite subproblem.
    decisions = consistent = 0
    for mode, signs, trial in itertools.product(("A", "B", "AZ"), SIGNS, range(5)):
        lag = trial % 3 + 1
        ct = "".join(rng.choice("AB") for _ in range(7))
        pt = "".join(rng.choice("AB") for _ in range(7))
        expected = brute_two_letters(ct, pt, lag, *signs, mode)
        status, dimension, witness = s102.solve(ct, list(pt), lag, *signs, mode)
        assert status in ("CONSISTENT", "INCONSISTENT"), (status, dimension)
        assert (status == "CONSISTENT") == expected
        if witness:
            A, B, constant = witness
            primer = [(B.index(ct[i]) - signs[0] * A.index(pt[i])) % 26 for i in range(lag)]
            assert encrypt(pt, A, B, mode, lag, *signs, constant, primer) == ct
        decisions += 1
        consistent += expected
    report["crt_vs_independent_complete_search"] = {"cases": decisions, "consistent": consistent,
                                                     "disagreements": 0, "witness_failures": 0}

    # Gaussian elimination tested against brute enumeration of all vectors.
    systems = assignments = 0
    for prime in (2, 13):
        for trial in range(16):
            n = trial % 3 + 1
            matrix = [[rng.randrange(prime) for _ in range(n)] for _ in range(trial % 5)]
            rhs = [rng.randrange(prime) for _ in matrix]
            rows = [r + [0] * (53 - n) + [(-y) % prime] for r, y in zip(matrix, rhs)]
            brute = set()
            for vector in itertools.product(range(prime), repeat=n):
                assignments += 1
                if all(sum(a * b for a, b in zip(row, vector)) % prime == target for row, target in zip(matrix, rhs)):
                    brute.add(vector)
            affine = s102.affine_space(rows, list(range(n)), prime)
            if affine is None:
                found = set()
            else:
                part, basis = affine
                found = {tuple(int(v) for v in ((part + (np.array(coef) @ basis if len(basis) else 0)) % prime))
                         for coef in itertools.product(range(prime), repeat=len(basis))}
            assert found == brute
            systems += 1
    report["affine_spaces_vs_brute"] = {"systems": systems, "assignments": assignments, "mismatches": 0}

    # Gauge/reduction and sign reflection, covering the cross-product rather than
    # coupling lag and sign by the same loop index as the legacy gate did.
    plants = positions = 0
    for lag, signs, trial in itertools.product(tuple(range(1, 9)) + (96,), SIGNS, range(2)):
        s1, s2 = signs
        sigma = -s1 * s2
        A, B = "".join(rng.sample(AZ, 26)), "".join(rng.sample(AZ, 26))
        pt = "".join(rng.choice(AZ) for _ in range(97))
        constant = rng.randrange(26)
        primer = [rng.randrange(26) for _ in range(lag)]
        ct = encrypt(pt, A, B, "A", lag, s1, s2, constant, primer)
        z = namespace["gauge_truth"](A, constant, s1, s2, lag, pt)
        origin = A.index(pt[0])
        assert z[0] == (constant + (s1 + s2) * origin) % 26
        y = np.array([B.index(ch) for ch in ct])
        x0 = namespace["chain_ranks"](y, lag, s1, s2, z[0], [0] * lag)
        ranks = namespace["apply_offsets"](x0, lag, sigma, (0,) + z[1:])
        assert list(ranks) == [(A.index(ch) - origin) % 26 for ch in pt]
        shifted = "".join(A[(v + origin) % 26] for v in range(26))
        adjusted_primer = [(v + s1 * origin) % 26 for v in primer]
        assert encrypt(pt, shifted, B, "A", lag, s1, s2, z[0], adjusted_primer) == ct
        reflected = "".join(A[-v % 26] for v in range(26))
        assert encrypt(pt, reflected, B, "A", lag, -s1, -s2, constant, primer) == ct
        plants += 1
        positions += 97
    report["gauge_reduction_full_reflection"] = {"plants": plants, "positions": positions,
                                                "full_primer_witnesses": plants, "failures": 0}

    # The correlation table is checked against direct histograms of independently
    # shifted sequences, exhaustively for small lags and at fixed random points at
    # lags 4 and 5. Nothing assumes a planted plaintext has an English histogram.
    tables = points = 0
    for lag, sigma, length in itertools.product(range(1, 6), (-1, 1), (13, 26, 97)):
        x0 = np.array([rng.randrange(26) for _ in range(length)])
        grid = namespace["sumsq_grid"](x0, lag, sigma)
        if lag <= 3:
            offsets = list(itertools.product(range(26), repeat=lag - 1))
        else:
            offsets = [(0,) * (lag - 1), (25,) * (lag - 1)]
            offsets += [tuple(rng.randrange(26) for _ in range(lag - 1)) for _ in range(100)]
        for tail in offsets:
            offset = (0,) + tail
            shifted = [(int(v) + (1 if sigma == 1 or (i // lag) % 2 == 0 else -1) * offset[i % lag]) % 26
                       for i, v in enumerate(x0)]
            counts = [shifted.count(v) for v in range(26)]
            expected = sum(v * v for v in counts)
            assert float(grid[tail]) == expected
            points += 1
        tables += 1
    report["stage1_direct_histogram"] = {"tables": tables, "grid_points": points, "mismatches": 0}
    report["source_sha256"] = {p: hashlib.sha256((root / p).read_bytes()).hexdigest()
                               for p in ("r102/s3b102.py", "r105/solve105.py")}
    report["cpu_seconds"] = time.process_time() - start
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
