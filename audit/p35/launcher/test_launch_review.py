#!/usr/bin/env python3
"""Bounded unit checks of launcher controls. No Docker, solver, model or target input."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import launch as L
import synthetic_check as S

IMAGE = "sha256:" + "a" * 64


class LauncherReview(unittest.TestCase):
    def fixture(self, root):
        stage, model, out = root / "stage", root / "model.bin", root / "output"
        for name in ("source", "monitor", "inputs"):
            (stage / name).mkdir(parents=True)
        model.write_bytes(b"DUMMY ENGINEERING MODEL; NOT A SOLVER MODEL")
        out.mkdir()
        return stage, model, out

    def test_separated_mounts_and_immutable_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage, model, out = self.fixture(Path(tmp))
            cmd = L.docker_base(stage, model, out, IMAGE)
            self.assertEqual(cmd[-1], IMAGE)
            self.assertIn(f"{out}:/out:rw", cmd)
            self.assertIn(f"{stage}/source:/w:ro", cmd)
            self.assertEqual(L.validate_mount_layout(stage, model, out), (stage, model, out))
            with self.assertRaisesRegex(ValueError, "immutable image"):
                L.docker_base(stage, model, out, "mutable:tag")

    def test_old_writable_stage_alias_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage, model, out = self.fixture(root)
            stage.rename(out / "stage")
            with self.assertRaisesRegex(ValueError, "overlaps writable"):
                L.validate_mount_layout(out / "stage", model, out)

    def test_writable_descendant_and_model_alias_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage, model, out = self.fixture(Path(tmp))
            nested = stage / "source" / "output"
            nested.mkdir()
            with self.assertRaisesRegex(ValueError, "overlaps writable"):
                L.validate_mount_layout(stage, model, nested)
            model.rename(out / "model.bin")
            with self.assertRaisesRegex(ValueError, "overlaps writable"):
                L.validate_mount_layout(stage, out / "model.bin", out)

    def test_symlink_parent_alias_is_resolved_and_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage, model, out = self.fixture(root)
            (root / "alias").symlink_to(out, target_is_directory=True)
            stage.rename(out / "stage")
            with self.assertRaisesRegex(ValueError, "overlaps writable"):
                L.validate_mount_layout(root / "alias" / "stage", model, out)

    def test_staged_root_cannot_escape_by_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage, model, out = self.fixture(root)
            (stage / "inputs").rmdir()
            (stage / "inputs").symlink_to(out, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "escapes"):
                L.validate_mount_layout(stage, model, out)

    def test_worker_count_is_explicit(self):
        for n in range(1, 5):
            self.assertEqual(L.worker_count(n), n)
            self.assertEqual(L.worker_count(str(n)), n)
        for value in (0, -1, 5, 256, True, "2.5", "two", "01"):
            with self.assertRaises((ValueError, TypeError)):
                L.worker_count(value)

    def test_image_tag_is_resolved_once_to_id(self):
        result = subprocess.CompletedProcess([], 0, json.dumps([{"Id": IMAGE, "RepoDigests": []}]), "")
        with patch.object(L, "run", return_value=result) as mocked:
            info = L.resolve_image("mutable:tag")
        self.assertEqual(info["id"], IMAGE)
        self.assertEqual(info["ref_requested"], "mutable:tag")
        mocked.assert_called_once()
        result.stdout = '[{"Id": "mutable:tag"}]'
        with patch.object(L, "run", return_value=result), self.assertRaises(ValueError):
            L.resolve_image("mutable:tag")

    def test_boundary_receipt_requires_mount_and_runtime_evidence(self):
        value = {"network": "BLOCKED: OSError", "uid": 1001, "interfaces": ["lo"],
                 "visible_top": [".github", "audit", "k4kit", "r118", "r59"],
                 "output_initially_empty": True, "output_writable": True,
                 "python_major_minor": [3, 11], "numpy": "2.2.6",
                 "thread_environment": {k: "1" for k in
                                        ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")},
                 "mount_options": {p: ["ro"] for p in ("/", "/w", "/m", "/in", "/model/lm6.bin")}}
        value["mount_options"]["/out"] = ["rw"]
        for p in ("/w/probe", "/m/probe", "/in/probe", "/probe", "/model/lm6.bin"):
            value[p] = "READ-ONLY: OSError"
        self.assertTrue(L.boundary_ok(value))
        for key, bad in (("numpy", "2.3.0"), ("python_major_minor", [3, 12]), ("uid", 0),
                         ("interfaces", ["eth0", "lo"]), ("output_initially_empty", False)):
            changed = copy.deepcopy(value)
            changed[key] = bad
            self.assertFalse(L.boundary_ok(changed))
        changed = copy.deepcopy(value)
        changed["mount_options"]["/w"] = ["rw"]
        self.assertFalse(L.boundary_ok(changed))

    def test_nested_custody_schema_and_ambiguity(self):
        value = {"scope": "SYNTHETIC_ONLY_DRAFT", "schema": "p35-draft-private-custody-v2",
                 "mapping": {"scope": "SYNTHETIC_ONLY_DRAFT", "null_seed_hex": "00" * 32,
                             "mapping": [{"id": f"X{i:03d}", "null_index": (i + 79) % 201,
                                          "role": "synthetic_source" if (i + 79) % 201 == 0 else "null"}
                                         for i in range(201)]}}
        self.assertEqual(S.synthetic_source_id(value), "X122")
        wrong = copy.deepcopy(value)
        wrong["mapping"] = wrong["mapping"]["mapping"]
        with self.assertRaisesRegex(ValueError, "nested"):
            S.synthetic_source_id(wrong)
        wrong = copy.deepcopy(value)
        wrong["mapping"]["mapping"][0]["null_index"] = 0
        with self.assertRaises(ValueError):
            S.synthetic_source_id(wrong)

    def test_target_mode_refuses_before_filesystem_or_docker(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "must-not-exist"
            result = subprocess.run([sys.executable, "-I", str(Path(L.__file__)), "--mode", "target",
                                     "--prepared", "missing", "--model", "missing", "--image", "missing",
                                     "--out", str(out)], capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("target mode needs an adopted", result.stderr)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
