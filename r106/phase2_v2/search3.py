"""Fixed final V2 paired algorithms. No truth, baseline or V1-result import."""
from dataclasses import dataclass
from pathlib import Path
import sys
import time
import protocol3 as p
from retention3 import CaseWriter

sys.path.insert(0, str(p.HERE.parent))
import kernel106 as kernel

@dataclass(frozen=True)
class Schedule:
    initialization: int = 18000
    blocks: int = 200
    inner: int = 990
    joint: int = 216200

PRODUCTION = Schedule()

@dataclass
class Point:
    state: object
    global_proposal: int = -1
    block: object = None
    local_proposal: int = -1
    record_id: object = None

def clock():
    return time.monotonic(), time.process_time()

def elapsed(begun):
    return {"wall_seconds": time.monotonic() - begun[0], "cpu_seconds": time.process_time() - begun[1]}

def counts():
    return {"kernel_proposals": 0, "proposal_types": [0]*4, "accepted_types": [0]*4,
            "acceptance_words": 0, "outer_decisions": 0, "outer_accepted": 0, "global_improvements": 0}

def difference(now, old):
    return {key: [a-b for a,b in zip(value, old[key])] if type(value) is list else value-old[key]
            for key,value in now.items()}

def choose_outer(previous, trial, accepted):
    """No state mutation: a rejection returns the complete previous point."""
    return trial if accepted else previous

