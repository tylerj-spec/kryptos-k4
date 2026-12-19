"""Small engineering checks, distinct from the one registered profile job.

No public profiling fixture is read, no 10,000-proposal job is launched, and no
timing result or recovery-power estimate is produced by these checks.
"""
import hashlib
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fixturegen106 as gen
import kernel106 as kernel
import phase1
import reference106 as ref


class EngineeringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = HERE.parent / "k4kit/data/quad_log10.f32"
        cls.model = kernel.load_model(path)
        cls.scalar = ref.load_scores(path)

    def toy(self, L, s2):
        A = ref.AZ[7:] + ref.AZ[:7]
        B = ref.AZ[::-1]
        pt = (ref.AZ * 4)[:97]
        c, s1 = 8, 1
        primer = [(2 * i + 3) % 26 for i in range(L)]
        ct = ref.encrypt(pt, A, B, L, s1, s2, c, primer)
        starts = [A.index(ch) for ch in pt[:L]]
        context = kernel.Context.create(ct, L, s1, s2)
        state = kernel.make_state(context, A, [B.index(ch) for ch in ref.AZ], c, starts, self.model)
        return context, state

    def test_two_lag_boundaries_and_both_sigma_classes(self):
        for L in (1, 5):
            for s2 in (-1, 1):
                with self.subTest(L=L, s2=s2):
                    context, state = self.toy(L, s2)
                    base = state.record(context)
                    ref.witness(context.ct, base, self.scalar)
                    for kind, u, v in ((0, 0, 25), (1, 0, 25), (2, 0, 13), (3, L - 1, 25)):
                        proposed = kernel.propose(context, state, kind, u, v, self.model)
                        expected = phase1.reference_proposal(context.ct, base, kind, u, v, self.scalar)
                        phase1.same_state(proposed, expected, context, "small engineering toy")
                        ref.witness(context.ct, expected, self.scalar)

    def test_changed_B_requires_a_new_primer(self):
        context, original = self.toy(3, 1)
        u = ref.AZ.index(context.ct[0])
        proposed = kernel.propose(context, original, 1, u, (u + 1) % 26, self.model)
        record = proposed.record(context)
        self.assertNotEqual(record["primer"][0], original.record(context)["primer"][0])
        ref.witness(context.ct, record, self.scalar)
        record["primer"] = original.record(context)["primer"]
        with self.assertRaises(AssertionError):
            ref.witness(context.ct, record, self.scalar)

    def test_model_conversion_and_scalar_score(self):
        self.assertEqual(self.model.tolist(), self.scalar)
        context, state = self.toy(5, -1)
        self.assertEqual(state.integer_score, ref.score(state.record(context)["plaintext"], self.scalar))

    def test_invalid_scope_is_rejected(self):
        context, state = self.toy(1, 1)
        for lag in (0, 6):
            with self.assertRaises(ValueError):
                kernel.Context.create(context.ct, lag, 1, 1)
        with self.assertRaises(ValueError):
            kernel.Context.create(context.ct[:-1], 1, 1, 1)
        with self.assertRaises(ValueError):
            kernel.make_state(context, ref.AZ, list(range(26)), 0, [], self.model)
        with self.assertRaises(ValueError):
            kernel.propose(context, state, 1, 0, 0, self.model)

    def test_counter_stream_digest_and_block_boundary(self):
        domain = "unit-test-only"
        rng = gen.CounterStream(domain)
        expected = []
        for n in range(2):
            raw = hashlib.sha256(gen.PREFIX + b"\0" + domain.encode() + b"\0" + n.to_bytes(8, "big")).digest()
            expected.extend(int.from_bytes(raw[i:i + 4], "big") for i in range(0, 32, 4))
        self.assertEqual([rng.word() for _ in range(16)], expected)
        self.assertEqual(rng.words_consumed, 16)

    def test_missing_readiness_cannot_start_run(self):
        with self.assertRaises(phase1.GateFailure):
            phase1.check_readiness(HERE / "DOES_NOT_EXIST_ENGINEERING_TEST.json")


if __name__ == "__main__":
    unittest.main(verbosity=2)
