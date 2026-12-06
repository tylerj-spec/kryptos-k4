"""Unit tests for the sealed method verifier (audit/method_verify/PROTOCOL.md). No test reads K4: the K4 path is
exercised on a synthetic 97-letter stand-in, and the K4 command line is tested only for refusals that come before any
K4 file is read."""
import json
import os
import random
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MV = ROOT / "audit" / "method_verify"
sys.path.insert(0, str(MV))

import verify_method as V  # noqa: E402

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
VIG = '''KEY = "SYNTHETIC"
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def decrypt(ct):
    return "".join(AZ[(AZ.index(c) - AZ.index(KEY[i % len(KEY)])) % 26] for i, c in enumerate(ct))


def encrypt(pt):
    return "".join(AZ[(AZ.index(p) + AZ.index(KEY[i % len(KEY)])) % 26] for i, p in enumerate(pt))
'''


def vig_enc(pt, key="SYNTHETIC"):
    return "".join(AZ[(AZ.index(p) + AZ.index(key[i % len(key)])) % 26] for i, p in enumerate(pt))


class StaticCheck(unittest.TestCase):
    def refused(self, body):
        ok, reasons, _ = V.static_check(body + "\ndef decrypt(ct):\n    return ct\n\ndef encrypt(pt):\n    return pt\n")
        self.assertFalse(ok, body)
        return reasons

    def test_blocked_constructs(self):
        for body in ("import os", "import os.path", "from os import path", "from . import x", "import sys",
                     "from math import *", "from functools import _lru_cache_wrapper", "x = open",
                     "x = ().__class__", "x = '{}'.format(1)", "x = getattr", "x = __builtins__",
                     "from operator import attrgetter", "import operator\nx = operator.attrgetter",
                     "x = type", "x = print", "x = eval", "class A:\n    def __eq__(self, o):\n        return True",
                     "import string\nx = string.Formatter"):
            self.refused(body)

    def test_reasons_never_quote_module_text(self):
        reasons = self.refused("import EASTNORTHEASTSECRET")
        self.assertNotIn("EASTNORTHEASTSECRET", " ".join(reasons))

    def test_missing_functions(self):
        ok, reasons, _ = V.static_check("def decrypt(ct):\n    return ct\n")
        self.assertFalse(ok)
        self.assertIn("no top-level encrypt()", reasons)

    def test_accepts_controls_and_counts_key_material(self):
        ok, reasons, km = V.static_check((MV / "controls" / "p1_k1_palimpsest.py").read_text())
        self.assertTrue(ok, reasons)
        self.assertEqual(km, 26 + 10 + 4)   # KRY, PALIMPSEST, and the digits of the two literals 26
        ok, _, km = V.static_check((MV / "controls" / "p3_k3_rotation.py").read_text())
        self.assertTrue(ok)
        self.assertEqual(km, 10)           # digits of 1, 0, 24, 0, 24, 8, 0, 8; no letters

    def test_docstrings_are_not_key_material(self):
        src = '"""' + "A" * 500 + '"""\n\ndef decrypt(ct):\n    """' + "B" * 500 + '"""\n    return ct\n\n' \
              "def encrypt(pt):\n    return pt\n"
        ok, _, km = V.static_check(src)
        self.assertTrue(ok)
        self.assertEqual(km, 0)