class Engine:
    def __init__(self, row, model, evidence, schedule=PRODUCTION, observer=None):
        self.row, self.model, self.evidence, self.schedule, self.observer = row, model, evidence, schedule, observer
        self.context = evidence.context
        self.streams = p.Streams()
        self.total, self.completed, self.pending, self.active = counts(), 0, 0, []
        self.coordinates = {"arm": None, "start": None, "global_proposal": -1, "block": None, "local_proposal": -1}
        self.stats = None
        self.best = None
        self.evidence.failure_counters = self.failure_snapshot

    def failure_snapshot(self):
        return {"counts": self.total, "completed_trajectories": self.completed, "pending_outer_decisions": self.pending,
                "active_coordinates": self.coordinates, "active_start_counts": self.stats, "streams": self.streams.records()}

    def checkpoint(self, force=False):
        if force or self.total["kernel_proposals"] % 1000 == 0:
            self.evidence.json("PROGRESS.json", {"schema": "r106-v2-progress-v1", "case": self.row["id"],
                "status": "RUNNING", "counts": self.total, "completed_trajectories": self.completed,
                "pending_outer_decisions": self.pending, "active_coordinates": self.coordinates,
                "active_streams": {r.domain:r.record() for r in self.active}, "retention_before_checkpoint": self.evidence.counts()})

    def increase(self, key, amount=1, kind=None):
        for c in (self.total, self.stats):
            if kind is None:
                c[key] += amount
            else:
                c[key][kind] += amount

    def observe(self, point):
        if self.observer is not None:
            self.observer(point, self.context)

    def proposal(self, current, kind, u, v, global_index, block, local):
        state = kernel.propose(self.context, current.state, kind, u, v, self.model)
        proposed = Point(state, global_index, block, local)
        self.observe(proposed)  # Controls compare BEFORE any acceptance or retention.
        self.increase("kernel_proposals")
        self.increase("proposal_types", kind=kind)
        self.coordinates.update(global_proposal=global_index, block=block, local_proposal=local)
        return proposed

    def improve(self, point, arm, start):
        if point.state.integer_score > self.best.state.integer_score:
            self.best = point
            self.increase("global_improvements")
            self.evidence.save(point, arm, start, "global_improvement")

    def conditional(self, current, arm, start, count, proposal_rng, acceptance_rng, offset, block, T0=3.5, joint=False):
        best = current
        for t in range(count):
            kind = p.joint_kind(t) if joint else p.conditional_kind(t)
            _, u, v = p.move(kind, self.context.L, proposal_rng)
            trial = self.proposal(current, kind, u, v, offset+t, block, t)
            word = acceptance_rng.word()
            self.increase("acceptance_words")
            if p.accept(current.state.integer_score, trial.state.integer_score, word, p.linear(T0, t, count)):
                current = trial
                self.increase("accepted_types", kind=kind)
            if current.state.integer_score > best.state.integer_score:
                best = current
            self.improve(current, arm, start)
            self.checkpoint()
        return current, best

    def primary(self, initial, start):
        spec, ident, ev = self.schedule, self.row["id"], self.evidence
        prefix = f"nested/{ident}/start/{start}"
        q = self.streams.new(prefix + "/initial-proposals")
        a = self.streams.new(prefix + "/initial-accept")
        self.active = [q, a]
        begin = clock()
        end, init_best = self.conditional(initial, "primary", start, spec.initialization, q, a, 0, None)
        ev.save(init_best, "primary", start, "initialization_best")
        best_ref = ev.reference(init_best)
        ev.save(end, "primary", start, "initialization_final")
        initialization = {"best": best_ref, "final": ev.reference(end), "counts": dict(self.stats), "timing": elapsed(begin)}
        # Deep-copy list counters in this retained summary before later updates.
        initialization = p.parse(p.encode(initialization))
        current = init_best
        current.record_id = best_ref["state_id"]
        oq = self.streams.new(prefix + "/outer-proposals")
        oa = self.streams.new(prefix + "/outer-accept")
        summary_write = {"wall_seconds": 0.0, "cpu_seconds": 0.0}
        for block in range(spec.blocks):
            begin = clock()
            before = p.parse(p.encode(self.stats))
            previous = current
            pre_current, pre_best = ev.reference(previous), ev.reference(self.best)
            q = self.streams.new(prefix + f"/block/{block}/proposals")
            a = self.streams.new(prefix + f"/block/{block}/accept")
            self.active = [q, a, oq, oa]
            _, u, v = p.move(1, self.context.L, oq)
            self.pending = 1
            index = spec.initialization + (1+spec.inner)*block
            copied = Point(previous.state.clone(), previous.global_proposal, previous.block, previous.local_proposal, previous.record_id)
            immediate = self.proposal(copied, 1, u, v, index, block, -1)
            ev.save(immediate, "primary", start, "outer_immediate_B")
            immediate_ref = ev.reference(immediate)
            self.improve(immediate, "primary", start)
            self.checkpoint()
            inner_before = p.parse(p.encode(self.stats))
            final, best = self.conditional(immediate, "primary", start, spec.inner, q, a, index+1, block)
            inner_counts = difference(self.stats, inner_before)
            ev.save(best, "primary", start, "inner_best")
            inner_best_ref = ev.reference(best)
            ev.save(final, "primary", start, "inner_final")
            inner_final_ref = ev.reference(final)
            word = oa.word()  # Sole acceptance word for the earlier B proposal.
            temperature = p.linear((3.5, 30.0)[start], block, spec.blocks)
            accepted = p.accept(previous.state.integer_score, best.state.integer_score, word, temperature)
            self.increase("acceptance_words")
            self.increase("outer_decisions")
            if accepted:
                self.increase("accepted_types", kind=1)
                self.increase("outer_accepted")
            current = choose_outer(previous, best, accepted)
            if accepted:
                current.record_id = inner_best_ref["state_id"]
            self.pending = 0
            row = {"schema": "r106-v2-outer-block-v1", "case": ident, "start": start, "block": block,
                   "swap": {"u": u, "v": v}, "pre_current": pre_current, "pre_global_best": pre_best,
                   "immediate": immediate_ref, "inner_best": inner_best_ref, "inner_final": inner_final_ref,
                   "post_current": ev.reference(current), "post_global_best": ev.reference(self.best),
                   "temperature": temperature, "acceptance_word": word, "accepted": accepted,
                   "inner_counts": inner_counts, "block_counts": difference(self.stats, before),
                   "cumulative_start_counts": self.stats,
                   "streams": {"inner_proposals": q.record(), "inner_acceptance": a.record(),
                               "outer_proposals": oq.record(), "outer_acceptance": oa.record()},
                   "timing_before_summary_write": elapsed(begin)}
            write_begin = clock()
            ev.append("OUTER_BLOCKS.jsonl", row)
            self.checkpoint(force=True)
            e = elapsed(write_begin)
            for key in summary_write:
                summary_write[key] += e[key]
        return current, initialization, summary_write

    def run(self):
        setup = clock()
        initials, initial_refs = {}, {}
        for start in range(2):
            rng = self.streams.new(f"solve/{self.row['id']}/paired-start/{start}")
            A, B = rng.alphabet(), rng.alphabet()
            c, starts = rng.below(26), [rng.below(26) for _ in range(self.context.L)]
            state = kernel.make_state(self.context, A, [B.index(ch) for ch in p.AZ], c, starts, self.model)
            first, second = Point(state), Point(state.clone())
            self.observe(first)
            self.observe(second)
            self.evidence.save(first, "primary", start, "initial")
            second.record_id = first.record_id
            self.evidence.save(second, "diagnostic", start, "initial")
            for arm, point in (("primary", first), ("diagnostic", second)):
                initials[arm,start] = point
                initial_refs[f"{arm}/{start}"] = self.evidence.reference(point)
        setup_time = elapsed(setup)
        summaries, bests = [], {}
        self.checkpoint(force=True)
        for arm, start in p.ORDER:
            begun = clock()
            self.stats = counts()
            self.best = initials[arm,start]
            self.coordinates = {"arm": arm, "start": start, "global_proposal": -1, "block": None, "local_proposal": -1}
            before_domains = set(self.streams.values)
            if arm == "primary":
                end, initialization, write_time = self.primary(initials[arm,start], start)
            else:
                q = self.streams.new(f"joint/{self.row['id']}/start/{start}/proposals")
                a = self.streams.new(f"joint/{self.row['id']}/start/{start}/accept")
                self.active = [q, a]
                end, _ = self.conditional(initials[arm,start], arm, start, self.schedule.joint, q, a, 0, None,
                                          T0=(3.5,30.0)[start], joint=True)
                initialization, write_time = None, None
            self.evidence.save(self.best, arm, start, "final_start_best")
            best_ref = self.evidence.reference(self.best)
            self.evidence.save(end, arm, start, "final_start_state")
            bests[arm,start] = (self.best, best_ref)
            self.completed += 1
            self.active = []
            self.checkpoint(force=True)
            summaries.append({"arm": arm, "start": start, "counts": p.parse(p.encode(self.stats)),
                "best": best_ref, "final": self.evidence.reference(end), "initialization": initialization,
                "block_summary_and_checkpoint_time": write_time, "timing": elapsed(begun),
                "initial_domain": f"solve/{self.row['id']}/paired-start/{start}",
                "domain_refs": sorted(set(self.streams.values)-before_domains)})
        arms = {}
        for arm in ("primary", "diagnostic"):
            s = max(range(2), key=lambda s: (bests[arm,s][0].state.integer_score, -s))
            point, source_ref = bests[arm,s]
            copy = Point(point.state, point.global_proposal, point.block, point.local_proposal, source_ref["state_id"])
            self.evidence.save(copy, arm, s, "arm_winner")
            texts = [bests[arm,j][0].state.record(self.context)["plaintext"] for j in range(2)]
            agreement = [sum(a == b for a,b in zip(texts[s], text)) for text in texts]
            arms[arm] = {"winner_start": s, "best_state": self.evidence.reference(copy),
                "start_best_refs": [bests[arm,j][1] for j in range(2)], "agreements_to_winner": agreement,
                "nominated": point.state.integer_score >= -4300000 and agreement[1-s] >= 90,
                "score_threshold_integer": -4300000, "agreement_threshold": 90,
                "authority": "PRIMARY_GATES" if arm == "primary" else "DESCRIPTIVE_ONLY"}
        result = {"schema": "r106-v2-case-result-v1", "status": "COMPLETE", "case": self.row["id"],
            "schedule": self.schedule.__dict__, "counts": self.total, "completed_trajectories": self.completed,
            "pending_outer_decisions": self.pending, "initial_refs": initial_refs, "starts": summaries, "arms": arms,
            "streams": self.streams.records(), "paired_setup_timing": setup_time, "model_sha256": p.MODEL_SHA,
            "new_S105_calls": 0, "resource_status": "PENDING_EXTERNAL_CASE_WATCHDOG"}
        if self.schedule == PRODUCTION:
            p.need(self.total["kernel_proposals"] == self.total["acceptance_words"] == 864800 and
                   self.total["proposal_types"] == [729920,43640,45620,45620] and len(result["streams"]) == 814,
                   "registered work/stream totals differ")
        self.evidence.json("PROGRESS.json", {"schema": "r106-v2-progress-v1", "status": "COMPLETE", "case": self.row["id"],
            "counts": self.total, "completed_trajectories": 4, "pending_outer_decisions": 0,
            "active_coordinates": self.coordinates, "active_streams": {}, "retention_before_checkpoint": self.evidence.counts()})
        return result

def solve_case(row, out, identity):
    begun = clock()
    context = kernel.Context.create(row["ciphertext"], row["L"], row["s1"], row["s2"])
    evidence = CaseWriter(out, row["id"], context)
    try:
        evidence.json("CASE_STARTED.json", identity)
        model = kernel.load_model(p.ROOT / p.MODEL_PATH)
        engine = Engine(row, model, evidence)
        result = engine.run()
        result["worker_timing_before_result_write"] = elapsed(begun)
        return evidence.finish(result)
    except BaseException as error:
        evidence.failure(type(error).__name__ + ": " + str(error))
        raise
    finally:
        evidence.close()
