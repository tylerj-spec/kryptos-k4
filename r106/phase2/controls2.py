"""Registered artificial algebra/schedule controls, run once inside the joint job.

The scalar cipher path is the unchanged, separately written phase-1 reference.
No public development case or truth file is opened by these controls.
"""
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import protocol2 as p
sys.path.insert(0, str(p.PHASE1))
import reference106 as ref

STATE_FIELDS = ("A", "B", "b", "c", "starts", "primer", "ranks", "plaintext", "integer_score", "L", "s1", "s2")


def literal_state(ct, A, b, c, starts, L, s1, s2, scores):
    out = ref.from_starts(ct, A, b, L, s1, s2, c, starts)
    return {"A": A, "b": list(b), "c": c, "starts": list(starts), "L": L, "s1": s1, "s2": s2,
            **out, "integer_score": ref.score(out["plaintext"], scores)}


def literal_proposal(ct, state, kind, u, v, scores):
    A, b, c, starts = list(state["A"]), list(state["b"]), state["c"], list(state["starts"])
    if kind == 0:
        A[u], A[v] = A[v], A[u]
    elif kind == 1:
        b[u], b[v] = b[v], b[u]
    elif kind == 2:
        c = (c + v) % 26
    elif kind == 3:
        starts[u] = (starts[u] + v) % 26
    else:
        raise ValueError("bad literal proposal kind")
    return literal_state(ct, "".join(A), b, c, starts, state["L"], state["s1"], state["s2"], scores)


def compare(primary, scalar, context):
    serialized = primary.record(context)
    for name in STATE_FIELDS:
        p.need(serialized[name] == scalar[name], "independent control differs: " + name)


def scalar_accept(old, new, word, start, t):
    temp = 0.05 + ([3.5, 10.0, 30.0, 100.0][start] - 0.05) * (1 - t / 24999)
    if new >= old:
        return True
    return math.log((int(word) + 0.5) / 4294967296.0) < (new - old) / (10000.0 * temp)


def run_controls():
    import kernel106 as kernel
    model = kernel.load_model(p.MODEL_PATH)
    scores = ref.load_scores(p.MODEL_PATH)
    counts = {"lag_sign_settings": 0, "initial_states": 0, "proposals": 0, "independent_scores": 0,
              "acceptance_decisions": 0, "retained_state_checks": 0, "complete_witnesses": 0,
              "corrupt_witness_rejections": 0, "invalid_boundary_rejections": 0}
    types = [0] * 4
    for L in range(1, 6):
        for s1, s2 in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
            counts["lag_sign_settings"] += 1
            domain = f"controls/L{L}/s{s1},{s2}"
            key_rng = p.CounterStream(domain + "/key")
            A, B, c = key_rng.alphabet(), key_rng.alphabet(), key_rng.randbelow(26)
            primer = [key_rng.randbelow(26) for _ in range(L)]
            pt = "".join(p.AZ[(i * i + 7 * i + L) % 26] for i in range(97))
            ct = ref.encrypt(pt, A, B, L, s1, s2, c, primer)
            starts = [A.index(ch) for ch in pt[:L]]
            b = [B.index(ch) for ch in p.AZ]
            context = kernel.Context.create(ct, L, s1, s2)
            for start in range(4):
                current = kernel.make_state(context, A, b, c, starts, model)
                literal = literal_state(ct, A, b, c, starts, L, s1, s2, scores)
                compare(current, literal, context)
                p.need(literal["plaintext"] == pt and literal["primer"] == primer, "planted control roundtrip failed")
                counts["initial_states"] += 1
                best, ref_best = current.clone(), dict(literal)
                rng, accept_rng = p.CounterStream(domain + f"/moves/{start}"), p.CounterStream(domain + f"/accept/{start}")
                for j in range(20):
                    kind, u, v = p.proposal_args(j, L, rng)
                    expected_kind = [0] * 16 + [1, 1, 2, 3]
                    p.need(kind == expected_kind[j], "twenty-slot schedule differs")
                    proposal = kernel.propose(context, current, kind, u, v, model)
                    scalar = literal_proposal(ct, literal, kind, u, v, scores)
                    compare(proposal, scalar, context)
                    counts["proposals"] += 1
                    counts["independent_scores"] += 1
                    types[kind] += 1
                    word = accept_rng.word()
                    t = (0, 8333, 16666, 24999)[j % 4]
                    decision = p.accepted(current.integer_score, proposal.integer_score, word, p.temperature(start, t))
                    independent = scalar_accept(literal["integer_score"], scalar["integer_score"], word, start, t)
                    p.need(decision == independent, "temperature acceptance differs")
                    counts["acceptance_decisions"] += 1
                    if decision:
                        current, literal = proposal, scalar
                    if current.integer_score > best.integer_score:
                        best = current.clone()
                    if literal["integer_score"] > ref_best["integer_score"]:
                        ref_best = dict(literal)
                    compare(current, literal, context)
                    compare(best, ref_best, context)
                    counts["retained_state_checks"] += 1
                ref.witness(ct, best.record(context), scores)
                ref.witness(ct, current.record(context), scores)
                counts["complete_witnesses"] += 2
                broken = best.record(context)
                broken["primer"][L - 1] = (broken["primer"][L - 1] + 1) % 26
                try:
                    ref.witness(ct, broken, scores)
                except AssertionError:
                    counts["corrupt_witness_rejections"] += 1
                else:
                    raise p.GateFailure("corrupt derived primer accepted")
            for bad in (0, 6):
                try:
                    kernel.Context.create(ct, bad, s1, s2)
                except ValueError:
                    counts["invalid_boundary_rejections"] += 1
                else:
                    raise p.GateFailure("invalid lag accepted")
    expected = {"lag_sign_settings": 20, "initial_states": 80, "proposals": 1600, "independent_scores": 1600,
                "acceptance_decisions": 1600, "retained_state_checks": 1600, "complete_witnesses": 160,
                "corrupt_witness_rejections": 80, "invalid_boundary_rejections": 40}
    p.need(counts == expected and types == [1280, 160, 80, 80], "control work count mismatch")
    return {"schema": "r106-phase2-controls-v1", "status": "PASS", "counts": counts, "proposal_types": types,
            "scope": "ARTIFICIAL_ALGEBRA_AND_ADAPTER_CONTROLS_ONLY", "reference_sha256": p.REFERENCE_SHA256,
            "kernel_sha256": p.KERNEL_SHA256, "model_sha256": p.MODEL_SHA256}
