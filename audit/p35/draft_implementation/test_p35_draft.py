#!/usr/bin/env python3
"""Bounded synthetic checks. No optimizer, K4, private truth or Git writes.

Golden examples are literal rank calculations. Cross-checks call only the
existing frozen evaluator's encrypt_claim and classifier's pure answer_one.
Mock review forms below are test data, never genuine readability judgments.
"""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import p35_pipeline as P
import p35_reference as R


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E = module("p35_original_evaluator_reference", ROOT / "audit/p33/evaluate.py")
C = module("p35_original_classifier_reference", ROOT / "audit/p33/solver/classify33.py")
CAL_RAW = (ROOT / "audit/p33/solver/CAL.json").read_bytes()
CAL = P.parse(CAL_RAW)
PLACEMENT = bytes.fromhex("2a" * 32)  # Public synthetic fixture, never a real custody seed.
PLACEMENT_B = bytes.fromhex("4c" * 32)
ROSTER = {"scope": P.SCOPE, "schema": "p35-draft-review-roster-v1",
          "builder": {"kind": "model", "identity": "MOCK_BUILDER", "version": "MOCK_ONLY"},
          "reviewers": [{"reviewer_id": name, "reviewer_version": "MOCK_ONLY", "reviewer_kind": "model",
                         "reviewer_identity": name, "different_from_builder": True,
                         "independence_basis": "Synthetic mock only; not an independent review"}
                        for name in ("MOCK_REVIEWER_A", "MOCK_REVIEWER_B")]}


def o3_claim(lag=24, alphabet="AZ", mode="VIG"):
    return {"family": "O3", "alphabet": alphabet, "mode": mode, "lag": lag, "primer": "C" * lag}


def invert_aux(ct, claim):
    """Build fixtures with the original evaluator's scalar key/route definitions.

    Thus candidate verification is checked against the other implementation,
    rather than using the new forward routine to manufacture every expectation.
    """
    full_ct = ct
    omission = claim.get("omit_index")
    if omission is not None:
        full_ct = ct[:omission] + "J" + ct[omission:]
    n = len(full_ct)
    family = claim["family"]
    if family == "D2":
        table_pt = full_ct
    else:
        a = E.resolve_alphabet(claim["alphabet"], claim.get("alphabet_word"))
        keys = E.keystream(claim, "A" * n, n)
        # Exhaustive inverse lookup through original encryptor (not new inverse).
        table_pt = "".join(next(p for p in R.AZ if E.tab(p, k, claim["mode"], a, a) == c)
                           for c, k in zip(full_ct, keys))
    if family in {"D2", "D3"}:
        permutation = list(range(n))
        for width in claim["widths"]:
            permutation = [permutation[j] for j in E.turn_order(n, width, claim["clockwise"])]
        plain = [None] * n
        for p, index in zip(table_pt, permutation):
            plain[index] = p
        full_pt = "".join(plain)
    else:
        full_pt = table_pt
    claim = copy.deepcopy(claim)
    if omission is not None:
        claim["plaintext_full"] = full_pt
        plain = full_pt[:omission] + full_pt[omission + 1:]
    else:
        plain = full_pt
    return {"family": family, "plaintext": plain, "claim": claim, "score": -8.0}


def feature_row(cid, ct, lm6):
    claims = {
        "D1": {"family": "D1", "alphabet": "AZ", "mode": "VIG", "keyword": "ABCD"},
        "D1W": {"family": "D1", "alphabet": "WORD", "alphabet_word": "EXAMPLE", "mode": "VARB", "keyword": "ABCD"},
        "D1O": {"family": "D1", "alphabet": "KA", "mode": "BEAU", "keyword": "ABCD", "omit_index": 47},
        "D2": {"family": "D2", "widths": [9, 13], "clockwise": True},
        "D3": {"family": "D3", "alphabet": "KA", "mode": "VIG", "keyword": "ABCD", "widths": [9, 13], "clockwise": False},
        "D4": {"family": "D4", "alphabet": "AZ", "mode": "VARB", "keyword": "ABCD", "route_widths": [7, 9], "route_clockwise": True},
        "D4O": {"family": "D4", "alphabet": "KA", "mode": "BEAU", "keyword": "ABCD", "route_widths": [7], "route_clockwise": False, "omit_index": 96},
    }
    cands = {name: invert_aux(ct, claim) for name, claim in claims.items()}
    claim = o3_claim()
    cands["O3"] = {"family": "O3", "plaintext": R.o3_decrypt(ct, claim), "claim": claim, "score": -8., "lm6": lm6}
    return {"id": cid, "cands": cands, "secs": {name: .01 for name in R.FEATURE_NAMES}}


