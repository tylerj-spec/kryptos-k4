"""Independent saved-state identities, first-best retention and outer boundaries."""
from bisect import bisect_left

from core import (ARMS, META_FIELDS, ORDER, STATE_FIELDS, accepted, canonical, immediate_b_state,
                  integer, keys, need, nomination, outer_temperature, same, state_fields,
                  state_from_key, witness)

FULL_FILES = {
    "INITIAL_STATES.jsonl": {"initial"},
    "GLOBAL_IMPROVEMENTS.jsonl": {"global_improvement"},
    "PRIMARY_STAGES.jsonl": {"initialization_best", "initialization_final", "outer_immediate_B",
                            "inner_best", "inner_final"},
    "FINAL_STATES.jsonl": {"final_start_best", "final_start_state", "arm_winner"},
}
ROLES = ("pre_current", "pre_global_best", "immediate", "inner_best", "inner_final",
         "post_current", "post_global_best")


def coordinates(row):
    return {field: row[field] for field in ("global_proposal", "block", "local_proposal")}


def check_coordinates(row):
    g = integer(row["global_proposal"], -1, 216199, "state proposal coordinate")
    if g == -1:
        expected = {"global_proposal": -1, "block": None, "local_proposal": -1}
    elif row["arm"] == "diagnostic" or g < 18000:
        expected = {"global_proposal": g, "block": None, "local_proposal": g}
    else:
        block, offset = divmod(g - 18000, 991)
        expected = {"global_proposal": g, "block": block,
                    "local_proposal": offset - 1}
    same(coordinates(row), expected, "saved state coordinates")


