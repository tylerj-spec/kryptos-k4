#!/usr/bin/env python3
"""Artificial adapter/resource checks only; never a registered case or model."""
import copy
import hashlib
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import protocol3 as p
import controls3 as controls
import evaluate3 as evaluation
import freeze3 as freeze
import jobs3 as jobs
import search3 as search
from retention3 import CaseWriter, MemoryEvidence, RetentionLimit, FULL_FILES


class ScriptedAcceptance(p.Stream):
    """Toy adapter fixture: consume real words, return explicit artificial ones."""
    def word(self):
        value = super().word()
        if self.domain.endswith("/outer-accept"):
            return 0 if self.words_consumed == 1 else 2**32-1
        if self.domain.endswith("/accept") or self.domain.endswith("/initial-accept"):
            return 0
        return value


class ScriptedScores(search.Engine):
    """Toy score ordering tests control flow, not language-model correctness."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.before_proposal = []

    def proposal(self, current, kind, u, v, global_index, block, local):
        self.before_proposal.append((self.coordinates["arm"], self.coordinates["start"], block, local,
                                     current.state.clone(), current.record_id))
        trial = super().proposal(current, kind, u, v, global_index, block, local)
        if self.coordinates["arm"] == "diagnostic":
            score = 200000 + global_index
        elif block is None:
            score = 200000 if local == 0 else 100000
        elif block == 0:
            score = 199999 if local == -1 else 199998-local
        else:
            score = -1000000000 if local == -1 else -1000000001-local
        trial.state.integer_score = score
        return trial


class Engineering(unittest.TestCase):
    def setUp(self):
        # Any accidental registered artifact access is a test failure. Subprocess
        # resource tests execute only fixed Python sleep/pass strings below.
        def forbidden(*args, **kwargs):
            raise AssertionError("registered artifact or Git access forbidden in artificial QA")
        self.original_load_challenges = p.load_challenges
        for module, name in ((p,"load_challenges"),(p,"blob"),(p,"git"),
                             (search.kernel,"load_model"),(controls.reference,"load_scores")):
            manager = patch.object(module,name,side_effect=forbidden)
            manager.start()
            self.addCleanup(manager.stop)

    def setup_toy(self, lag=3, signs=(1,-1)):
        row = controls.toy_row(lag,*signs)
        ctx = search.kernel.Context.create(row["ciphertext"],lag,*signs)
        model = controls.toy_model()
        return row,ctx,model

    def toy_point(self, ctx, model):
        return search.Point(search.kernel.make_state(ctx,p.AZ,list(range(26)),3,[5]*ctx.L,model))

    def test_20_setting_literal_controls_before_acceptance(self):
        receipt = controls.run_controls()
        self.assertEqual(receipt["counts"],p.CONTROL_COUNTS)
        self.assertEqual(receipt["proposal_types"],[3840,240,200,200])
        self.assertEqual(receipt["registered_case_reads"],0)
        self.assertEqual(receipt["registered_model_reads"],0)

    def test_counter_stream_rejection_and_boundary_receipts(self):
        domain = "ARTIFICIAL/word-boundary"
        rng = p.Stream(domain)
        expected = []
        for counter in (0,1):
            raw = hashlib.sha256(b"R106-P2-DEV-v2\0"+domain.encode()+b"\0"+counter.to_bytes(8,"big")).digest()
            expected.extend(int.from_bytes(raw[i:i+4],"big") for i in range(0,32,4))
        self.assertEqual([rng.word() for _ in range(9)],expected[:9])
        self.assertEqual(rng.record(),{"domain":domain,"words_consumed":9,"blocks_generated":2,"buffer_position":1})
        rng = p.Stream("ARTIFICIAL/rejection")
        with patch.object(rng,"word",side_effect=[2**32-1,52]) as draw:
            self.assertEqual(rng.below(26),0)
            self.assertEqual(draw.call_count,2)
        for value in (0,True,2**32+1):
            with self.assertRaises(p.Failure):
                rng.below(value)
        streams = p.Streams()
        streams.new("one")
        with self.assertRaises(p.Failure):
            streams.new("one")

    def test_temperature_endpoints_and_acceptance_ties(self):
        for t0 in (3.5,30.0):
            for count in (200,990,18000,216200):
                self.assertEqual(p.linear(t0,0,count),t0)
                self.assertEqual(p.linear(t0,count-1,count),.05)
        self.assertTrue(p.accept(100,100,2**32-1,.05))
        self.assertTrue(p.accept(100,99,0,3.5))
        self.assertFalse(p.accept(100,-1000000000,2**32-1,3.5))
        for args in ((3.5,-1,200),(3.5,200,200),(3.5,0,1)):
            with self.assertRaises(p.Failure):
                p.linear(*args)

    def test_accepted_worse_warm_start_rejection_and_inner_best(self):
        row,ctx,model = self.setup_toy()
        evidence = MemoryEvidence(row["id"],ctx)
        with patch.object(p,"Stream",ScriptedAcceptance):
            engine = ScriptedScores(row,model,evidence,search.Schedule(2,2,2,2))
            result = engine.run()
        saved = {r["state_id"]:r for name in FULL_FILES for r in evidence.documents[name]}
        blocks = evidence.documents["OUTER_BLOCKS.jsonl"]
        for start in range(2):
            first,second = blocks[2*start:2*start+2]
            self.assertTrue(first["accepted"])
            self.assertEqual(first["pre_current"]["integer_score"],200000)
            self.assertEqual(first["post_current"]["integer_score"],199999)
            self.assertEqual(first["post_global_best"]["integer_score"],200000)
            self.assertEqual(first["inner_best"]["integer_score"],first["immediate"]["integer_score"])
            self.assertLess(first["inner_final"]["integer_score"],first["inner_best"]["integer_score"])
            self.assertEqual(second["pre_current"],first["post_current"])
            self.assertFalse(second["accepted"])
            self.assertEqual(second["post_current"],second["pre_current"])
            before = next(x[4] for x in engine.before_proposal if x[:4] == ("primary",start,1,-1))
            record = before.record(ctx)
            self.assertEqual({k:record[k] for k in p.STATE_FIELDS},
                             {k:saved[first["post_current"]["state_id"]][k] for k in p.STATE_FIELDS})
            self.assertEqual(saved[first["inner_best"]["state_id"]]["local_proposal"],-1)
        self.assertEqual(result["counts"]["outer_decisions"],4)
        self.assertEqual(result["counts"]["outer_accepted"],2)
        self.assertEqual(result["counts"]["kernel_proposals"],result["counts"]["acceptance_words"])

    def test_ties_keep_first_best_and_words_ignore_acceptance_branch(self):
        row,ctx,model = self.setup_toy()
        output = []
        for scores in (model*0,model):
            evidence = MemoryEvidence(row["id"],ctx)
            result = search.Engine(row,scores,evidence,controls.TOY).run()
            output.append((result,evidence))
        tied,evidence = output[0]
        self.assertEqual(tied["counts"]["global_improvements"],0)
        self.assertEqual(tied["counts"]["proposal_types"],tied["counts"]["accepted_types"])
        self.assertEqual(tied["streams"],output[1][0]["streams"])
        self.assertEqual(tied["counts"]["acceptance_words"],output[1][0]["counts"]["acceptance_words"])
        saved = {r["state_id"]:r for name in FULL_FILES for r in evidence.documents[name]}
        for arm in ("primary","diagnostic"):
            self.assertEqual(tied["arms"][arm]["winner_start"],0)
            self.assertEqual(saved[tied["arms"][arm]["best_state"]["state_id"]]["global_proposal"],-1)
        for row in evidence.documents["OUTER_BLOCKS.jsonl"]:
            self.assertEqual(saved[row["inner_best"]["state_id"]]["global_proposal"],saved[row["immediate"]["state_id"]]["global_proposal"])

    def test_clone_and_rejected_kernel_proposals_preserve_every_cache(self):
        _,ctx,model = self.setup_toy()
        point = self.toy_point(ctx,model)
        before = point.state.record(ctx)
        for kind,u,v in ((0,0,1),(1,2,3),(2,0,9),(3,1,11)):
            trial = search.Point(search.kernel.propose(ctx,point.state,kind,u,v,model))
            self.assertIs(search.choose_outer(point,trial,False),point)
            self.assertIs(search.choose_outer(point,trial,True),trial)
            for name in ("A","b","starts","ranks","plaintext","primer"):
                getattr(trial.state,name)[0] = (int(getattr(trial.state,name)[0])+1)%26
            self.assertEqual(point.state.record(ctx),before)
        clone = point.state.clone()
        for name in ("A","b","starts","ranks","plaintext","primer"):
            getattr(clone,name)[0] = (int(getattr(clone,name)[0])+1)%26
        self.assertEqual(point.state.record(ctx),before)

    def test_copy_references_bind_coordinates_and_all_state_fields(self):
        row,ctx,model = self.setup_toy()
        evidence = MemoryEvidence(row["id"],ctx)
        point = self.toy_point(ctx,model)
        evidence.save(point,"primary",0,"initial")
        copied = search.Point(point.state.clone(),0,None,0,point.record_id)
        with self.assertRaises(p.Failure):
            evidence.save(copied,"primary",0,"final_start_state")
        copied = search.Point(point.state.clone(),record_id=point.record_id)
        copied.state.c = (copied.state.c+1)%26
        with self.assertRaises(p.Failure):
            evidence.save(copied,"primary",0,"final_start_state")
        self.assertEqual(len(evidence.saved),1)

    def test_full_pending_witness_and_counters_survive_row_cap(self):
        row,ctx,model = self.setup_toy()
        with tempfile.TemporaryDirectory(prefix="r106-v2-artificial-") as directory:
            writer = CaseWriter(directory,row["id"],ctx,ordinary_rows=1)
            writer.failure_counters = lambda: {"ARTIFICIAL_complete_counter":7}
            try:
                first = self.toy_point(ctx,model)
                writer.save(first,"primary",0,"initial")
                pending = search.Point(first.state.clone(),0,None,0)
                with self.assertRaises(RetentionLimit):
                    writer.save(pending,"primary",0,"global_improvement")
                receipt = p.parse((Path(directory)/"RETENTION_LIMIT_FAILURE.json").read_bytes())
                self.assertEqual(receipt["complete_failure_counters"],{"ARTIFICIAL_complete_counter":7})
                self.assertEqual(set(receipt["pending_record"]["record"]),set(p.STATE_FIELDS+p.META_FIELDS))
                self.assertEqual(receipt["pending_record"]["record"]["state_id"],row["id"]+":E000001")
                self.assertEqual(receipt["output_accounting"]["full_state_rows"],2)
                self.assertEqual(receipt["output_accounting"]["reserved_full_state_rows"],1)
                self.assertEqual(receipt["output_accounting"]["worker_serialized_bytes"],
                                 sum(f.stat().st_size for f in Path(directory).iterdir()))
                self.assertFalse((Path(directory)/"CASE_RESULT.json").exists())
            finally:
                writer.close()

    def test_pending_json_survives_byte_cap_without_truncation(self):
        row,ctx,_ = self.setup_toy()
        with tempfile.TemporaryDirectory(prefix="r106-v2-artificial-") as directory:
            writer = CaseWriter(directory,row["id"],ctx,ordinary_bytes=100)
            try:
                writer.json("CASE_STARTED.json",{"ARTIFICIAL":"A"*30})
                pending = {"ARTIFICIAL":"B"*150}
                with self.assertRaises(RetentionLimit):
                    writer.json("PROGRESS.json",pending)
                receipt = p.parse((Path(directory)/"RETENTION_LIMIT_FAILURE.json").read_bytes())
                self.assertEqual(receipt["pending_record"]["record"],pending)
                self.assertFalse(receipt["pending_record"]["is_full_state"])
                self.assertEqual(receipt["output_accounting"]["reserved_full_state_rows"],0)
                self.assertFalse((Path(directory)/"PROGRESS.json").exists())
            finally:
                writer.close()

    def test_artificial_disk_run_self_accounting_and_active_snapshots(self):
        row,ctx,model = self.setup_toy()
        with tempfile.TemporaryDirectory(prefix="r106-v2-artificial-") as directory:
            writer = CaseWriter(directory,row["id"],ctx)
            try:
                writer.json("CASE_STARTED.json",{"ARTIFICIAL":True})
                result = search.Engine(row,model,writer,controls.TOY).run()
                result = writer.finish(result)
            finally:
                writer.close()
            actual = p.parse((Path(directory)/"CASE_RESULT.json").read_bytes())
            self.assertEqual(result,actual)
            accounting = actual["output_accounting"]
            self.assertEqual(accounting["worker_serialized_bytes"],sum(accounting["bytes_by_file"].values()))
            self.assertEqual(accounting["write_calls"],sum(accounting["writes_by_file"].values()))
            self.assertEqual(accounting["writes_by_file"]["PROGRESS.json"],10)
            self.assertGreater(accounting["bytes_by_file"]["PROGRESS.json"],(Path(directory)/"PROGRESS.json").stat().st_size)
            self.assertEqual(accounting["bytes_by_file"]["CASE_RESULT.json"],(Path(directory)/"CASE_RESULT.json").stat().st_size)
            progress = p.parse((Path(directory)/"PROGRESS.json").read_bytes())
            self.assertEqual(progress["active_streams"],{})
            self.assertEqual(progress["completed_trajectories"],4)

    def test_external_watchdog_reaps_same_group_and_preserves_failure(self):
        with tempfile.TemporaryDirectory(prefix="r106-v2-artificial-") as directory:
            out = Path(directory)/"ARTIFICIAL_TIMEOUT"
            command = [sys.executable,"-B","-I","-c","import time; time.sleep(5)"]
            completion = jobs.supervised_worker(command,out,wall=.1,cpu=1,engineering=True)
            resource = p.parse((out/"RESOURCES.json").read_bytes())
            self.assertEqual(completion["status"],"INCOMPLETE")
            self.assertEqual(resource["reason"],"case wall ceiling reached")
            self.assertEqual(resource["observed_pgids"],[os.getpgrp()])
            self.assertIsNone(resource["worker_output_accounting"])
            self.assertEqual(resource["resource_serialized_bytes"],(out/"RESOURCES.json").stat().st_size)
            self.assertNotIn(resource["worker_pid"],jobs.proc_table())
            self.assertGreaterEqual(completion["wall_seconds_including_resource_write"],resource["wall_seconds_before_receipt_write"])

    def test_external_success_clock_includes_resource_serialization(self):
        with tempfile.TemporaryDirectory(prefix="r106-v2-artificial-") as directory:
            out = Path(directory)/"ARTIFICIAL_PASS"
            completion = jobs.supervised_worker([sys.executable,"-B","-I","-c","pass"],out,wall=2,cpu=1,engineering=True)
            resource = p.parse((out/"RESOURCES.json").read_bytes())
            self.assertEqual(completion["status"],"COMPLETE")
            self.assertEqual(completion["resource_sha256"],p.sha((out/"RESOURCES.json").read_bytes()))
            self.assertGreaterEqual(completion["wall_seconds_including_resource_write"],resource["wall_seconds_before_receipt_write"])
            self.assertGreaterEqual(completion["cpu_seconds_including_resource_write"],resource["cpu_seconds_before_receipt_write"])

    def test_missing_or_unapproved_readiness_refuses_before_data(self):
        with tempfile.TemporaryDirectory(prefix="r106-v2-artificial-") as directory:
            here = Path(directory)
            with patch.object(p,"HERE",here):
                with self.assertRaises(FileNotFoundError):
                    p.check_readiness(here/"RUN_READINESS.json","0"*40,"joint")
                p.write_once(here/"RUN_READINESS.json",p.encode({"status":"ARTIFICIAL_NOT_APPROVED"}))
                with self.assertRaises(p.Failure):
                    p.check_readiness(here/"RUN_READINESS.json","0"*40,"joint")

    def test_changed_challenge_bytes_refuse_before_parsing(self):
        with tempfile.TemporaryDirectory(prefix="r106-v2-artificial-") as directory:
            root = Path(directory)
            name = "ARTIFICIAL_CHALLENGE.json"
            p.write_once(root/name,b"{ARTIFICIAL_CHANGED_NOT_JSON")
            with patch.object(p,"ROOT",root),patch.object(p,"CHALLENGE_PATH",name), \
                 patch.object(p,"CHALLENGE_SHA",p.sha(b"ARTIFICIAL_ORIGINAL_BYTES")), \
                 patch.object(p,"parse",side_effect=AssertionError("must refuse before parsing")) as parse:
                with self.assertRaisesRegex(p.Failure,"fixed challenge bytes differ"):
                    self.original_load_challenges()
                parse.assert_not_called()

    def test_changed_source_pin_refuses_before_challenge_or_scoring(self):
        with tempfile.TemporaryDirectory(prefix="r106-v2-artificial-") as directory:
            root = Path(directory)
            here = root/"r106"/"phase2_v2"
            artifact = "ARTIFICIAL_SOURCE.py"
            p.write_once(root/artifact,b"ARTIFICIAL_CHANGED_SOURCE")
            p.write_once(here/"SOURCE.sha256",(p.sha(b"ARTIFICIAL_ORIGINAL_SOURCE")+"  "+artifact+"\n").encode())
            parent_pid,pgid = 1234,4321
            parent_command = b"\0".join(s.encode() for s in (sys.executable,str(here/"jobs3.py"),"--run","joint"))
            original_read = Path.read_bytes
            def artificial_read(path):
                if path == Path(f"/proc/{parent_pid}/cmdline"):
                    return parent_command
                if root in path.parents:
                    return original_read(path)
                raise AssertionError("only artificial files may be read")
            with patch.object(jobs,"HERE",here),patch.object(p,"ROOT",root), \
                 patch.object(p,"SOURCE_FILES",{artifact}),patch.object(Path,"read_bytes",artificial_read), \
                 patch.object(jobs.os,"getppid",return_value=parent_pid), \
                 patch.object(jobs.os,"getpgrp",return_value=pgid),patch.object(jobs.os,"getpgid",return_value=pgid), \
                 patch.object(p,"load_challenges",side_effect=AssertionError("challenge read forbidden")) as inputs, \
                 patch.object(search.kernel,"load_model",side_effect=AssertionError("model read forbidden")) as model:
                with self.assertRaisesRegex(p.Failure,"source changed before case"):
                    jobs.worker(SimpleNamespace(parent_pid=parent_pid,parent_pgid=pgid,case="ARTIFICIAL"))
                inputs.assert_not_called()
                model.assert_not_called()

    def test_failed_preflight_without_directory_can_freeze_receipts_only(self):
        with tempfile.TemporaryDirectory(prefix="r106-v2-artificial-") as directory:
            here = Path(directory)
            p.write_once(here/"joint_ATTEMPT.json",p.encode({"ARTIFICIAL":True}))
            p.write_once(here/"joint_resources.json",p.encode({"status":"INCOMPLETE"}))
            with patch.object(freeze,"HERE",here):
                self.assertEqual(freeze.output_paths("joint"),{p.BASE+"joint_ATTEMPT.json",p.BASE+"joint_resources.json"})
                p.atomic(here/"joint_resources.json",p.encode({"status":"COMPLETE"}))
                with self.assertRaises(p.Failure):
                    freeze.output_paths("joint")

    def test_resource_failure_overrides_complete_result(self):
        budget = {k:v for k,v in p.BUDGETS["joint"].items() if k != "max_retries"}
        row = {"wrapper":"audit/run_bounded_agg.py","budget":budget,"status":"COMPLETE","exit_code":0,
               "reason":None,"samples":1,"wall_seconds":1,"cpu_seconds":1,"aggregate_peak_rss_mb":10}
        self.assertTrue(freeze.resource_complete(row,"joint"))
        for change in ({"status":"INCOMPLETE"},{"wall_seconds":1801},{"cpu_seconds":1801},{"samples":0},{"aggregate_peak_rss_mb":2049}):
            self.assertFalse(freeze.resource_complete({**row,**change},"joint"))

    def test_diagnostic_success_cannot_rescue_primary_or_nomination(self):
        reports = []
        for i in range(25):
            kind = "positive" if i < 10 else "uniform" if i < 15 else "shuffled" if i < 20 else "reset_rival"
            reports.append({"case":f"ARTIFICIAL_{i}","name":f"ARTIFICIAL_{i}","class":kind,"L":i//2+1 if i < 10 else 1,
                            "primary":{"matches":0 if kind not in ("uniform","shuffled") else None,"nominated":False},
                            "diagnostic":{"matches":97 if kind not in ("uniform","shuffled") else None,"nominated":True}})
        self.assertEqual(evaluation.decision(reports)["development_verdict"],"DEV_NO_POWER_V2")
        for i in (0,2,4,6,8,9):
            reports[i]["primary"] = {"matches":97 if i in (0,2) else 90,"nominated":i in (0,2,4,6)}
        self.assertEqual(evaluation.decision(reports)["development_verdict"],"DEV_PASS_V2")
        reports[10]["primary"]["nominated"] = True
        self.assertEqual(evaluation.decision(reports)["development_verdict"],"RECOVERY_PASS_VALIDATION_BLOCKED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
