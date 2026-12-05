#!/usr/bin/env python3
"""R130 audit (written after the gate's NO-GO): replay the gate's random stream (seed 1300901) through G2-G4 with the
committed gate functions, and print every corrupted plant that the registered criterion counts as missed, with what
both implementations report for it. Synthetic only: reads no K4 file and no published letter.
Usage: python3 -I r130/audit/replay_miss130.py"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import gate130 as G  # noqa: E402
import m94_130 as M  # noqa: E402
import ref130 as R  # noqa: E402


def main():
    disks = M.load_disks()
    rng = random.Random(G.SEED)
    misses = []

    def block(n_by_shift, corrupted, label):
        for s, n in n_by_shift:
            for _ in range(n):
                pt, ct, gs, cribs = G.plant(rng, disks, s)
                j = None
                if corrupted:
                    ct, j = G.corrupt(rng, ct)
                P = M.Problem(ct, cribs, disks, 25, s)
                a = G.canon_primary(*P.survivors(want_drop=corrupted))
                tru, trd = G.true_vectors(P, gs, j)
                if tru in a[0] or (corrupted and trd in a[1]):
                    continue
                gv = tuple(gs[l] for l in P.lines)
                lj = P.cons[j][3] if j is not None else None
                misses.append({
                    "block": label, "s": s, "corrupted_letter_index": j,
                    "corrupted_position": P.cons[j][1] if j is not None else None, "its_line": lj,
                    "published_letters_per_line": {str(l): sum(1 for c in P.cons if c[3] == l) for l in P.lines},
                    "true_vector": [list(x) for x in tru],
                    "registered_drop_pair": [trd[0], [list(x) for x in trd[1]]] if trd else None,
                    "exact_survivors": [[list(x) for x in v] for v in a[0]],
                    "drop_pairs": [[d[0], [list(x) for x in d[1]]] for d in a[1]],
                    "reference_agrees": a == G.canon_ref(*R.survivors(ct, cribs, disks, 25, s)),
                    "true_vector_perfect_with_letter_dropped": P.perfect(P.allowed(gv, drop=j)),
                    "exact_survivor_matches_truth_off_its_line": any(
                        all(dict(v)[l] == gs[l] for l in P.lines if l != lj) for v in a[0])})

    block([(0, 300)], False, "G2")
    block([(s, 10) for s in range(1, 25)], False, "G3")
    block([(0, 300)], True, "G4_A")
    block([(s, 10) for s in range(1, 25)], True, "G4_B")
    print(json.dumps(misses, indent=1))
    return misses


if __name__ == "__main__":
    main()
