#!/usr/bin/env python3
"""R130 reference implementation, written separately from m94_130.py and sharing no code with it.

Algorithm (disk-first; the primary is offset-first with bipartite matching): walk the constrained slots line by line;
at each slot try every unused disk; a line's row offset is not chosen in advance but found by trying all 26 rows on the
first disk placed in that line (str.index and modular reading of the disk, no precomputed tables), and every later
slot must agree with it. Every complete assignment of distinct disks records its offset vector; once a vector is
known to survive, branches that have fixed the same vector are cut. DROP repeats the search with each published letter
removed in turn; a line left with no published letter has no offset (None). A DROP pair is kept only if no exact
survivor agrees with it on the lines it constrains."""


def _enc(disk, p, g):
    return disk[(disk.index(p) + g) % 26]


def _search(items, disks):
    """items: list of (slot, line, p, c). Returns the set of surviving offset vectors (tuples of (line, g))."""
    by_slot = {}
    for k, l, p, c in items:
        by_slot.setdefault(k, []).append((l, p, c))
    lines = sorted({l for _, l, _, _ in items})
    first_line = {k: min(l for l, _, _ in cons) for k, cons in by_slot.items()}
    order = sorted(by_slot, key=lambda k: (first_line[k], k))
    found = set()
    used = [False] * len(disks)
    g = {}

    def dfs(n):
        if len(g) == len(lines):
            key = tuple(sorted(g.items()))
            if key in found:
                return
            if n == len(order):
                found.add(key)
                return
        elif n == len(order):
            return
        k = order[n]
        for d, disk in enumerate(disks):
            if used[d]:
                continue
            newly, ok = [], True
            for l, p, c in by_slot[k]:
                if l in g:
                    if _enc(disk, p, g[l]) != c:
                        ok = False
                        break
                else:
                    hit = [x for x in range(26) if _enc(disk, p, x) == c]
                    if len(hit) != 1:
                        ok = False
                        break
                    g[l] = hit[0]
                    newly.append(l)
            if ok:
                used[d] = True
                dfs(n + 1)
                used[d] = False
            for l in newly:
                del g[l]

    dfs(0)
    return found


def survivors(ct, cribs, disks, L=25, s=0, want_drop=True):
    """Returns (exact, drop): exact = sorted list of offset vectors (tuples of (line, g)); drop = sorted list of
    (crib index j, offset vector with None for a freed line)."""
    items = [(j, (i + s) % L, (i + s) // L, cribs[i], ct[i]) for j, i in enumerate(sorted(cribs))]
    all_lines = sorted({it[2] for it in items})
    exact = _search([(k, l, p, c) for _, k, l, p, c in items], disks)
    drop = set()
    if want_drop:
        for j in range(len(items)):
            rest = [(k, l, p, c) for jj, k, l, p, c in items if jj != j]
            for vec in _search(rest, disks):
                gd = dict(vec)
                if any(all(dict(e)[l] == v for l, v in gd.items()) for e in exact):
                    continue
                drop.add((j, tuple((l, gd.get(l)) for l in all_lines)))
    key = lambda x: (x[0], [(a, -1 if b is None else b) for a, b in x[1]])
    return sorted(exact), sorted(drop, key=key)
