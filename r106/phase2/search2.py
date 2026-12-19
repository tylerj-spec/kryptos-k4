"""Exact registered random-start search; no truth, baseline or source-builder imports."""
import math
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import protocol2 as p
sys.path.insert(0, str(p.PHASE1))
import kernel106 as kernel


def initial_state(row, start, context, model):
    rng = p.CounterStream(row["streams"][start]["initial"])
    A, B = rng.alphabet(), rng.alphabet()
    c = rng.randbelow(26)
    starts = [rng.randbelow(26) for _ in range(row["L"])]
    state = kernel.make_state(context, A, [B.index(ch) for ch in p.AZ], c, starts, model)
    return state, rng.record()


def state_record(state, context, case_id, start, proposal, event):
    row = state.record(context)
    row.update({"case": case_id, "start": start, "proposal": proposal, "event": event,
                "nomination": "UNASSESSED_DEVELOPMENT_STATE"})
    return row


def nomination(start_bests):
    winner = max(range(4), key=lambda s: (start_bests[s]["integer_score"], -s))
    top = start_bests[winner]
    agreements = [sum(a == b for a, b in zip(top["plaintext"], row["plaintext"]))
                  for row in start_bests]
    supported = any(agreements[s] >= 90 for s in range(4) if s != winner)
    return {"nominated": top["integer_score"] >= -4300000 and supported,
            "winner_start": winner, "agreements_to_winner": agreements,
            "score_threshold_integer": -4300000, "agreement_threshold": 90}


def solve_case(row, out):
    """Called only by the fixed internal worker after controller authorization."""
    begun = time.monotonic()
    model = kernel.load_model(p.MODEL_PATH)
    context = kernel.Context.create(row["ciphertext"], row["L"], row["s1"], row["s2"])
    progress = {"schema": "r106-phase2-case-progress-v1", "case": row["id"], "status": "RUNNING",
                "completed_starts": 0, "completed_proposals": 0, "proposal_types": [0] * 4,
                "accepted": 0, "retained_states": 0, "final_states": 0}
    p.atomic_json(out / "PROGRESS.json", progress)
    finals, starts, bests = [], [], []
    with (out / "IMPROVEMENTS.jsonl").open("x") as history:
        for start in range(4):
            current, initial_rng = initial_state(row, start, context, model)
            best, best_proposal = current.clone(), -1
            proposal_rng = p.CounterStream(row["streams"][start]["proposal"])
            accept_rng = p.CounterStream(row["streams"][start]["acceptance"])
            types, accepted_types = [0] * 4, [0] * 4
            improvements, accepts = 0, 0
            p.append_json(history, state_record(best, context, row["id"], start, -1, "initial_best"))
            progress["retained_states"] += 1
            for t in range(p.PER_START):
                kind, u, v = p.proposal_args(t, row["L"], proposal_rng)
                proposed = kernel.propose(context, current, kind, u, v, model)
                word = accept_rng.word()  # consumed on every proposal, including score improvements
                if p.accepted(current.integer_score, proposed.integer_score, word, p.temperature(start, t)):
                    current = proposed
                    accepts += 1
                    accepted_types[kind] += 1
                    progress["accepted"] += 1
                if current.integer_score > best.integer_score:
                    best, best_proposal = current.clone(), t
                    improvements += 1
                    p.append_json(history, state_record(best, context, row["id"], start, t, "strict_improvement_best"))
                    progress["retained_states"] += 1
                types[kind] += 1
                progress["proposal_types"][kind] += 1
                progress["completed_proposals"] += 1
                if (t + 1) % 1000 == 0:
                    progress.update({"active_start": start, "local_proposal": t,
                                     "streams": {"initial": initial_rng, "proposal": proposal_rng.record(),
                                                 "acceptance": accept_rng.record()}})
                    p.sync(history)
                    p.atomic_json(out / "PROGRESS.json", progress)
            p.need(types == p.TYPE_COUNTS and accept_rng.words_consumed == p.PER_START,
                   "case schedule/counters differ from registration")
            best_record = state_record(best, context, row["id"], start, best_proposal, "final_start_best")
            final_record = state_record(current, context, row["id"], start, p.PER_START - 1, "final_start_state")
            finals.extend((best_record, final_record))
            bests.append(best_record)
            starts.append({"start": start, "T0": p.T0[start], "proposals": p.PER_START,
                           "proposal_types": types, "accepted": accepts, "accepted_types": accepted_types,
                           "strict_improvements": improvements, "best_proposal": best_proposal,
                           "best_integer_score": best.integer_score, "final_integer_score": current.integer_score,
                           "streams": {"initial": initial_rng, "proposal": proposal_rng.record(),
                                       "acceptance": accept_rng.record()}})
            progress["completed_starts"] += 1
            progress["final_states"] += 2
            p.sync(history)
            p.atomic_json(out / "FINAL_STATES.json", finals)
            p.atomic_json(out / "PROGRESS.json", progress)
    nom = nomination(bests)
    top = dict(bests[nom["winner_start"]])
    top["event"] = "best_across_four_starts"
    top["nomination"] = "NOMINATED_FOR_DEVELOPMENT_REVIEW" if nom["nominated"] else "NOT_NOMINATED"
    finals.append(top)
    p.need(progress["completed_proposals"] == 100000 and progress["proposal_types"] == [80000, 10000, 5000, 5000],
           "case total work incomplete")
    progress.update(status="COMPLETE", final_states=9)
    result = {"schema": "r106-phase2-case-result-v1", "case": row["id"], "status": "COMPLETE",
              "starts": starts, "nomination": nom, "counters": progress,
              "worker_solve_seconds": time.monotonic() - begun,
              "resource_status": "PENDING_EXTERNAL_CASE_WATCHDOG", "S105_calls": 0,
              "model_sha256": p.MODEL_SHA256}
    p.atomic_json(out / "FINAL_STATES.json", finals)
    p.atomic_json(out / "CASE_RESULT.json", result)
    p.atomic_json(out / "PROGRESS.json", progress)
    return result
