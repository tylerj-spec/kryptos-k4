#!/usr/bin/env python3
"""P32 grammar tests: real-construction anchors (K1-K3), exhaustive toy checks, random round trips.

No K4 input. Run: python3 -I audit/p32/test_p32.py
"""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import grammar as g  # noqa: E402

PT = (ROOT / "k4kit/data/k1k3_plaintext.txt").read_text().strip()
CT = (ROOT / "archive/2026-10-27_solver_and_carter_excerpts/source_excerpts/cia_k1k3_cipher_drop_q.txt").read_text().strip()
I2, I3 = PT.index("ITWASTOTALLY"), PT.index("SLOWLYDESPARATLY")
K1P, K2P, K3P = PT[:I2], PT[I2:I3], PT[I3:I3 + 336]
K1C, K2C, K3C = CT[:I2], CT[I2:-336], CT[-336:]
FAILS = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        FAILS.append(name)


def anchors():
    ka = g.keyed_alphabet("KRYPTOS")
    check("KRYPTOS prefix alphabet", ka == "KRYPTOSABCDEFGHIJLMNQUVWXZ")
    check("ACA columnar KRYPTOS alphabet (r38)", g.keyed_alphabet("KRYPTOS", "aca_columnar") == "KAHUOFNPDLXRBIVSGQTEMZYCJW")
    check("ACA columnar ENIGMA alphabet (ACA source example)", g.keyed_alphabet("ENIGMA", "aca_columnar") == "AJRXEBKSYGFPVIDOUMHQWNCLTZ")
    k1 = g.Workflow("K1", [g.Tableau(g.Periodic("PALIMPSEST"))])
    c1, t1 = k1.encrypt(K1P)
    check("anchor K1 reproduced by grammar", c1 == K1C and k1.decrypt(c1, t1) == K1P)
    # K1 with the reported key slip and the intended spelling gives the same carving.
    intended = K1P.replace("IQLUSION", "ILLUSION")
    k1s = g.Workflow("K1-slip", [g.Tableau(g.Periodic("PALIMPSEST"), slips={56: "C"})])
    check("anchor K1 = ILLUSION with key slip C at index 56", k1s.encrypt(intended)[0] == K1C)
    x = K2P.rindex("XLAYERTWO")
    k2 = g.Workflow("K2", [g.Tableau(g.Periodic("ABSCISSA")), g.Omit(x)])
    c2, t2 = k2.encrypt(K2P)
    check("anchor K2 reproduced (tableau + carving omission of S)", c2 == K2C and t2[1]["letter"] == "S")
    check("anchor K2 inverse restores plaintext from witness", k2.decrypt(c2, t2) == K2P)
    k3 = g.Workflow("K3", [g.SheetTurns((42, 14), clockwise=True)])
    c3, t3 = k3.encrypt(K3P)
    check("anchor K3 reproduced (rows of 42, turn, rows of 14, turn)", c3 == K3C and k3.decrypt(c3, t3) == K3P)
    # R72: two clockwise turns of complete sheets multiply 1-based positions mod n+1.
    perm = g.sheet_turn_perm(336, 42)
    perm = [perm[p] for p in g.sheet_turn_perm(336, 14)]   # out[j] = in[perm[j]]
    fwd = all((perm[j] + 1) * 251 % 337 == j + 1 for j in range(336))
    rev = all((j + 1) * 251 % 337 == perm[j] + 1 for j in range(336))
    check("K3 double turn is multiplication by 251 mod 337 (R72), one direction", fwd != rev and (fwd or rev))
    print("     direction: ciphertext position = 251 x plaintext position (mod 337)" if fwd
          else "     direction: plaintext position = 251 x ciphertext position (mod 337)")


def exhaustive_toys():
    rng = random.Random(3201)
    ok = True
    for mode in ("VIG", "VARB", "BEAU"):
        for _ in range(20):
            pa, ca, kn = ("".join(rng.sample(g.AZ, 26)) for _ in range(3))
            t = g.Tableau(g.Periodic("A"), pa, ca, kn, mode)
            for k in g.AZ:
                img = [t.enc1(p, k) for p in g.AZ]
                ok &= sorted(img) == list(g.AZ)
                ok &= all(t.dec1(t.enc1(p, k), k) == p for p in g.AZ)
    check("tableau enc1 is a bijection with inverse dec1 (3 modes x 20 alphabet triples x 26 keys)", ok)
    ok = True
    for n in range(2, 121):
        for w in range(1, n + 1):
            if n % w == 0:
                for cw in (True, False):
                    p = g.sheet_turn_perm(n, w, cw)
                    ok &= sorted(p) == list(range(n))
    check("every quarter turn of every complete sheet up to 120 cells is a permutation", ok)
    # Self-encipherment is possible on a keyed tableau (K4 property is not used; this is generic).
    t = g.Tableau(g.Periodic("K"))
    check("KRYPTOS tableau VIG with key K (index 0) is the identity", all(t.enc1(p, "K") == p for p in g.AZ))


