"""Post-freeze literal-witness and recovery evaluation, never an optimizer."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import protocol2 as p
from freeze2 import FrozenBundle, require_complete, frozen_truth
sys.path.insert(0, str(p.PHASE1))
import reference106 as ref

FIELDS = ("A", "B", "b", "c", "starts", "primer", "ranks", "plaintext", "integer_score", "L", "s1", "s2")


def matching(a, b):
    p.need(len(a) == len(b) == 97, "match endpoint requires all 97 positions")
    return sum(x == y for x, y in zip(a, b))


def check_case_resource(row):
    p.need(row["budget"] == {"max_wall_seconds": 60.0, "max_cpu_seconds": 60, "max_ram_mb": 2048}, "case budget differs")
    p.need(row["status"] == "COMPLETE" and row["exit_code"] == 0 and row["reason"] is None, "case resource failure")
    p.need(0 <= row["wall_seconds"] <= 60 and 0 <= row["cpu_seconds"] <= 60 and
           0 <= row["aggregate_peak_rss_mb"] <= 2048 and 0 <= row["wait4_peak_rss_mb"] <= 2048 and
           row["samples"] > 0, "case cap exceeded")
    p.need(row["observed_pgids"] == [row["expected_pgid"]] and not row["unexpected_descendants"] and
           row["cleanup"] == "DIRECT_CHILD_REAPED_NO_EXPECTED_DESCENDANTS" and
           row["workers"] == row["numerical_threads"] == 1 and row["retries"] == 0, "case accounting/cleanup differs")


def compare_states(a, b):
    p.need(all(a[k] == b[k] for k in FIELDS), "retained/final state differs")


def check_state(state, row, scores):
    p.need(state["case"] == row["id"] and all(state[k] == row[k] for k in ("L", "s1", "s2")), "state case/parameters differ")
    return ref.witness(row["ciphertext"], state, scores)


def independent_stream_counts(row, start, stats):
    # Recount draws without constructing/scoring any proposal or inspecting truth.
    names = p.domains(row["id"], start)
    initial = p.CounterStream(names["initial"])
    A, B = initial.alphabet(), initial.alphabet()
    c = initial.randbelow(26)
    starts = [initial.randbelow(26) for _ in range(row["L"])]
    proposal, acceptance = p.CounterStream(names["proposal"]), p.CounterStream(names["acceptance"])
    for t in range(25000):
        slot = t % 20
        if slot < 18:
            proposal.randbelow(26)
            proposal.randbelow(25)
        elif slot == 18:
            proposal.randbelow(25)
        else:
            proposal.randbelow(row["L"])
            proposal.randbelow(25)
        acceptance.word()
    p.need(stats["streams"] == {"initial": initial.record(), "proposal": proposal.record(),
                               "acceptance": acceptance.record()}, "stream counters differ")
    return A, B, c, starts


def check_truth(rows, cases):
    p.need(len(rows) == 25 and [r["id"] for r in rows] == [r["id"] for r in cases], "truth case order differs")
    counts = {name: 0 for name in ("positive", "uniform", "shuffled", "reset_rival")}
    for truth, row in zip(rows, cases):
        p.need(all(truth[k] == row[k] for k in ("id", "ciphertext", "L", "s1", "s2")), "truth/challenge mismatch")
        cls = truth["class"]
        p.need(cls in counts, "truth class outside registration")
        counts[cls] += 1
        if cls == "positive":
            back = ref.encrypt(truth["plaintext"], truth["A"], truth["B"], truth["L"], truth["s1"], truth["s2"], truth["c"], truth["primer"])
            p.need(back == row["ciphertext"], "positive construction witness differs")
        elif cls == "uniform":
            p.need(truth["plaintext"] is None, "uniform decoy cannot have nominated truth")
        elif cls == "shuffled":
            base = ref.encrypt(truth["base_plaintext"], truth["A"], truth["B"], truth["L"], truth["s1"], truth["s2"], truth["c"], truth["primer"])
            p.need(base == truth["unshuffled_ciphertext"] and sorted(truth["route"]) == list(range(97)), "shuffled construction differs")
            p.need("".join(base[i] for i in truth["route"]) == row["ciphertext"] and truth["plaintext"] is None, "shuffled route differs")
        else:
            # Separately express the two-segment inverse; no builder helper import.
            L, ranks = truth["L"], []
            for i, ch in enumerate(row["ciphertext"]):
                if i < L:
                    term = truth["primer"][i]
                elif i in range(48, 48 + L):
                    term = truth["reset_primer"][i - 48]
                else:
                    term = truth["s2"] * ranks[i - L] + truth["c"]
                ranks.append((truth["s1"] * (truth["B"].index(ch) - term)) % 26)
            p.need("".join(truth["A"][x] for x in ranks) == truth["plaintext"], "rival inverse witness differs")
            for j, d in enumerate(truth["reset_deltas"]):
                p.need(1 <= d <= 25 and truth["reset_primer"][j] ==
                       (truth["s2"] * ranks[48 + j - L] + truth["c"] + d) % 26, "rival reset discrepancy differs")
    p.need(counts == {"positive": 10, "uniform": 5, "shuffled": 5, "reset_rival": 5}, "class counts differ")


def evaluate(out, joint_revision, baseline_revision, provenance):
    p.need(joint_revision is not None and baseline_revision is not None, "both answer freezes required before evaluation")
    joint, baseline = FrozenBundle(joint_revision, "joint"), FrozenBundle(baseline_revision, "baseline")
    joint_result = require_complete(joint, provenance)
    baseline_result = require_complete(baseline, provenance)
    p.ancestor(joint.commit, baseline.commit)
    p.need(joint.commit != baseline.commit and baseline_result["joint_answer_freeze"] == joint.commit and
           baseline_result["joint_manifest_sha256"] == joint.manifest_sha256, "baseline freeze chronology differs")
    cases = p.load_challenges()
    truth = frozen_truth(provenance["source_commit"])
    check_truth(truth["cases"], cases)
    truth_by_id = {r["id"]: r for r in truth["cases"]}
    scores = ref.load_scores(p.MODEL_PATH)
    controls = joint.read("CONTROLS.json")
    p.need(controls == joint_result["controls"] and controls["status"] == "PASS" and
           controls["reference_sha256"] == p.REFERENCE_SHA256 and controls["kernel_sha256"] == p.KERNEL_SHA256 and
           controls["model_sha256"] == p.MODEL_SHA256 and controls["proposal_types"] == [1280, 160, 80, 80],
           "mandatory control receipt differs")
    p.need(controls["counts"] == {"lag_sign_settings": 20, "initial_states": 80, "proposals": 1600, "independent_scores": 1600,
                                  "acceptance_decisions": 1600, "retained_state_checks": 1600, "complete_witnesses": 160,
                                  "corrupt_witness_rejections": 80, "invalid_boundary_rejections": 40}, "mandatory control totals differ")
    reports, all_states, total_history = [], [], 0
    expected_proposals = [80000, 10000, 5000, 5000]
    for row in cases:
        ident = row["id"]
        result = joint.read(f"{ident}/CASE_RESULT.json")
        final = joint.read(f"{ident}/FINAL_STATES.json")
        history = [json.loads(line) for line in joint.raw(f"{ident}/IMPROVEMENTS.jsonl").decode().splitlines()]
        resource = joint.read(f"{ident}/RESOURCES.json")
        check_case_resource(resource)
        started = joint.read(f"{ident}/CASE_STARTED.json")
        p.need(started["pgid"] == resource["expected_pgid"] == joint.read("STARTED.json")["pgid"] and
               started["worker_pid"] == resource["worker_pid"], "case process identity differs")
        p.need(len(final) == 9 and len(result["starts"]) == 4 and result["case"] == ident and result["status"] == "COMPLETE", "case schema incomplete")
        p.need(result["counters"]["completed_proposals"] == 100000 and
               result["counters"]["proposal_types"] == expected_proposals and result["S105_calls"] == 0, "case total work differs")
        p.need(result["counters"]["status"] == "COMPLETE" and result["counters"]["completed_starts"] == 4 and
               result["counters"]["final_states"] == 9 and result["counters"]["active_start"] == 3 and
               result["counters"]["local_proposal"] == 24999 and result["model_sha256"] == p.MODEL_SHA256 and
               0 <= result["worker_solve_seconds"] <= resource["wall_seconds"], "case final progress/model/timing differs")
        p.need(joint.read(f"{ident}/PROGRESS.json") == result["counters"], "final case progress differs")
        for state in history + final:
            check_state(state, row, scores)
        total_history += len(history)
        cursor, starts_report = 0, []
        bests = []
        for s in range(4):
            stats = result["starts"][s]
            p.need(stats["start"] == s and stats["T0"] == p.T0[s] and stats["proposals"] == 25000 and
                   stats["proposal_types"] == [20000, 2500, 1250, 1250], "per-start schedule differs")
            p.need(sum(stats["accepted_types"]) == stats["accepted"] and
                   len(stats["accepted_types"]) == 4 and
                   all(type(a) is int and 0 <= a <= b for a, b in zip(stats["accepted_types"], stats["proposal_types"])) and
                   0 <= stats["strict_improvements"] <= stats["accepted"], "acceptance counters invalid")
            A, B, c, chain_starts = independent_stream_counts(row, s, stats)
            p.need(cursor < len(history), "initial retained state missing")
            initial = history[cursor]
            p.need(initial["start"] == s and initial["proposal"] == -1 and initial["event"] == "initial_best", "initial retention order differs")
            p.need((initial["A"], initial["B"], initial["c"], initial["starts"]) == (A, B, c, chain_starts), "random initial state differs")
            last, improved = initial, 0
            cursor += 1
            while cursor < len(history) and history[cursor]["start"] == s:
                state = history[cursor]
                p.need(state["event"] == "strict_improvement_best" and
                       last["proposal"] < state["proposal"] < 25000 and
                       state["integer_score"] > last["integer_score"], "strict-retention order/tie rule differs")
                last, improved = state, improved + 1
                cursor += 1
            best, end = final[2 * s], final[2 * s + 1]
            p.need(best["start"] == end["start"] == s and best["event"] == "final_start_best" and
                   end["event"] == "final_start_state" and end["proposal"] == 24999, "final state ordering differs")
            compare_states(best, last)
            p.need(best["proposal"] == last["proposal"] == stats["best_proposal"] and
                   improved == stats["strict_improvements"] and
                   best["integer_score"] == stats["best_integer_score"] >= end["integer_score"] == stats["final_integer_score"], "retention result differs")
            bests.append(best)
            true_text = truth_by_id[ident]["plaintext"]
            starts_report.append({"start": s, "best_integer_score": best["integer_score"], "final_integer_score": end["integer_score"],
                                  "best_matches": matching(best["plaintext"], true_text) if true_text is not None else None,
                                  "final_matches": matching(end["plaintext"], true_text) if true_text is not None else None})
        p.need(cursor == len(history) and len(history) == result["counters"]["retained_states"], "extra/missing history")
        p.need(result["counters"]["accepted"] == sum(s["accepted"] for s in result["starts"]) and
               result["counters"]["streams"] == result["starts"][3]["streams"], "case acceptance/stream totals differ")
        winner = sorted(range(4), key=lambda s: (-bests[s]["integer_score"], s))[0]
        top = final[-1]
        p.need(top["event"] == "best_across_four_starts" and top["start"] == winner, "cross-start winner/tie differs")
        compare_states(top, bests[winner])
        agreements = [matching(top["plaintext"], state["plaintext"]) for state in bests]
        nominate = top["integer_score"] >= -4300000 and any(agreements[s] >= 90 for s in range(4) if s != winner)
        p.need(result["nomination"] == {"nominated": nominate, "winner_start": winner, "agreements_to_winner": agreements,
                                        "score_threshold_integer": -4300000, "agreement_threshold": 90}, "nomination rule differs")
        p.need(top["nomination"] == ("NOMINATED_FOR_DEVELOPMENT_REVIEW" if nominate else "NOT_NOMINATED"), "top nomination label differs")
        true_text = truth_by_id[ident]["plaintext"]
        matches = matching(top["plaintext"], true_text) if true_text is not None else None
        reports.append({"case": ident, "name": truth_by_id[ident]["name"], "class": truth_by_id[ident]["class"],
                        "L": row["L"], "integer_score": top["integer_score"], "top_matches": matches,
                        "endpoints": {str(n): matches >= n if matches is not None else None for n in (80, 90, 95, 97)},
                        "nominated": nominate, "winner_start": winner, "start_agreements": agreements,
                        "starts": starts_report, "retained_witnesses": len(history) + 9,
                        "case_resources": resource})
        all_states.extend(final)
        p.atomic_json(out / "PROGRESS.json", {"status": "RUNNING", "evaluated_cases": len(reports),
                      "verified_witnesses": total_history + 9 * len(reports)})
    p.need(all_states == joint.read("ANSWERS.json") and len(all_states) == 225, "combined answer copy differs")
    p.need(joint.read("CASE_RESULTS.json") == [joint.read(f"{r['id']}/CASE_RESULT.json") for r in cases], "combined case-result copy differs")
    p.need(joint_result["counters"] == joint.read("PROGRESS.json") and
           joint_result["counters"]["retained_states"] == total_history, "joint final counters differ")
    p.need(joint_result["counters"] == {"status": "COMPLETE", "completed_cases": 25, "completed_starts": 100,
                                       "completed_proposals": 2500000, "retained_states": total_history, "final_states": 225,
                                       "proposal_types": [2000000, 250000, 125000, 125000], "S105_calls": 0} and
           joint_result["candidate_count"] == 25 and joint_result["retained_final_state_count"] == 225, "joint totals differ")
    baseline_reports = []
    by_name = {row["name"]: row for row in truth["cases"]}
    for name in ("P00", "P09"):
        result = baseline.read(f"{name}/BASELINE_RESULT.json")
        row = by_name[name]
        state = result["state"]
        base_resource = baseline.read(f"{name}/RESOURCES.json")
        check_case_resource(base_resource)
        base_started = baseline.read(f"{name}/CASE_STARTED.json")
        p.need(base_started["pgid"] == base_resource["expected_pgid"] == baseline.read("STARTED.json")["pgid"] and
               base_started["worker_pid"] == base_resource["worker_pid"], "baseline process identity differs")
        expected_seed = int.from_bytes(hashlib.sha256((p.PREFIX.decode() + "/baseline/" + name).encode("ascii")).digest(), "big")
        p.need(result["status"] == "COMPLETE" and result["S105_calls"] == 1 and result["trace_argument"] is None and
               result["seed"] == expected_seed and result["solver_sha256"] == p.S105_SHA256 and state["B"] == row["B"], "baseline settings differ")
        supplied = baseline.read(f"{name}/BASELINE_INPUT.json")
        p.need(supplied == {**{k: row[k] for k in ("id", "ciphertext", "B", "L", "s1", "s2")},
                            "baseline_name": name, "seed": expected_seed}, "baseline input adapter differs")
        witness = check_state(state, row, scores)
        p.need(witness == result["witness"], "baseline witness copy differs")
        solver = result["solver_return"]
        p.need(state["plaintext"] == solver["plaintext"] and state["A"] == solver["A"] and
               state["starts"] == solver["offsets"] and state["c"] == solver["c"] and
               state["integer_score"] == round(solver["score"] * 10000), "baseline return/derived state differs")
        m = matching(state["plaintext"], row["plaintext"])
        joint_row = next(r for r in reports if r["name"] == name)
        baseline_reports.append({"name": name, "case": row["id"], "integer_score": state["integer_score"],
                                 "matches": m, "joint_matches": joint_row["top_matches"],
                                 "endpoints": {str(n): m >= n for n in (80, 90, 95, 97)},
                                 "interpretation": "DESCRIPTIVE_SUPPLIED_B_CONTROL_NOT_A_NEW_S105_GATE"})
    p.need(baseline.read("RESULTS.json") == [baseline.read(f"{name}/BASELINE_RESULT.json") for name in ("P00", "P09")] and
           baseline.read("PROGRESS.json") == {"status": "COMPLETE", "completed_baselines": 2, "S105_calls": 2} and
           baseline_result["S105_calls"] == 2, "baseline aggregate counts/copies differ")
    positives = [r for r in reports if r["class"] == "positive"]
    decoys = [r for r in reports if r["class"] in ("uniform", "shuffled")]
    rivals = [r for r in reports if r["class"] == "reset_rival"]
    endpoints = {str(n): sum(r["top_matches"] >= n for r in positives) for n in (80, 90, 95, 97)}
    lag_counts = {str(L): sum(r["top_matches"] >= 90 for r in positives if r["L"] == L) for L in range(1, 6)}
    recovery = endpoints["90"] >= 6 and endpoints["97"] >= 2 and min(lag_counts.values()) >= 1
    correct_nominations = sum(r["nominated"] and r["top_matches"] >= 90 for r in positives)
    wrong_nominations = sum(r["nominated"] and r["top_matches"] < 90 for r in positives)
    decoy_nominations = sum(r["nominated"] for r in decoys)
    nominated_rivals = [{"name": r["name"], "case": r["case"], "matches": r["top_matches"],
                         "interpretation": "EXACT_EQUIVALENT_PLAINTEXT" if r["top_matches"] == 97 else "PARTIAL_OR_WRONG_PLAINTEXT",
                         "written_scope_disposition": "REQUIRED_BEFORE_VALIDATION"} for r in rivals if r["nominated"]]
    admission = correct_nominations >= 4 and wrong_nominations == 0 and decoy_nominations == 0 and not nominated_rivals
    verdict = "DEV_NO_POWER_V1" if not recovery else "DEV_PASS" if admission else "RECOVERY_PASS_VALIDATION_BLOCKED"
    report = {"schema": "r106-phase2-evaluation-v1", "status": "COMPLETE", "development_verdict": verdict,
              "scope": "EXPOSED_DEVELOPMENT_ONLY_NO_TARGET_OR_CONCEALED_CERTIFICATION",
              "positive_endpoints": endpoints, "positive_90_by_lag": lag_counts, "recovery_bar_pass": recovery,
              "correct_positive_nominations_at_least90": correct_nominations, "wrong_positive_nominations_below90": wrong_nominations,
              "operational_decoy_nominations": decoy_nominations, "rivals_requiring_disposition": nominated_rivals,
              "rival_endpoints": {str(n): sum(r["top_matches"] >= n for r in rivals) for n in (80, 90, 95, 97)},
              "verified_retained_and_final_witnesses": total_history + 225, "verified_baseline_witnesses": 2,
              "registered_control_counts": controls["counts"],
              "cases": reports, "baselines": baseline_reports, "joint_freeze": joint.commit, "baseline_freeze": baseline.commit,
              "manifest_sha256": {"joint": joint.manifest_sha256, "baseline": baseline.manifest_sha256},
              "resource_status": "PENDING_EVALUATION_WRAPPER", "independent_recount": "REQUIRED_SEPARATELY",
              "replay_limit": "All saved witnesses and deterministic stream draw counts checked; transient 2.5m candidate states are not replayed or claimed saved",
              "key_interpretation": "No literal planted-key equality requirement; gauges and unused letters admit equivalent keys"}
    p.atomic_json(out / "REPORT.json", report)
    p.atomic_json(out / "PROGRESS.json", {"status": "COMPLETE", "evaluated_cases": 25,
                  "verified_witnesses": total_history + 225, "verified_baseline_witnesses": 2})
    return report
