"""Bounded complete witness retention, including reserved failure evidence."""
import copy
from pathlib import Path
import os
import protocol3 as p

FULL_FILES = ("INITIAL_STATES.jsonl", "GLOBAL_IMPROVEMENTS.jsonl", "PRIMARY_STAGES.jsonl", "FINAL_STATES.jsonl")
EVENT_FILE = {"initial": FULL_FILES[0], "global_improvement": FULL_FILES[1],
              **{s: FULL_FILES[2] for s in ("initialization_best", "initialization_final", "outer_immediate_B", "inner_best", "inner_final")},
              **{s: FULL_FILES[3] for s in ("final_start_best", "final_start_state", "arm_winner")}}

class RetentionLimit(p.Failure):
    pass

class Evidence:
    def __init__(self, ident, context):
        self.ident, self.context = ident, context
        self.saved = {}
        self.failure_counters = lambda: {}

    def save(self, point, arm, start, event):
        base = point.state.record(self.context)
        base = {k: base[k] for k in p.STATE_FIELDS}
        coord = {"global_proposal": point.global_proposal, "block": point.block, "local_proposal": point.local_proposal}
        fingerprint = p.sha(p.encode({**base, **coord}))
        source = point.record_id
        if source is not None:
            p.need(source in self.saved and self.saved[source]["fingerprint"] == fingerprint, "copy ref/state coordinate mismatch")
        sequence = len(self.saved)
        ident = f"{self.ident}:E{sequence:06d}"
        row = {**base, **coord, "case": self.ident, "arm": arm, "start": start, "event": event,
               "event_sequence": sequence, "state_id": ident, "source_state_id": source}
        p.need(len(p.encode(row)) <= 16384, "fixed-schema witness exceeds16KiB")
        self.append(EVENT_FILE[event], row, full=True)
        self.saved[ident] = {"fingerprint": fingerprint, "integer_score": base["integer_score"], "arm": arm, "start": start}
        point.record_id = ident
        return ident

    def reference(self, point):
        p.need(point.record_id in self.saved, "state reference was never retained")
        return {"state_id": point.record_id, "integer_score": point.state.integer_score}

    def counts(self):
        return {"full_state_rows": len(self.saved)}

class MemoryEvidence(Evidence):
    """Explicitly artificial controls only: no files or model reads."""
    def __init__(self, ident, context):
        super().__init__(ident, context)
        self.documents = {name: [] for name in (*FULL_FILES, "OUTER_BLOCKS.jsonl")}
    def append(self, name, value, full=False):
        self.documents[name].append(copy.deepcopy(value))
    def json(self, name, value):
        self.documents[name] = copy.deepcopy(value)
    def finish(self, value):
        self.json("CASE_RESULT.json", value)
        return value
    def flush(self):
        pass
    def close(self):
        pass

class CaseWriter(Evidence):
    def __init__(self, out, ident, context, *, ordinary_rows=9984, ordinary_bytes=63*2**20):
        super().__init__(ident, context)
        self.out = Path(out)
        self.ordinary_rows, self.ordinary_bytes = ordinary_rows, ordinary_bytes
        self.worker_bytes = self.rows = self.reserved_rows = self.writes = 0
        self.by_file, self.writes_by_file = {}, {}
        self.handles = {name: (self.out / name).open("xb") for name in (*FULL_FILES, "OUTER_BLOCKS.jsonl")}
        self.failure_written = False

    def logs(self):
        return sum((self.out / n).stat().st_size if (self.out / n).exists() else 0 for n in ("STDOUT.txt", "STDERR.txt"))

    def accounting(self):
        return {"worker_serialized_bytes": self.worker_bytes, "external_log_bytes_observed": self.logs(),
                "full_state_rows": self.rows, "reserved_full_state_rows": self.reserved_rows,
                "write_calls": self.writes, "bytes_by_file": dict(self.by_file), "writes_by_file": dict(self.writes_by_file)}

    def _future(self, name, length, full, reserved):
        a = self.accounting()
        a["worker_serialized_bytes"] += length
        a["full_state_rows"] += int(full)
        a["reserved_full_state_rows"] += int(full and reserved)
        a["write_calls"] += 1
        a["bytes_by_file"][name] = a["bytes_by_file"].get(name, 0) + length
        a["writes_by_file"][name] = a["writes_by_file"].get(name, 0) + 1
        return a

    def _record_charge(self, name, raw, full, reserved=False):
        self.worker_bytes += len(raw)
        self.rows += int(full)
        self.reserved_rows += int(full and reserved)
        self.writes += 1
        self.by_file[name] = self.by_file.get(name, 0) + len(raw)
        self.writes_by_file[name] = self.writes_by_file.get(name, 0) + 1

    def _ordinary(self, name, value, raw, full, append):
        if self.rows + int(full) > self.ordinary_rows or self.worker_bytes + self.logs() + len(raw) > self.ordinary_bytes:
            self.failure("RETENTION_LIMIT", {"file": name, "is_full_state": full, "record": value})
            raise RetentionLimit("case output allowance exhausted; pending record preserved")
        if append:
            self.handles[name].write(raw)
        else:
            p.atomic(self.out / name, raw)
        self._record_charge(name, raw, full)

    def append(self, name, value, full=False):
        self._ordinary(name, value, p.encode(value), full, True)

    def json(self, name, value):
        self.flush()
        self._ordinary(name, value, p.encode(value), False, False)

    def _with_final_accounting(self, name, value, full=False, reserved=False):
        value = copy.deepcopy(value)
        length = 0
        for _ in range(16):
            value["output_accounting"] = self._future(name, length, full, reserved)
            raw = p.encode(value)
            if len(raw) == length:
                return value, raw
            length = len(raw)
        raise p.Failure("accounting serialization did not reach its fixed length")

    def finish(self, value):
        self.flush()
        value, raw = self._with_final_accounting("CASE_RESULT.json", value)
        self._ordinary("CASE_RESULT.json", value, raw, False, False)
        return value

    def failure(self, reason, pending=None):
        if self.failure_written:
            return
        self.flush()
        name = "RETENTION_LIMIT_FAILURE.json" if reason == "RETENTION_LIMIT" else "FAILURE.json"
        full = bool(pending and pending["is_full_state"])
        value = {"schema": "r106-v2-case-failure-v1", "status": "INCOMPLETE", "case": self.ident,
                 "reason": str(reason)[:4096], "pending_record": pending,
                 "complete_failure_counters": self.failure_counters(), "retries_allowed": 0}
        value, raw = self._with_final_accounting(name, value, full, True)
        p.need(len(raw) <= 1024*1024 - 65536 and self.rows + int(full) <= self.ordinary_rows + 16 and
               self.worker_bytes + self.logs() + len(raw) <= self.ordinary_bytes + 1024*1024 - 65536,
               "failure reserve cannot preserve complete evidence")
        p.write_once(self.out / name, raw)
        self._record_charge(name, raw, full, True)
        self.failure_written = True

    def counts(self):
        return self.accounting()

    def flush(self):
        for handle in self.handles.values():
            if not handle.closed:
                handle.flush()
                os.fsync(handle.fileno())

    def close(self):
        self.flush()
        for handle in self.handles.values():
            handle.close()
