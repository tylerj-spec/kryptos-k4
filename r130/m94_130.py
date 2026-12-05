#!/usr/bin/env python3
"""R130 primary implementation: the M-94 cylinder (US Army, 25 pinned disks) and an exact crib checker.

Device (FM 24-5, 1939, paras 53-54; Basic Field Manual Vol. IV, 1931, paras 210-211):
  sigma[k] = the disk in slot k (k = 0..L-1, distinct disks); the message is cut into lines of L letters from global
  index 0; line l is enciphered at row offset g_l (mod 26): c = D[(pos_D(p) + g_l) % 26], D = disk in that slot.
  A start shift s puts message position i at global index i + s (slot (i+s) % L, line (i+s) // L).

Checker: for every vector of offsets g over the lines that hold published letters, a slot k is compatible with disk d
iff every published letter at slot k satisfies delta_d(p, c) == g_line, delta_d(p, c) = pos_d(c) - pos_d(p) (mod 26).
The vector SURVIVES iff the constrained slots have a matching into distinct disks (augmenting paths on bitmasks).
DROP: a (letter, vector) pair survives with that one published letter removed; a line left with no published letter
has offset None; pairs that an exact survivor agrees with (on the lines the pair constrains) are not reported.
Survivors are returned with complete key material (Procedure Amendment 1): s, g per constrained line, the dropped
letter, and the matchings (all of them up to a cap, with the total count up to a cap)."""
import hashlib
from itertools import product
from pathlib import Path

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DISK_FILE = Path(__file__).resolve().parent / "data" / "M94_DISKS.txt"
MATCH_CAP = 50
COUNT_CAP = 10000


def load_disks(path=DISK_FILE):
    disks = []
    for n, line in enumerate(Path(path).read_text().splitlines(), 1):
        num, letter, alpha = line.split()
        assert int(num) == n and letter == AZ[n] and sorted(alpha) == list(AZ) and alpha[0] == "A", line
        disks.append(alpha)
    assert len(disks) == 25 and len(set(disks)) == 25
    return disks


def disk_sha(path=DISK_FILE):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def positions(disks):
    return [{ch: j for j, ch in enumerate(d)} for d in disks]