class Ledger:
    """One bounded case in memory; role copies have verifiable origin chains."""
    def __init__(self, challenge, files, table):
        self.challenge = challenge
        self.table = table
        self.files = files
        same(sorted(files), sorted(FULL_FILES), "full-state file set")
        rows = []
        for name, allowed_events in FULL_FILES.items():
            need(type(files[name]) is list, "state JSONL rows must be a list")
            for row in files[name]:
                keys(row, set(STATE_FIELDS) | set(META_FIELDS), "full-state row")
                same(row["case"], challenge["id"], "state case")
                need(row["event"] in allowed_events, "state event/file mismatch")
                need(row["arm"] in ARMS, "unknown state arm")
                integer(row["start"], 0, 1, "state start")
                integer(row["event_sequence"], 0, 9999, "state sequence")
                same(row["state_id"], f"{challenge['id']}:E{row['event_sequence']:06d}", "state ID")
                check_coordinates(row)
                witness(row, challenge, table)
                rows.append(row)
            sequence = [row["event_sequence"] for row in files[name]]
            same(sequence, sorted(sequence), "physical JSONL event order")
        need(1218 <= len(rows) <= 9984, "complete saved-state count exceeds normal allowance")
        self.rows = sorted(rows, key=lambda row: row["event_sequence"])
        same([row["event_sequence"] for row in self.rows], list(range(len(rows))), "contiguous state sequence")
        self.ids, self.origins = {}, {}
        seen = {}
        for row in self.rows:
            ref = row["source_state_id"]
            if ref is None:
                origin = row["state_id"]
            else:
                need(type(ref) is str and ref in self.ids, "source reference is missing or forward")
                prior = self.ids[ref]
                same(state_fields(row), state_fields(prior), "source-copy full state")
                same(coordinates(row), coordinates(prior), "source-copy coordinates")
                same(row["start"], prior["start"], "source-copy start")
                need(row["arm"] == prior["arm"] or row["event"] == prior["event"] == "initial",
                     "cross-arm state copy outside paired initialization")
                origin = self.origins[ref]
            identity_arm = "paired" if row["global_proposal"] == -1 else row["arm"]
            signature = canonical([identity_arm, row["start"], coordinates(row), state_fields(row)])
            if signature in seen:
                need(ref is not None and origin == seen[signature], "duplicate role omits its earlier copy origin")
            else:
                seen[signature] = origin
            self.ids[row["state_id"]] = row
            self.origins[row["state_id"]] = origin
        self.initial = {}
        initial = files["INITIAL_STATES.jsonl"]
        same(len(initial), 4, "initial state count")
        for sequence, ((arm, start), row) in enumerate(zip(ORDER, initial)):
            same((row["arm"], row["start"], row["event_sequence"], row["global_proposal"]),
                 (arm, start, sequence, -1), "paired initialization order")
            self.initial[arm, start] = row
        for start in range(2):
            self.same_origin(self.initial["primary", start], self.initial["diagnostic", start],
                             "paired initial state copy")
        working = [row for row in self.rows if row["event"] in (
            "global_improvement", "initialization_best", "initialization_final",
            "outer_immediate_B", "inner_best", "inner_final")]
        order = [ORDER.index((row["arm"], row["start"])) for row in working]
        same(order, sorted(order), "fixed trajectory execution order")
        self.history, self.history_coordinates, self.best = {}, {}, {}
        for arm, start in ORDER:
            history = [row for row in files["GLOBAL_IMPROVEMENTS.jsonl"]
                       if (row["arm"], row["start"]) == (arm, start)]
            previous = self.initial[arm, start]
            for row in history:
                need(row["global_proposal"] > previous["global_proposal"], "global-improvement coordinates regress")
                need(row["integer_score"] > previous["integer_score"], "global best did not strictly improve")
                previous = row
            self.history[arm, start], self.best[arm, start] = history, previous
            self.history_coordinates[arm, start] = [row["global_proposal"] for row in history]
        self.stages = {}
        same(len(files["PRIMARY_STAGES.jsonl"]), 1204, "primary stage witness count")
        expected_stages = []
        for start in range(2):
            expected_stages += [(start, "initialization_best", None), (start, "initialization_final", None)]
            for block in range(200):
                expected_stages += [(start, event, block) for event in ("outer_immediate_B", "inner_best", "inner_final")]
        for row, (start, event, stage_block) in zip(files["PRIMARY_STAGES.jsonl"], expected_stages):
            same((row["arm"], row["start"], row["event"]), ("primary", start, event), "primary stage order")
            if stage_block is None:
                need(-1 <= row["global_proposal"] < 18000 and row["block"] is None,
                     "initialization stage has an outer coordinate")
            else:
                same(row["block"], stage_block, "primary stage block")
            self.stages[start, stage_block, event] = row
        finals = files["FINAL_STATES.jsonl"]
        same(len(finals), 10, "final state count")
        self.final_best, self.final_current, self.winners = {}, {}, {}
        for pos, (arm, start) in enumerate(ORDER):
            best, final = finals[2 * pos:2 * pos + 2]
            same((best["arm"], best["start"], best["event"]), (arm, start, "final_start_best"), "final best role")
            same((final["arm"], final["start"], final["event"]), (arm, start, "final_start_state"), "final current role")
            self.same_origin(best, self.best[arm, start], "final first-on-tie global best")
            need(final["integer_score"] <= best["integer_score"], "final current exceeds retained best")
            need(final["global_proposal"] >= best["global_proposal"], "final current predates accepted global best")
            self.final_best[arm, start], self.final_current[arm, start] = best, final
        self.nominations = {}
        for pos, arm in enumerate(ARMS):
            nom = nomination([self.final_best[arm, start] for start in range(2)])
            winner = finals[8 + pos]
            same((winner["arm"], winner["start"], winner["event"]),
                 (arm, nom["winner_start"], "arm_winner"), "arm winner role")
            self.same_origin(winner, self.final_best[arm, nom["winner_start"]], "arm winner best/tie copy")
            self.winners[arm], self.nominations[arm] = winner, nom
        # Every saved score is bounded by the strict-improvement history at its
        # actual origin coordinate; this checks omissions visible in saved data.
        # It cannot detect an unsaved transient improvement, which is disclosed.
        for row in self.rows:
            best = self.best_at(row["arm"], row["start"], row["global_proposal"] + 1)
            need(row["integer_score"] <= best["integer_score"], "saved improvement missing from strict history")

    def same_origin(self, first, second, label):
        same(state_fields(first), state_fields(second), label + " state")
        same(coordinates(first), coordinates(second), label + " coordinates")
        need(self.origins[first["state_id"]] == self.origins[second["state_id"]], label + " origin chain differs")

    def best_at(self, arm, start, exclusive_proposal):
        index = bisect_left(self.history_coordinates[arm, start], exclusive_proposal) - 1
        return self.initial[arm, start] if index < 0 else self.history[arm, start][index]

    def ref(self, value, arm, start, before_sequence=None):
        keys(value, ("state_id", "integer_score"), "outer state reference")
        ident = value["state_id"]
        need(type(ident) is str and ident in self.ids, "outer state reference does not exist")
        row = self.ids[ident]
        same((row["arm"], row["start"]), (arm, start), "outer reference trajectory")
        same(value["integer_score"], row["integer_score"], "outer reference score")
        if before_sequence is not None:
            need(row["event_sequence"] < before_sequence, "outer pre-reference points forward")
        return row

    def verify_initials(self, reproduced):
        for start in range(2):
            A, B, constant, starts = reproduced["initials"][start]
            expected = state_from_key(self.challenge, A, B, constant, starts, self.table)
            for arm in ARMS:
                same(state_fields(self.initial[arm, start]), expected, "independently reconstructed paired initial state")

    def verify_primary_boundaries(self, outer_rows, reproduced):
        """All outer transitions use exact saved values and independent words.

        Adapter-specific numeric counters/timings are checked by recount.py.
        This function owns the complete cipher-state and reference-chain check.
        """
        same(len(outer_rows), 400, "outer decision count")
        accepted_counts = [0, 0]
        for start in range(2):
            init_best = self.stages[start, None, "initialization_best"]
            init_final = self.stages[start, None, "initialization_final"]
            self.same_origin(init_best, self.best_at("primary", start, 18000), "initialization best")
            need(init_final["integer_score"] <= init_best["integer_score"]
                 and init_final["global_proposal"] >= init_best["global_proposal"], "initialization final/best order")
            initial_B = self.initial["primary", start]["B"]
            for row in [init_best, init_final] + self.history["primary", start]:
                if row["global_proposal"] < 18000:
                    same(row["B"], initial_B, "B changed during fixed-B initialization")
            current = init_best
            for block in range(200):
                saved = outer_rows[200 * start + block]
                same((saved["case"], saved["start"], saved["block"]),
                     (self.challenge["id"], start, block), "outer decision order")
                immediate = self.stages[start, block, "outer_immediate_B"]
                best = self.stages[start, block, "inner_best"]
                final = self.stages[start, block, "inner_final"]
                refs = {role: self.ref(saved[role], "primary", start,
                                     immediate["event_sequence"] if role.startswith("pre_") else final["event_sequence"] + 1)
                        for role in ROLES}
                same(saved["pre_current"], {"state_id": current["state_id"], "integer_score": current["integer_score"]},
                     "exact outer pre-current reference chain")
                self.same_origin(refs["pre_current"], current, "outer current boundary")
                self.same_origin(refs["pre_global_best"], self.best_at("primary", start, 18000 + 991 * block),
                                 "outer pre-global-best boundary")
                for role, row in (("immediate", immediate), ("inner_best", best), ("inner_final", final)):
                    same(saved[role]["state_id"], row["state_id"], "outer named stage reference")
                expected = reproduced["blocks"][start, block]
                same(saved["swap"], {"u": expected["u"], "v": expected["v"]}, "outer swap draw")
                same(saved["acceptance_word"], expected["word"], "outer acceptance word")
                same(saved["temperature"], outer_temperature(start, block), "outer temperature")
                begin = 18000 + 991 * block
                end = begin + 990
                same(immediate["global_proposal"], begin, "immediate B coordinate")
                expected_state = immediate_b_state(current, expected["u"], expected["v"], self.challenge, self.table)
                same(state_fields(immediate), expected_state, "literal immediate B state")
                history = [row for row in self.history["primary", start] if begin <= row["global_proposal"] <= end]
                for row in [best, final] + history:
                    need(begin <= row["global_proposal"] <= end, "inner state leaves its block")
                    same(row["B"], immediate["B"], "B changed during conditional inner work")
                    if row["global_proposal"] == begin:
                        self.same_origin(row, immediate, "immediate-B copy")
                observed = [immediate, final] + history
                need(best["integer_score"] >= max(row["integer_score"] for row in observed), "inner best misses a saved improvement")
                for row in observed:
                    if row["integer_score"] == best["integer_score"]:
                        need(best["global_proposal"] <= row["global_proposal"], "inner best violates first-on-tie order")
                need(final["global_proposal"] >= best["global_proposal"], "inner final predates accepted inner best")
                decision = accepted(current["integer_score"], best["integer_score"], expected["word"], outer_temperature(start, block))
                same(saved["accepted"], decision, "independent outer acceptance decision")
                accepted_counts[start] += int(decision)
                next_current = best if decision else current
                same(saved["post_current"], {"state_id": next_current["state_id"], "integer_score": next_current["integer_score"]},
                     "exact outer post-current reference")
                self.same_origin(refs["post_current"], next_current, "outer post-current acceptance/rollback")
                self.same_origin(refs["post_global_best"], self.best_at("primary", start, end + 1),
                                 "outer post-global-best boundary")
                current = refs["post_current"]
            self.same_origin(self.final_current["primary", start], current, "final outer current")
        return accepted_counts

    def counts(self):
        return {"full_state_rows": len(self.rows), "mandatory_full_state_rows": 1218,
                "global_improvements": len(self.files["GLOBAL_IMPROVEMENTS.jsonl"]),
                "initial_rows": 4, "primary_stage_rows": 1204, "final_rows": 10,
                "outer_decisions": 400, "positions_per_witness": 97}
