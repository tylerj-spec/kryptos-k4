"""Deterministic artificial controls; no registered data/model/truth reads."""
import sys
import numpy as np
import protocol3 as p
from retention3 import MemoryEvidence, FULL_FILES
from search3 import Engine, Schedule, kernel
sys.path.insert(0, str(p.HERE.parent))
import reference106 as reference

TOY = Schedule(18, 2, 18, 56)
COUNTS = p.CONTROL_COUNTS

class ToyScores:
    def __getitem__(self, index):
        return int(index) % 997 - 1100

def toy_model():
    return np.arange(26**4, dtype=np.int64) % 997 - 1100

def toy_row(lag, s1, s2):
    text = "".join(p.AZ[(11*i*i + 7*i + 3) % 26] for i in range(97))
    A = "".join(p.AZ[(5*i+1) % 26] for i in range(26))
    B = "".join(p.AZ[(7*i+4) % 26] for i in range(26))
    ciphertext = reference.encrypt(text, A, B, lag, s1, s2, 9, [(3*j+2) % 26 for j in range(lag)])
    return {"id": f"TOY_L{lag}_S{s1}_{s2}", "ciphertext": ciphertext, "L": lag, "s1": s1, "s2": s2}

def run_controls():
    model, scalar = toy_model(), ToyScores()
    actual = {key: 0 for key in COUNTS}
    types = [0]*4
    retained = 0
    for lag in range(1,6):
        for s1,s2 in ((1,-1),(1,1),(-1,1),(-1,-1)):
            row = toy_row(lag,s1,s2)
            context = kernel.Context.create(row["ciphertext"],lag,s1,s2)
            evidence = MemoryEvidence(row["id"],context)
            def observe(point, ctx):
                saved = point.state.record(ctx)
                oracle = reference.from_starts(ctx.ct,saved["A"],saved["b"],lag,s1,s2,saved["c"],saved["starts"])
                p.need(all(saved[k] == oracle[k] for k in ("plaintext","ranks","primer","B")), "toy proposal inverse mismatch")
                p.need(reference.score(saved["plaintext"],scalar) == saved["integer_score"], "toy scalar score mismatch")
                reference.witness(ctx.ct,saved,scalar)
                actual["initial_states" if point.global_proposal == -1 else "proposals"] += 1
                actual["independent_scores"] += 1
                actual["full_witnesses"] += 1
            result = Engine(row,model,evidence,TOY,observe).run()
            p.need(result["counts"]["kernel_proposals"] == result["counts"]["acceptance_words"] == 224,
                   "toy paired update/word count")
            p.need(result["counts"]["proposal_types"] == [192,12,10,10] and len(result["streams"]) == 22,
                   "toy schedule/domain count")
            actual["case_stream_receipts"] += len(result["streams"])
            actual["outer_decisions"] += result["counts"]["outer_decisions"]
            actual["lag_sign_settings"] += 1
            types = [a+b for a,b in zip(types,result["counts"]["proposal_types"])]
            retained += sum(len(evidence.documents[name]) for name in FULL_FILES)
            p.need(len(evidence.documents["PRIMARY_STAGES.jsonl"]) == 16 and
                   len(evidence.documents["FINAL_STATES.jsonl"]) == 10 and
                   len(evidence.documents["OUTER_BLOCKS.jsonl"]) == 4, "toy role inventory")
            bad = p.parse(p.encode(evidence.documents["INITIAL_STATES.jsonl"][0]))
            bad["primer"][0] = (bad["primer"][0]+1) % 26
            try:
                reference.witness(row["ciphertext"],bad,scalar)
            except AssertionError:
                actual["corrupt_primer_rejections"] += 1
            else:
                raise p.Failure("corrupt toy primer accepted")
    for lag in (0,6):
        try:
            kernel.Context.create("A"*97,lag,1,-1)
        except ValueError:
            actual["invalid_lag_rejections"] += 1
        else:
            raise p.Failure("invalid lag accepted")
    p.need(actual == COUNTS and types == [3840,240,200,200], "mandatory artificial control totals")
    return {"schema":"r106-v2-controls-v1","status":"PASS","counts":actual,"proposal_types":types,
            "retained_control_states":retained,"score_table":"ARTIFICIAL_Q[index]=index%997-1100",
            "toy_schedule":TOY.__dict__,"registered_case_reads":0,"registered_model_reads":0,
            "kernel_sha256":p.KERNEL_SHA,"reference_sha256":p.REFERENCE_SHA,
            "scope":"ARTIFICIAL_ALGEBRA_AND_NESTED_ADAPTER_CONTROLS_ONLY"}
