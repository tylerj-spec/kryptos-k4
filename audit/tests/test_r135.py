"""R135: the C kernel and the numpy reference agree on a small synthetic corpus in both modes, find planted EXACT and
DROP settings, honour the document-part selector, and reproduce K1 (PALIMPSEST on the KRYPTOS tableau) with one free
alphabet. Synthetic only; reads no K4 file and no published letter."""
import random
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "r135"))
import ref135 as R  # noqa: E402
import scan135 as K  # noqa: E402

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
POS = list(range(21, 34)) + list(range(63, 74))
K1_CT = "EMUFPHZLRFAXYUSDJKZLDKRNSHGNFIVJYQTQUXQBQVYUVLLTREVJYQTMKYRDMFD"
K1_PT = "BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCEOFIQLUSION"


def write_corpus(path, texts):
    b = b"R135CORP" + struct.pack("<q", len(texts)) + b"".join(struct.pack("<q", len(t)) for t in texts)
    path.write_bytes(b + "".join(texts).encode())
    return [len(t) for t in texts], "".join(texts).encode()


def enc(mode, op, alph, free, num, pt, key):
    P, C = (free, alph) if mode == "PA" else (alph, free)
    out = []
    for p, kl in zip(pt, key):
        x, k = P.index(p), num.index(kl)
        out.append(C[{"VIG": x + k, "VARB": x - k, "BEAU": k - x}[op] % 26])
    return "".join(out)


@unittest.skipUnless(shutil.which("gcc"), "gcc not available")
class R135KernelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.binary, _ = K.build(cls.dir)
        rng = random.Random(135)
        cls.texts = ["".join(rng.choice(AZ) for _ in range(n)) for n in (97, 260, 1500, 3000, 50)]
        cls.texts.append(("PALIMPSEST" * 10)[:97])
        cls.corpus = cls.dir / "c.bin"
        cls.lens, cls.text = write_corpus(cls.corpus, cls.texts)
        cls.rng = rng

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def plant(self, mode, op, aname, numname, doc, direction, off, drop=None):
        rng = self.rng
        alph = R.ALPHS[R.ALNAMES.index(aname)]
        free = "".join(rng.sample(AZ, 26))
        pt = "".join(rng.choice(AZ) for _ in range(97))
        t = self.texts[doc] if direction == "fwd" else self.texts[doc][::-1]
        ct = enc(mode, op, alph, free, R.NUMBERINGS[numname], pt, t[off:off + 97])
        want = "".join(pt[i] if i in POS else "?" for i in range(97))
        if drop is not None:
            i = POS[drop]
            if mode == "PA":
                want = want[:i] + ("A" if want[i] != "A" else "B") + want[i + 1:]
            else:
                ct = ct[:i] + ("A" if ct[i] != "A" else "B") + ct[i + 1:]
        return ct, want

    def compare(self, mode, ct, want):
        k = K.scan(self.binary, mode, ct, want, self.corpus, nparts=3)
        r = R.scan(mode, ct, want, self.lens, self.text, workers=1)
        self.assertEqual(K.agree(k, r), [])
        self.assertGreater(k["selfchecks"], 0)
        self.assertEqual(k["settings"], sum(max(0, n - 96) for n in self.lens) * 56)
        return k

    def test_random_inputs_agree(self):
        for mode in ("PA", "CA"):
            ct = "".join(self.rng.choice(AZ) for _ in range(97))
            want = "".join(self.rng.choice(AZ) if i in POS else "?" for i in range(97))
            self.compare(mode, ct, want)

    def test_plants_found(self):
        cases = [("PA", "VIG", "KRY", "KRY", 2, "fwd", 17, None, "VIG|BEAU"),
                 ("PA", "BEAU", "ACAPAL", "AZ", 3, "rev", 2903, None, "VIG|BEAU"),
                 ("PA", "VARB", "AZ", "AZ", 1, "rev", 0, 5, "VARB"),
                 ("CA", "VIG", "PALP", "AZ", 3, "fwd", 1000, None, "VIG"),
                 ("CA", "VARB", "ABSP", "KRY", 0, "fwd", 0, None, "BEAU|VARB"),
                 ("CA", "BEAU", "ACAKRY", "KRY", 2, "rev", 400, 20, "BEAU|VARB")]
        for mode, op, aname, numname, doc, direction, off, drop, opclass in cases:
            ct, want = self.plant(mode, op, aname, numname, doc, direction, off, drop)
            k = self.compare(mode, ct, want)
            mine = [h for h in k["hits"] if h[1:7] == (str(doc), direction, numname, aname, opclass, str(off))]
            self.assertEqual(len(mine), 1, (mode, op, aname))
            if drop is None:
                self.assertEqual(mine[0][0], "EXACT")
            else:
                self.assertIn(mine[0][0], ("EXACT", "DROP"))
                if mine[0][0] == "DROP":
                    self.assertIn(str(drop), mine[0][9].split(","))

    def test_part_selector(self):
        ct = "".join(self.rng.choice(AZ) for _ in range(97))
        want = "".join(self.rng.choice(AZ) if i in POS else "?" for i in range(97))
        whole = K.run_part(self.binary, "PA", ct, want, self.corpus, 0, 1)
        parts = [K.run_part(self.binary, "PA", ct, want, self.corpus, p, 4) for p in range(4)]
        self.assertEqual(sum(p["docs_scanned"] for p in parts), len(self.texts))
        self.assertEqual(K.agree(whole, K.merge(parts)), [])
        one = K.run_part(self.binary, "PA", ct, want, self.corpus, 3, len(self.texts))
        self.assertEqual(one["docs_scanned"], 1)
        self.assertEqual(one["settings"], (3000 - 96) * 56)

    def test_k1(self):
        ct = K1_CT + "A" * 34
        want = K1_PT + "?" * 34
        doc = str(len(self.texts) - 1)
        exp = {"PA": ("EXACT", doc, "fwd", "KRY", "KRY", "VIG|BEAU", "0", "0", "0", ""),
               "CA": ("EXACT", doc, "fwd", "KRY", "KRY", "VIG", "0", "0", "0", "")}
        for mode in ("PA", "CA"):
            k = self.compare(mode, ct, want)
            self.assertIn(exp[mode], k["hits"])
            self.assertEqual(k["checked_positions"], 63)


if __name__ == "__main__":
    unittest.main()