def fixtures():
    ch, mapping = P.prepared_records("D" * 24 + "C" * 73, PLACEMENT)
    source_id = next(x["id"] for x in mapping["mapping"] if x["role"] == "synthetic_source")
    feats = [feature_row(x["id"], x["ciphertext"], 10. if x["id"] == source_id else -3.) for x in ch["challenges"]]
    feat_raw = b"".join(P.encode(f).replace(b"\n", b"") + b"\n" for f in feats)
    answers = {"schema": "p33-answers-v1", "solver": "p33-solver-v2", "c_star": .5,
               "protocol_sha256": P.PROTOCOL_SHA, "cal_sha256": P.CAL_SHA,
               "features_sha256": P.digest(feat_raw), "challenges_sha256": P.digest(P.encode(ch)),
               "answers": [C.answer_one(f, CAL) for f in feats]}
    verified = P.verify_records(ch, feats, answers, CAL)
    verified.update(inputs_sha256=P.digest(P.encode(ch)), features_sha256=P.digest(feat_raw),
                    answers_sha256=P.digest(P.encode(answers)))
    return ch, mapping, feats, feat_raw, answers, verified, source_id


class FakeReadOnlyGit:
    """Synthetic history backend; no real Git repository or commits are created."""
    pre = "1" * 40
    main = "f" * 40
    freeze = "a" * 40
    whole = "b" * 40
    review = "c" * 40
    reveal = "e" * 40

    def __init__(self, blobs, whole_doc, review_doc, private_custody):
        order = [self.pre, self.freeze, self.whole, self.review, self.reveal, self.main]
        self.edges = {(older, newer) for i, older in enumerate(order) for newer in order[i:]}
        self.read_calls = []
        manifest = {"scope": P.SCOPE, "schema": "p35-draft-output-freeze-v2",
                    "source_protocol_sha256": P.PROTOCOL_SHA, "implementation_sha256": P.implementation_hashes(),
                    "files": {k: {"path": k + ".fixture", "sha256": P.digest(v)} for k, v in blobs.items()}}
        self.data = {(self.freeze, k + ".fixture"): v for k, v in blobs.items()}
        self.data[self.freeze, "manifest.json"] = P.encode(manifest)
        self.data[self.freeze, "audit/p33/solver/CAL.json"] = CAL_RAW
        self.data[self.pre, "custody_commitment.json"] = blobs["custody_commitment"]
        self.data[self.whole, "whole.json"] = P.encode(whole_doc)
        self.data[self.review, "reviews.json"] = P.encode(review_doc)
        self.data[self.reveal, "custody_reveal.json"] = P.encode({
            "scope": P.SCOPE, "schema": "p35-draft-custody-reveal-v2",
            "commitment_sha256": P.digest(blobs["custody_commitment"]), "private_custody": private_custody})

    def ancestor(self, older, newer):
        P.R.require((older, newer) in self.edges, "not merged or wrong chronology")

    def read_at(self, commit, path):
        self.read_calls.append((commit, path))
        return self.data[commit, path]

    def absent_in_history(self, rel, through_commit):
        self.asserted_absent = (rel, through_commit)
        P.R.require(not any(path == rel and (commit, through_commit) in self.edges
                            for commit, path in self.data), "custody reveal was published too early")


class DraftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ch, cls.mapping, cls.feats, cls.feat_raw, cls.answers, cls.verified, cls.source_id = fixtures()

    def test_literal_golden_cipher_examples(self):
        examples = [("AZ", "VIG", "B", "C", "D", "C"), ("AZ", "VARB", "B", "C", "Z", "A"),
                    ("AZ", "BEAU", "B", "C", "B", "A"), ("KA", "VIG", "R", "K", "R", "Y"),
                    ("KA", "VARB", "R", "K", "R", "K"), ("KA", "BEAU", "R", "K", "Z", "K")]
        for a, m, p, k, first, feedback in examples:
            claim = dict(o3_claim(alphabet=a, mode=m), primer=k * 24)
            cand = {"family": "O3", "plaintext": p * 97, "claim": claim}
            self.assertEqual(R.forward_witness(cand)[0], first * 24 + feedback * 73)
            self.assertEqual(R.o3_decrypt(first * 24 + feedback * 73, claim), p * 97)

    def test_4056_scalar_cells_against_original(self):
        for a in (R.AZ, R.KA):
            for mode in ("VIG", "VARB", "BEAU"):
                for p in R.AZ:
                    for k in R.AZ:
                        ct = E.tab(p, k, mode, a, a)
                        self.assertEqual(R.scalar(p, k, a, mode), ct)
                        self.assertEqual(R.scalar(ct, k, a, mode, True), p)

    def test_all_60_o3_settings_against_original(self):
        text = ("THEBIRDSRETURNEDTOTHEGARDENAFTERTHERAINWHILETHECHILDRENPREPAREDTHEIRBOOKSFORANOTHERQUIETMORNING" * 2)[:97]
        for a in ("AZ", "KA"):
            for mode in ("VIG", "VARB", "BEAU"):
                for lag in range(24, 34):
                    claim = dict(o3_claim(lag, a, mode), primer=(R.AZ * 2)[:lag])
                    expected = E.encrypt_claim(claim, text)
                    actual, rows = R.forward_witness({"family": "O3", "plaintext": text, "claim": claim}, expected)
                    self.assertEqual(actual, expected)
                    self.assertEqual(len(rows), 97)
                    self.assertEqual(rows[lag]["key_index"], 0)
                    self.assertEqual(rows[-1]["key_index"], 96 - lag)
                    self.assertEqual(R.o3_decrypt(expected, claim), text)

    def test_auxiliary_ragged_routes_and_omissions(self):
        ct = (R.AZ * 4)[:97]
        row = feature_row("toy", ct, -1.)
        for name, c in row["cands"].items():
            expected = E.encrypt_claim(c["claim"], c["claim"].get("plaintext_full", c["plaintext"]))
            self.assertEqual(expected, ct, name)
            self.assertEqual(R.forward_witness(c, ct)[0], expected)
        for width in range(4, 25):
            for n in (97, 98):
                for cw in (False, True):
                    self.assertEqual(R.route_indices(n, [width], cw), E.turn_order(n, width, cw))

    def test_missing_wrong_primer_and_modified_cipher_fail(self):
        c = copy.deepcopy(self.feats[0]["cands"]["O3"])
        ct = self.ch["challenges"][0]["ciphertext"]
        del c["claim"]["primer"]
        with self.assertRaises(ValueError):
            R.forward_witness(c, ct)
        c = copy.deepcopy(self.feats[0]["cands"]["O3"])
        c["claim"]["primer"] = "Z" * 24
        with self.assertRaises(ValueError):
            R.forward_witness(c, ct)
        c = copy.deepcopy(self.feats[0]["cands"]["O3"])
        c["claim"]["reset"] = True
        with self.assertRaises(ValueError):
            R.forward_witness(c, ct)
        with self.assertRaises(ValueError):
            R.forward_witness(self.feats[0]["cands"]["O3"], ("Z" if ct[0] != "Z" else "A") + ct[1:])
        d1 = copy.deepcopy(self.feats[0]["cands"]["D1"])
        d1["claim"]["keyword"] = "ZZZZ"
        with self.assertRaises(ValueError):
            R.forward_witness(d1, ct)
        d1 = copy.deepcopy(self.feats[0]["cands"]["D1"])
        del d1["claim"]["keyword"]
        with self.assertRaises(ValueError):
            R.forward_witness(d1, ct)
        for extras in ({"omit_index": None, "plaintext_full": "A" * 98}, {"alphabet_word": "EXAMPLE"}):
            d1 = copy.deepcopy(self.feats[0]["cands"]["D1"])
            d1["claim"].update(extras)
            with self.assertRaises(ValueError):
                R.forward_witness(d1, ct)

    def test_seed_and_rejection_sampling(self):
        self.assertEqual(P.digest(P.SEED), "b7fa08e834ed79649bfc81623579743f9333d9d06d363c7f2fe3169c62c7b96d")
        s = P.HashStream(b"/null/", 1)
        words = iter([2**64 - 1, 5])
        s.word = lambda: next(words)
        self.assertEqual(s.below(3), 2)  # Max uint64 rejected, not mapped to zero.
        self.assertEqual(P.HashStream(b"/null/", 1).word(), P.HashStream(b"/null/", 1).word())
        self.assertNotEqual(P.HashStream(b"/null/", 1).word(), P.HashStream(b"/placement/", seed=PLACEMENT).word())

    def test_201_shuffle_determinism_and_integrity(self):
        again = P.prepared_records("D" * 24 + "C" * 73, PLACEMENT)
        self.assertEqual((self.ch, self.mapping), again)
        self.assertEqual(len(P.validate_inputs(self.ch)), 201)
        self.assertEqual(P.validate_mapping(self.ch, self.mapping, PLACEMENT), self.source_id)
        for r in self.mapping["mapping"]:
            self.assertEqual(sorted(r["permutation"]), list(range(97)))
        for r in self.ch["challenges"]:
            self.assertEqual(sorted(r["ciphertext"]), sorted("D" * 24 + "C" * 73))
        broken = copy.deepcopy(self.mapping)
        broken["mapping"][0]["permutation"][0] = 999
        with self.assertRaises(ValueError):
            P.validate_mapping(self.ch, broken, PLACEMENT)
        uniform, uniform_map = P.prepared_records("A" * 97, PLACEMENT)
        self.assertEqual(len(uniform["challenges"]), 201)  # Duplicates retained, never redrawn.
        P.validate_mapping(uniform, uniform_map, PLACEMENT)

    def test_input_scope_duplicate_and_extra_fields_fail(self):
        for mutation in (lambda x: x.update(scope="TARGET"),
                         lambda x: x.update(source_identity="PRIVATE"),
                         lambda x: x["challenges"][1].update(id=x["challenges"][0]["id"]),
                         lambda x: x["challenges"][0].update(truth="PRIVATE")):
            ch = copy.deepcopy(self.ch)
            mutation(ch)
            with self.assertRaises(ValueError):
                P.validate_inputs(ch)
        with self.assertRaises(ValueError):
            P.parse(b'{"scope":1,"scope":2}')

    def test_transport_allowlist_and_symlink_refusal(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "source"
            root.mkdir()
            (root / "allowed.txt").write_bytes(b"public fixture")
            (root / "SECRET_DO_NOT_COPY.txt").write_bytes(b"private stand-in")
            out = Path(td) / "out"
            P.copy_pinned_files(root, out, {"allowed.txt": P.digest(b"public fixture")})
            self.assertEqual([p.name for p in out.iterdir()], ["allowed.txt"])
            with self.assertRaises(ValueError):
                P.copy_pinned_files(root, Path(td) / "bad", {"allowed.txt": "0" * 64})
            (root / "alias.txt").symlink_to(root / "SECRET_DO_NOT_COPY.txt")
            for bad in ("../source/allowed.txt", "/tmp/file", "alias.txt"):
                with self.assertRaises(ValueError):
                    P.safe_path(root, bad)

    def test_classifier_matches_frozen_pure_function(self):
        for row in self.feats[::17]:
            self.assertEqual(R.classifier_reference(row, CAL), C.answer_one(row, CAL))
        for name in R.FEATURE_NAMES:
            row = copy.deepcopy(self.feats[0])
            row["cands"][name]["score"] = 100.
            self.assertEqual(R.classifier_reference(row, CAL), C.answer_one(row, CAL))

    def test_cstar_boundary_and_abstention(self):
        cal = {"null": {f: {"mean": 0., "sd": 1.} for f in R.SIMPLER},
               "null_shuffled": {f: {"mean": 0., "sd": 1.} for f in R.SIMPLER},
               "omit_penalty": {"D1": .1, "D4": .1}, "nested": [["D1", "D4"], ["D2", "D3"]],
               "nest_eps": .05, "o3_max_lag_fraction": 33 / 97,
               "feature": {"O3": "lm6"}, "z_min": 4., "margin": 2.}
        row = copy.deepcopy(self.feats[0])
        row["cands"]["O3"]["lm6"] = 4.
        self.assertEqual(R.classifier_reference(row, cal)["confidence"], .5)
        self.assertEqual(R.classifier_reference(row, cal), C.answer_one(row, cal))
        row["cands"]["O3"]["lm6"] = 3.99999
        self.assertEqual(R.classifier_reference(row, cal)["family"], "ABSTAIN")

    def test_fixed_primary_never_switched_to_classifier_winner(self):
        feats, answers = copy.deepcopy(self.feats), copy.deepcopy(self.answers)
        feats[0]["cands"]["D2"]["score"] = 1000.
        answers["answers"][0] = C.answer_one(feats[0], CAL)
        out = P.verify_records(self.ch, feats, answers, CAL)
        first = P.indexed(out["primaries"])[feats[0]["id"]]
        self.assertEqual(first["label"], "D2")
        self.assertFalse(first["o3_confident"])
        self.assertEqual(first["candidate"], feats[0]["cands"]["O3"])

    def test_missing_outputs_changed_cstar_budget_fail(self):
        with self.assertRaises(ValueError):
            P.verify_records(self.ch, self.feats[:-1], self.answers, CAL)
        answer = copy.deepcopy(self.answers)
        answer["c_star"] = .4
        with self.assertRaises(ValueError):
            P.verify_records(self.ch, self.feats, answer, CAL)
        feats = copy.deepcopy(self.feats)
        feats[0]["secs"]["O3"] = 301.
        with self.assertRaises(ValueError):
            P.verify_records(self.ch, feats, self.answers, CAL)

    def history(self):
        resource = {"status": "COMPLETE", "exit_code": 0, "budget": P.BUDGET,
                    "wall_seconds": 1, "cpu_seconds": 1, "aggregate_peak_rss_mb": 10,
                    "wrapper": "audit/run_bounded_agg.py", "semantics": "aggregate fixture"}
        ch, private, commitment = P.custody_records("D" * 24 + "C" * 73, PLACEMENT,
                                                   P.digest(b"synthetic source fixture"), "Manufactured fixture")
        self.assertEqual(ch, self.ch)
        check = {"scope": P.SCOPE, "schema": "p35-draft-custody-check-v2", "custody_commit": FakeReadOnlyGit.pre,
                 "custody_path": "custody_commitment.json", "commitment_sha256": P.digest(P.encode(commitment)),
                 "main_seen_at_check": FakeReadOnlyGit.pre, "solver_launched_by_this_check": False,
                 "execution_chronology_proven": False}
        blobs = {"inputs": P.encode(self.ch), "features": self.feat_raw, "answers": P.encode(self.answers),
                 "verified": P.encode(self.verified), "custody_commitment": P.encode(commitment),
                 "custody_check": P.encode(check), "review_roster": P.encode(ROSTER),
                 "resources": P.encode(resource), "solver_log": b"synthetic fixture\n", "features_log": b"synthetic fixture\n"}
        records, initial_records = [], []
        for p in self.verified["primaries"]:
            lag = p["candidate"]["claim"]["lag"]
            # These are mock judgments used ONLY to test sequence and data contracts.
            records.append({"id": p["id"], "reviews": [
                {"reviewer_id": name, "different_from_builder": True, "verdict": "PASS",
                 "reviewer_version": "MOCK_ONLY", "reason": "Mock fixture, not a scientific judgment",
                 "segmentation": p["candidate"]["plaintext"], "unexplained_positions": [],
                 "lag_blocks": [[i, min(i + lag, 97)] for i in range(0, 97, lag)],
                 "unexplained_counts": [0 for i in range(0, 97, lag)]}
                for name in ("MOCK_REVIEWER_A", "MOCK_REVIEWER_B")]})
            initial_records.append({"id": p["id"], "reviews": [
                {"reviewer_id": name, "different_from_builder": True, "verdict": "PASS",
                 "reviewer_version": "MOCK_ONLY", "reason": "Mock fixture, not a scientific judgment",
                 "prior_exposure": "Synthetic fixture only", "target_recognized": False,
                 "segmentation": p["candidate"]["plaintext"], "unexplained_positions": []}
                for name in ("MOCK_REVIEWER_A", "MOCK_REVIEWER_B")]})
        whole = {"scope": P.SCOPE, "phase": "WHOLE_TEXT", "primary_record_sha256": P.digest(blobs["verified"]),
                 "roster_sha256": P.digest(blobs["review_roster"]),
                 "instructions_sha256": P.digest(P.INITIAL_INSTRUCTIONS.encode()), "records": initial_records}
        review = {"scope": P.SCOPE, "phase": "LAG_BLOCKS", "primary_record_sha256": P.digest(blobs["verified"]),
                  "roster_sha256": P.digest(blobs["review_roster"]),
                  "whole_text_commit": FakeReadOnlyGit.whole, "whole_text_doc_sha256": P.digest(P.encode(whole)),
                  "instructions_sha256": P.digest(P.BLOCK_INSTRUCTIONS.encode()), "records": records}
        return FakeReadOnlyGit(blobs, whole, review, private)

    def test_freeze_before_clue_access_and_complete_fixture(self):
        history = self.history()
        loader = Mock(return_value={"scope": P.SCOPE, "positions": [[i, "B"] for i in range(24)]})
        result = P.evaluate_after_freeze(history, history.freeze, "manifest.json", history.whole, "whole.json",
                                         history.review, "reviews.json", history.reveal, "custody_reveal.json", loader)
        self.assertEqual(loader.call_count, 1)
        self.assertEqual(result["matches"], 24)
        self.assertEqual(result["p_score"], 1 / 201)
        self.assertFalse(result["K4_executed"])
        self.assertTrue(result["synthetic_prospective_candidate"])
        for bad in ("unmerged", "tampered", "missing_review", "same_commit", "substituted_primary", "block_before_whole"):
            h = self.history()
            if bad == "unmerged":
                h.edges.remove((h.freeze, h.main))
            elif bad == "tampered":
                h.data[h.freeze, "features.fixture"] += b"\n"
            elif bad == "missing_review":
                h.data[h.review, "reviews.json"] = P.encode({"scope": P.SCOPE, "records": []})
            elif bad == "block_before_whole":
                h.edges.remove((h.whole, h.review))
            elif bad == "substituted_primary":
                # Even internally consistent replacement hashes do not permit
                # swapping the frozen O3 primary for another saved output.
                changed = P.parse(h.data[h.freeze, "verified.fixture"])
                changed["primaries"][0]["candidate"] = self.feats[0]["cands"]["D2"]
                h.data[h.freeze, "verified.fixture"] = P.encode(changed)
                manifest = P.parse(h.data[h.freeze, "manifest.json"])
                manifest["files"]["verified"]["sha256"] = P.digest(h.data[h.freeze, "verified.fixture"])
                h.data[h.freeze, "manifest.json"] = P.encode(manifest)
                review = P.parse(h.data[h.review, "reviews.json"])
                review["primary_record_sha256"] = manifest["files"]["verified"]["sha256"]
                h.data[h.review, "reviews.json"] = P.encode(review)
            loader.reset_mock()
            with self.assertRaises((ValueError, KeyError)):
                P.evaluate_after_freeze(h, h.freeze, "manifest.json", h.whole, "whole.json",
                                        h.freeze if bad == "same_commit" else h.review, "reviews.json",
                                        h.reveal, "custody_reveal.json", loader)
            loader.assert_not_called()

    def test_integrity_completion_is_not_scientific_acceptance(self):
        h = self.history()
        review = P.parse(h.data[h.review, "reviews.json"])
        target = next(r for r in review["records"] if r["id"] == self.source_id)
        target["reviews"][1]["verdict"] = "FAIL"
        h.data[h.review, "reviews.json"] = P.encode(review)
        loader = Mock(return_value={"scope": P.SCOPE, "positions": [[i, "B"] for i in range(24)]})
        result = P.evaluate_after_freeze(h, h.freeze, "manifest.json", h.whole, "whole.json",
                                         h.review, "reviews.json", h.reveal, "custody_reveal.json", loader)
        self.assertTrue(result["o3_confident"])
        self.assertEqual(result["matches"], 24)
        self.assertEqual(result["p_score"], 1 / 201)
        self.assertFalse(result["whole_text_pass"])
        self.assertFalse(result["synthetic_prospective_candidate"])

    def test_empirical_ties_counts_and_invalid_scores(self):
        self.assertEqual(P.empirical_p(10, [0] * 200), 1 / 201)
        self.assertEqual(P.empirical_p(10, [10] + [0] * 199), 2 / 201)
        self.assertEqual(P.empirical_p(10, [10] * 200), 1.)
        for bad in ([0] * 199, [0] * 199 + [float("nan")]):
            with self.assertRaises(ValueError):
                P.empirical_p(10, bad)

    def test_readability_repairs_gaps_disagreement_rejected(self):
        p = self.verified["primaries"][0]
        h = self.history()
        initial = P.parse(h.data[h.whole, "whole.json"])["records"][0]
        record = P.parse(h.data[h.review, "reviews.json"])["records"][0]
        r = copy.deepcopy(record)
        r["reviews"][1]["verdict"] = "NOT_ESTABLISHED"
        self.assertFalse(P.review_passes(initial, r, p, ROSTER))
        for mutation in (lambda r: r["reviews"][0].update(segmentation="A"),
                         lambda r: r["reviews"][0].update(unexplained_counts=[0, 0, 0, 1]),
                         lambda r: r["reviews"][0].update(lag_blocks=[[0, 24]])):
            r = copy.deepcopy(record)
            mutation(r)
            with self.assertRaises(ValueError):
                P.review_passes(initial, r, p, ROSTER)
        broken_initial = copy.deepcopy(initial)
        broken_initial["reviews"][0]["unexplained_positions"] = [96]
        with self.assertRaises(ValueError):
            P.review_passes(broken_initial, record, p, ROSTER)
        broken_initial = copy.deepcopy(initial)
        broken_initial["reviews"][0]["verdict"] = "NOT_ESTABLISHED"
        with self.assertRaises(ValueError):
            P.review_passes(broken_initial, record, p, ROSTER)

    def test_initial_packet_contains_no_scores_keys_mapping_or_lags(self):
        packet = P.initial_review_packet(self.verified, ROSTER)
        self.assertEqual(len(packet["records"]), 201)
        for row in packet["records"]:
            self.assertEqual(set(row), {"id", "plaintext"})
            self.assertEqual(len(row["plaintext"]), 97)

    def test_private_placement_changes_identity_without_changing_nulls(self):
        other_ch, other_map = P.prepared_records("D" * 24 + "C" * 73, PLACEMENT_B)
        other_id = P.validate_mapping(other_ch, other_map, PLACEMENT_B)
        self.assertNotEqual(other_id, self.source_id)
        def by_null_index(ch, mapping):
            texts = P.indexed(ch["challenges"])
            return {m["null_index"]: (texts[m["id"]]["ciphertext"], m["permutation"]) for m in mapping["mapping"]}
        self.assertEqual(by_null_index(self.ch, self.mapping), by_null_index(other_ch, other_map))
        # The public seed alone no longer supplies the target ID, even through
        # the old default call. This is a functional regression check, not a
        # claim that public ciphertexts cannot be recognized by a reviewer.
        with self.assertRaises(TypeError):
            P.prepared_records("D" * 24 + "C" * 73)
        with self.assertRaises(ValueError):
            P.prepared_records("D" * 24 + "C" * 73, P.SEED)
        with self.assertRaises(ValueError):
            P.HashStream(b"/placement/")

    def test_preparer_keeps_seed_map_and_identity_provenance_private(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source, out, private = root / "source.json", root / "public", root / "private"
            P.write_new(source, {"scope": P.SCOPE, "ciphertext": "D" * 24 + "C" * 73,
                                 "synthetic_provenance": "Authored repetitive fixture"})
            with patch.object(P.secrets, "token_bytes", return_value=PLACEMENT) as draw:
                P.prepare(source, out, private)
                draw.assert_called_once_with(32)
            commitment = P.read(out / "custody_commitment.json")
            self.assertEqual(set(commitment), P.COMMITMENT_FIELDS)
            for path in out.rglob("*"):
                if path.is_file():
                    content = path.read_text()
                    self.assertNotIn(PLACEMENT.hex(), content)
                    self.assertNotIn('"mapping"', content)
                    self.assertNotIn('"normalized_source_sha256"', content)
            self.assertEqual((private / "custody.json").stat().st_mode & 0o777, 0o600)
            self.assertEqual(private.stat().st_mode & 0o777, 0o700)
            P.validate_private_custody(P.read(out / "solver_inputs/challenges.json"),
                                      P.read(private / "custody.json"), commitment)
            with self.assertRaises(ValueError):
                P.private_destination(out / "private", out)
            checkout = root / "fake_checkout"
            (checkout / ".git").mkdir(parents=True)  # Marker only; never initializes/mutates Git.
            with self.assertRaises(ValueError):
                P.private_destination(checkout / "private", out)

    def test_public_commitment_rejects_map_or_seed_fields(self):
        _, private, commitment = P.custody_records("D" * 24 + "C" * 73, PLACEMENT,
                                                   P.digest(b"synthetic source"), "Fixture")
        for extra in ({"mapping": private["mapping"]}, {"placement_seed_hex": PLACEMENT.hex()}):
            altered = dict(commitment, **extra)
            with self.assertRaises(ValueError):
                P.validate_commitment(altered, P.encode(self.ch))
        h = self.history()
        manifest = P.parse(h.data[h.freeze, "manifest.json"])
        manifest["files"]["mapping"] = {"path": "private.fixture", "sha256": P.digest(P.encode(private))}
        h.data[h.freeze, "manifest.json"] = P.encode(manifest)
        with self.assertRaises(ValueError):
            P.checked_freeze(h, h.freeze, "manifest.json", h.whole, "whole.json", h.review, "reviews.json")

    def test_custody_commit_check_requires_merged_pre_start_commit(self):
        h = self.history()
        h.main = h.pre  # State presented to the future launcher's read-only hook.
        check = P.custody_commit_check(h, h.pre, "custody_commitment.json", P.encode(self.ch))
        self.assertFalse(check["solver_launched_by_this_check"])
        self.assertFalse(check["execution_chronology_proven"])
        self.assertEqual(check["custody_commit"], h.pre)
        h.edges.remove((h.pre, h.pre))
        with self.assertRaises(ValueError):
            P.custody_commit_check(h, h.pre, "custody_commitment.json", P.encode(self.ch))

    def test_custody_reveal_must_follow_both_reviews_and_match_commitment(self):
        for bad in ("same_commit", "before_blocks", "early_publication", "changed_seed", "changed_mapping"):
            h = self.history()
            reveal_commit = h.reveal
            if bad == "same_commit":
                reveal_commit = h.review
            elif bad == "before_blocks":
                reveal_commit = h.whole
            elif bad == "early_publication":
                h.data[h.freeze, "custody_reveal.json"] = h.data[h.reveal, "custody_reveal.json"]
            else:
                reveal = P.parse(h.data[h.reveal, "custody_reveal.json"])
                if bad == "changed_seed":
                    reveal["private_custody"]["placement_seed_hex"] = PLACEMENT_B.hex()
                else:
                    reveal["private_custody"]["mapping"]["mapping"][0]["null_index"] = 999
                h.data[h.reveal, "custody_reveal.json"] = P.encode(reveal)
            loader = Mock(return_value={"scope": P.SCOPE, "positions": [[i, "B"] for i in range(24)]})
            with self.assertRaises(ValueError):
                P.evaluate_after_freeze(h, h.freeze, "manifest.json", h.whole, "whole.json",
                                        h.review, "reviews.json", reveal_commit, "custody_reveal.json", loader)
            loader.assert_not_called()
            if bad in {"same_commit", "before_blocks", "early_publication"}:
                self.assertFalse(any(path == "custody_reveal.json" for _, path in h.read_calls))

    def test_every_case_must_use_one_frozen_reviewer_roster(self):
        h = self.history()
        initial = P.parse(h.data[h.whole, "whole.json"])["records"][0]
        final = P.parse(h.data[h.review, "reviews.json"])["records"][0]
        for phase in (initial, final):
            phase["reviews"][0]["reviewer_id"] = "DIFFERENT_REVIEWER_FOR_THIS_CASE"
        with self.assertRaises(ValueError):
            P.review_passes(initial, final, self.verified["primaries"][0], ROSTER)
        roster = copy.deepcopy(ROSTER)
        roster["reviewers"][0]["reviewer_identity"] = roster["builder"]["identity"]
        with self.assertRaises(ValueError):
            P.validate_review_roster(roster)
        roster = copy.deepcopy(ROSTER)
        roster["reviewers"][1]["reviewer_identity"] = roster["reviewers"][0]["reviewer_identity"].lower()
        with self.assertRaises(ValueError):
            P.validate_review_roster(roster)

    def test_pass_cannot_hide_digits_unicode_or_case_expansion(self):
        h = self.history()
        initial = P.parse(h.data[h.whole, "whole.json"])["records"][0]
        final = P.parse(h.data[h.review, "reviews.json"])["records"][0]
        for addition in ("1", "\u0410", "\x00"):
            i, f = copy.deepcopy(initial), copy.deepcopy(final)
            i["reviews"][0]["segmentation"] += addition
            f["reviews"][0]["segmentation"] += addition
            with self.assertRaises(ValueError):
                P.review_passes(i, f, self.verified["primaries"][0], ROSTER)
        primary = copy.deepcopy(self.verified["primaries"][0])
        primary["candidate"]["plaintext"] = "S" * 97
        for r in initial["reviews"] + final["reviews"]:
            r["segmentation"] = "\u00df" + "S" * 95  # Uppercasing would silently expand this to 97 S's.
        with self.assertRaises(ValueError):
            P.review_passes(initial, final, primary, ROSTER)


if __name__ == "__main__":
    unittest.main(verbosity=2)