class SyntheticK4(unittest.TestCase):
    """The K4 path (97 letters, 24 reference positions) on a synthetic stand-in."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        rng = random.Random(1)
        self.pt = "".join(rng.choice(AZ) for _ in range(97))
        self.ct = vig_enc(self.pt)
        self.ref = {i: self.pt[i] for i in V.K4_POS}
        self.module = self.write("vig.py", VIG)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        p = self.dir / name
        p.write_text(text)
        return p

    def test_match(self):
        r = V.verify(self.module, self.ct, self.ref)
        self.assertEqual((r["verdict"], r["label"], r["agree"], r["n_ref"]), ("MATCH", "METHOD", 24, 24))
        self.assertEqual(r["near_bar"], 20)
        self.assertNotIn(self.pt, json.dumps(r))

    def test_near_and_fail(self):
        ref = dict(self.ref)
        for i in (21, 40 + 23, 70):
            ref[i] = AZ[(AZ.index(ref[i]) + 1) % 26]
        r = V.verify(self.module, self.ct, ref)
        self.assertEqual((r["verdict"], r["agree"]), ("NEAR", 21))
        self.assertEqual(r["disagreeing_positions_0based"], [21, 63, 70])
        for i in (22, 23, 24):
            ref[i] = AZ[(AZ.index(ref[i]) + 1) % 26]
        r = V.verify(self.module, self.ct, ref)
        self.assertEqual((r["verdict"], r["agree"]), ("FAIL", 18))
        self.assertNotIn("disagreeing_positions_0based", r)

    def test_fitted_one_time_key_is_plaintext_only(self):
        key = "".join(AZ[(AZ.index(c) - AZ.index(p)) % 26] for c, p in zip(self.ct, self.pt))
        m = self.write("otp.py", VIG.replace('"SYNTHETIC"', f'"{key}"'))
        r = V.verify(m, self.ct, self.ref)
        self.assertEqual((r["verdict"], r["label"]), ("MATCH", "PLAINTEXT-ONLY"))

    def test_seal(self):
        seal = self.dir / "sealed_pt.txt"
        r = V.verify(self.module, self.ct, self.ref, seal=str(seal))
        self.assertTrue(r["sealed"])
        self.assertEqual(seal.read_text().strip(), self.pt)
        self.assertEqual(stat.S_IMODE(os.stat(seal).st_mode), 0o600)
        with self.assertRaises(SystemExit):                       # never overwritten
            V.verify(self.module, self.ct, self.ref, seal=str(seal))
        for bad in ("relative.txt", str(ROOT / "audit" / "x.txt"), str(self.dir / "no_such_dir" / "x.txt")):
            with self.assertRaises(SystemExit):
                V.verify(self.module, self.ct, self.ref, seal=bad)

    def test_errors_report_type_only(self):
        m = self.write("boom.py", "def decrypt(ct):\n    raise ValueError('LEAKED' + ct)\n\n"
                                  "def encrypt(pt):\n    return pt\n")
        r = V.verify(m, self.ct, self.ref)
        self.assertEqual((r["verdict"], r["errors"]), ("ERROR", ["ValueError"]))
        self.assertNotIn("LEAKED", json.dumps(r))

    def test_runtime_guards(self):
        # The child's guarded import and reduced built-ins hold even for a module the static check would refuse.
        m = self.write("imp.py", "import os\n\ndef decrypt(ct):\n    return ct\n\ndef encrypt(pt):\n    return pt\n")
        self.assertEqual(V.run_child(m, self.ct, [], 30), {"error": "ImportError"})
        m = self.write("opn.py", "def decrypt(ct):\n    open('x', 'w')\n    return ct\n\ndef encrypt(pt):\n    return pt\n")
        self.assertEqual(V.run_child(m, self.ct, [], 30), {"error": "NameError"})
        # an allowed import works
        m = self.write("cls.py", "import collections\nC = collections.Counter\n\ndef decrypt(ct):\n    "
                                 "return ''.join(sorted(C(ct)))[:0] + ct\n\ndef encrypt(pt):\n    return pt\n")
        r = V.verify(m, self.ct, self.ref)
        self.assertEqual((r["verdict"], r["failed"]), ("FAIL", ["V5"]))

    def test_timeout(self):
        m = self.write("loop.py", "def decrypt(ct):\n    while True:\n        pass\n\ndef encrypt(pt):\n    return pt\n")
        r = V.verify(m, self.ct, self.ref, timeout=2)
        self.assertEqual((r["verdict"], r["errors"]), ("ERROR", ["Timeout"]))

    def test_wrong_length_fails(self):
        m = self.write("short.py", "def decrypt(ct):\n    return ct[:-1]\n\ndef encrypt(pt):\n    return pt\n")
        r = V.verify(m, self.ct, self.ref)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("V1", r["failed"])
        self.assertIsNone(r["pt_sha256"])


class K4CommandLine(unittest.TestCase):
    """Refusals that come before any K4 file is read."""

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", str(MV / "verify_method.py"), *args], capture_output=True,
                              text=True, cwd=ROOT)

    def test_refuses_without_claim(self):
        r = self.run_cli("--k4", "--module", str(MV / "controls" / "n2_identity.py"), "--seal", "/tmp/x_never")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUSED: K4 mode needs a claim record", r.stderr)

    def test_refuses_claim_outside_claims_dir(self):
        r = self.run_cli("--k4", "--claim", str(MV / "PROTOCOL.md"), "--module", str(MV / "controls" / "n2_identity.py"),
                         "--seal", "/tmp/x_never")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("must be in audit/method_verify/claims/", r.stderr)

    def test_refuses_k4_with_reference_files(self):
        r = self.run_cli("--k4", "--ct", "a", "--ref", "b", "--module", "m.py")
        self.assertIn("REFUSED: --k4 takes no --ct or --ref", r.stderr)


if __name__ == "__main__":
    unittest.main()