def encipher(pt, sigma, gs, disks, L=25, s=0):
    """sigma: disk index per slot (len L); gs: offset per line index (dict or list covering every line used)."""
    pos = positions(disks)
    out = []
    for i, p in enumerate(pt):
        gi = i + s
        d = sigma[gi % L]
        out.append(disks[d][(pos[d][p] + gs[gi // L]) % 26])
    return "".join(out)


def numerical_key(phrase, n=25):
    """FM 24-5 para 53b: repeat the phrase to n letters, number letters alphabetically, ties left to right."""
    s = (phrase * n)[:n]
    order = sorted(range(n), key=lambda i: (s[i], i))
    key = [0] * n
    for rank, i in enumerate(order):
        key[i] = rank + 1
    return key


class Problem:
    """One (ciphertext, published letters, L, s) instance, prepared for every offset vector."""

    def __init__(self, ct, cribs, disks, L=25, s=0):
        self.L, self.s, self.nd = L, s, len(disks)
        assert L <= self.nd
        pos = positions(disks)
        self.cons = []                                   # (crib index j, message position i, slot k, line l)
        for j, i in enumerate(sorted(cribs)):
            gi = i + s
            self.cons.append((j, i, gi % L, gi // L))
        self.lines = sorted({c[3] for c in self.cons})
        self.li = {l: n for n, l in enumerate(self.lines)}
        self.slots = sorted({c[2] for c in self.cons})
        # mask[j][g]: bitmask of disks d with delta_d(p_j, c_j) == g
        self.mask = []
        for j, i, k, l in self.cons:
            p, c = cribs[i], ct[i]
            m = [0] * 26
            for d in range(self.nd):
                m[(pos[d][c] - pos[d][p]) % 26] |= 1 << d
            self.mask.append(m)
        self.at_slot = {k: [c for c in self.cons if c[2] == k] for k in self.slots}

    def allowed(self, gv, drop=None):
        """Bitmask per constrained slot (None if the slot has no remaining constraint)."""
        out = {}
        for k in self.slots:
            m, any_c = (1 << self.nd) - 1, False
            for j, i, kk, l in self.at_slot[k]:
                if j == drop:
                    continue
                any_c = True
                m &= self.mask[j][gv[self.li[l]]]
            out[k] = m if any_c else None
        return out

    @staticmethod
    def _matching(sets):
        """Maximum bipartite matching size; sets: list of bitmasks (one per slot)."""
        match_of_disk = {}

        def aug(u, seen):
            m = sets[u]
            while m:
                b = m & -m
                m ^= b
                d = b.bit_length() - 1
                if d in seen:
                    continue
                seen.add(d)
                if d not in match_of_disk or aug(match_of_disk[d], seen):
                    match_of_disk[d] = u
                    return True
            return False

        size = 0
        for u in sorted(range(len(sets)), key=lambda u: bin(sets[u]).count("1")):
            if aug(u, set()):
                size += 1
        return size

    def perfect(self, al):
        sets = [m for m in al.values() if m is not None]
        if any(m == 0 for m in sets):
            return False
        return self._matching(sets) == len(sets)

    def enumerate_matchings(self, al, cap=MATCH_CAP, count_cap=COUNT_CAP):
        """All matchings of the constrained slots (as {slot: disk}), the first `cap` of them, and the count."""
        ks = sorted(k for k, m in al.items() if m is not None)
        ks.sort(key=lambda k: bin(al[k]).count("1"))
        found, count = [], 0

        def rec(n, used, cur):
            nonlocal count
            if count >= count_cap:
                return
            if n == len(ks):
                count += 1
                if len(found) < cap:
                    found.append(dict(sorted(cur.items())))
                return
            m = al[ks[n]] & ~used
            while m:
                b = m & -m
                m ^= b
                cur[ks[n]] = b.bit_length() - 1
                rec(n + 1, used | b, cur)
                del cur[ks[n]]

        rec(0, 0, {})
        return found, count

    def _vectors(self, want_drop):
        """Offset vectors that can still survive, by depth-first assignment line by line. After each line, the slots
        whose lines are all assigned are tested: a vector with an empty slot cannot survive exactly, and dropping one
        letter changes one slot only, so a vector with two empty slots cannot survive at DROP either."""
        nl = len(self.lines)
        closes = {n: [k for k in self.slots
                      if max(self.li[c[3]] for c in self.at_slot[k]) == n] for n in range(nl)}
        limit = 1 if want_drop else 0
        gv = [0] * nl

        def rec(n, empties):
            if n == nl:
                yield tuple(gv)
                return
            for g in range(26):
                gv[n] = g
                e = empties
                for k in closes[n]:
                    m = (1 << self.nd) - 1
                    for j, i, kk, l in self.at_slot[k]:
                        m &= self.mask[j][gv[self.li[l]]]
                    if m == 0:
                        e += 1
                        if e > limit:
                            break
                if e <= limit:
                    yield from rec(n + 1, e)

        yield from rec(0, 0)

    def survivors(self, want_drop=True, prune=True):
        """Exact survivors and DROP survivors over all offset vectors. Lines left with no constraint after a drop get
        g = None (one representative vector). Returns (exact, drop): lists of dicts with g and dropped index.
        prune=False walks the full product (used by the gate to check the pruning)."""
        nl = len(self.lines)
        per_line = {l: sum(1 for c in self.cons if c[3] == l) for l in self.lines}
        exact = []
        for gv in (self._vectors(False) if prune else product(range(26), repeat=nl)):
            al = self.allowed(gv)
            if all(m != 0 for m in al.values()) and self.perfect(al):
                exact.append({"g": dict(zip(self.lines, gv)), "drop": None})
        if not want_drop:
            return exact, []
        pairs = set()
        for gv in (self._vectors(True) if prune else product(range(26), repeat=nl)):
            al = self.allowed(gv)
            empty = [k for k, m in al.items() if m == 0]
            if len(empty) > 1:
                continue
            cand = [c for c in self.cons if c[2] == empty[0]] if empty else self.cons
            for j, i, k, l in cand:
                freed = per_line[l] == 1
                if freed and gv[self.li[l]] != 0:
                    continue                                 # a freed line's offset is irrelevant: one representative
                if self.perfect(self.allowed(gv, drop=j)):
                    pairs.add((j, tuple((ll, None if (freed and ll == l) else v) for ll, v in zip(self.lines, gv))))
        drop = []
        for j, vec in sorted(pairs, key=lambda x: (x[0], [(a, -1 if b is None else b) for a, b in x[1]])):
            if any(all(e["g"][l] == v for l, v in vec if v is not None) for e in exact):
                continue                                     # explained by an exact survivor
            drop.append({"g": dict(vec), "drop": j, "drop_position": self.cons[j][1]})
        return exact, drop

    def describe(self, surv, ct, disks):
        """Complete key material and the determined decryption for one survivor."""
        gv = tuple(0 if surv["g"][l] is None else surv["g"][l] for l in self.lines)
        al = self.allowed(gv, drop=surv["drop"])
        matchings, count = self.enumerate_matchings(al)
        pos = positions(disks)
        dec = []
        if matchings:
            m0 = matchings[0]
            for i, c in enumerate(ct):
                gi = i + self.s
                k, l = gi % self.L, gi // self.L
                if k in m0 and l in surv["g"] and surv["g"][l] is not None:
                    d = m0[k]
                    dec.append(disks[d][(pos[d][c] - surv["g"][l]) % 26])
                else:
                    dec.append("?")
        return {"s": self.s, "L": self.L, "g": {str(l): v for l, v in surv["g"].items()}, "drop": surv["drop"],
                "matching_count": count, "matching_count_capped": count >= COUNT_CAP,
                "matchings": [{str(k): d + 1 for k, d in m.items()} for m in matchings],
                "decryption_first_matching": "".join(dec)}