def random_round_trips(n_cases=3000):
    rng = random.Random(3202)
    words = ["KRYPTOS", "PALIMPSEST", "ABSCISSA", "SHADOW", "LUCID", "MEMORY", "QUARTZ", "LODESTONE"]
    ok = True
    for _ in range(n_cases):
        n = rng.choice([97, 98, 96, 63, 120])
        pt = "".join(rng.choice(g.AZ) for _ in range(n))
        stages = []
        if rng.random() < 0.3:
            stages.append(g.Respell({rng.randrange(n): rng.choice(g.AZ)}))
        if rng.random() < 0.4:
            m = n + rng.randrange(3)          # padded sheet size, at most two filler cells
            divs = [w for w in range(2, m) if m % w == 0] or [m]
            w1, w2 = rng.choice(divs), rng.choice(divs)
            # the stage pads to the smallest size divisible by both widths; keep it <= n + 2
            if next(k for k in range(n, n + 10**6) if k % w1 == 0 and k % w2 == 0) > n + 2:
                w1 = w2
            stages.append(g.SheetTurns((w1, w2), clockwise=rng.random() < 0.5, pad_at=rng.choice(["end", "start"])))
        kind = rng.choice(["per", "run", "auto_p", "auto_c", "pad", "route"])
        word = rng.choice(words)
        if kind == "per":
            sch = g.Periodic(word, rng.randrange(len(word)))
        elif kind == "run":
            sch = g.Running("".join(rng.choice(g.AZ) for _ in range(300)), rng.randrange(50))
        elif kind == "auto_p":
            sch = g.Autokey(word, "pt")
        elif kind == "auto_c":
            sch = g.Autokey(word, "ct")
        elif kind == "pad":
            sch = g.Explicit("".join(rng.choice(g.AZ) for _ in range(200)))
        else:
            sch = g.Routed(word, tuple(rng.randrange(1000) for _ in range(200)))
        pa = g.keyed_alphabet(rng.choice(words), rng.choice(["prefix", "aca_columnar"]))
        ca = g.keyed_alphabet(rng.choice(words))
        slips = {rng.randrange(n): rng.choice(g.AZ)} if rng.random() < 0.3 else None
        stages.append(g.Tableau(sch, pa, ca, None, rng.choice(["VIG", "VARB", "BEAU"]), slips))
        if rng.random() < 0.3:
            stages.append(g.Omit(rng.randrange(n - 1)))
        wf = g.Workflow("rand", stages)
        ct, trail = wf.encrypt(pt)
        ok &= wf.decrypt(ct, trail) == pt
        if not ok:
            print("     failing workflow:", [type(s).__name__ for s in stages], kind)
            break
    check(f"{n_cases} random workflows round-trip exactly (incl. slips, padding, omissions, autokey)", ok)


def irregular_turns():
    """P33 addition: the short-last-row sheet turn is a permutation for every length and width, equals the
    complete-sheet turn when the sheet is complete, reproduces K3, and round-trips on 97 letters."""
    ok = all(sorted(g.irregular_turn_perm(n, w, cw)) == list(range(n))
             for n in range(1, 131) for w in range(1, n + 1) for cw in (True, False))
    check("irregular quarter turn is a permutation for n <= 130, every width, both directions", ok)
    ok = all(g.irregular_turn_perm(n, w, cw) == g.sheet_turn_perm(n, w, cw)
             for n in range(1, 131) for w in range(1, n + 1) if n % w == 0 for cw in (True, False))
    check("irregular quarter turn = complete-sheet turn on every complete sheet (n <= 130)", ok)
    ct, _ = g.Workflow("K3i", [g.IrregularSheetTurns((42, 14))]).encrypt(K3P)
    check("IrregularSheetTurns((42, 14)) reproduces carved K3 (complete sheet case)", ct == K3C)
    rng = random.Random(3203)
    ok = True
    for _ in range(2000):
        pt = "".join(rng.choice(g.AZ) for _ in range(97))
        wf = g.Workflow("i", [g.IrregularSheetTurns((rng.randrange(2, 49), rng.randrange(2, 49)), rng.random() < 0.5)])
        ct, trail = wf.encrypt(pt)
        ok &= wf.decrypt(ct, trail) == pt and sorted(ct) == sorted(pt)
    check("2,000 random two-turn irregular sheets on 97 letters round-trip", ok)


def main():
    anchors()
    exhaustive_toys()
    random_round_trips()
    irregular_turns()
    print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
