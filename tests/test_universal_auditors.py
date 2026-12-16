#!/usr/bin/env python3
"""Unit tests for universal 3D auditors (audit_mesh.py & audit_mc_json.py)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
sys.path.insert(0, SCRIPTS_DIR)

import audit_mesh
import audit_mc_json


class TestAuditMesh(unittest.TestCase):
    def test_obj_relative_and_invalid_indices(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "indices.obj")
            for refs, valid in (("-3 -2 -1", True), ("0 2 3", False), ("1 2 4", False),
                                ("1/1 2/1 3/1", False), ("1//1 2//1 3//1", False)):
                with open(path, "w", encoding="utf-8") as stream:
                    stream.write(f"v 0 0 0\nv 1 0 0\nv 0 1 0\nf {refs} # end of face\n")
                issues, _ = audit_mesh.audit_obj(path)
                self.assertEqual(not issues, valid, refs)

    def test_empty_primitive_list_fails(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "empty.gltf")
            with open(path, "w", encoding="utf-8") as stream:
                json.dump({"asset": {"version": "2.0"}, "meshes": [{"primitives": []}]}, stream)
            issues, _ = audit_mesh.audit_gltf(path)
            self.assertIn("no mesh primitives", str(issues))

    def test_clean_obj_passes(self):
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "cube.obj")
            with open(fp, "w", encoding="utf-8") as f:
                f.write(
                    "v 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 0\n"
                    "vt 0 0\nvt 1 0\nvt 1 1\nvt 0 1\n"
                    "vn 0 0 1\n"
                    "f 1/1/1 2/2/1 3/3/1 4/4/1\n"
                )
            issues, warnings = audit_mesh.audit_obj(fp)
            self.assertEqual(issues, [])
            self.assertEqual(warnings, [])

    def test_obj_degenerate_and_floating_warns(self):
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "bad.obj")
            with open(fp, "w", encoding="utf-8") as f:
                f.write(
                    "v 0 2 0\nv 1 2 0\nv 1 2 0\n"
                    "f 1 2 3\n"
                )
            issues, warnings = audit_mesh.audit_obj(fp)
            self.assertEqual(issues, [])
            joined = " ".join(warnings)
            self.assertIn("degenerate", joined)
            self.assertIn("y=0", joined)

    def test_gltf_negative_scale_fails(self):
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "neg.gltf")
            doc = {
                "asset": {"version": "2.0", "generator": "unit-test"},
                "nodes": [{"name": "MirroredArm", "scale": [-1.0, 1.0, 1.0]}],
                "meshes": [
                    {
                        "name": "ArmMesh",
                        "primitives": [
                            {"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}}
                        ],
                    }
                ],
            }
            with open(fp, "w", encoding="utf-8") as f:
                json.dump(doc, f)
            issues, _ = audit_mesh.audit_gltf(fp)
            self.assertTrue(any("Negative node scale" in i for i in issues))

    def test_gltf_clean_cli_exits_zero(self):
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "clean.gltf")
            doc = {
                "asset": {"version": "2.0", "generator": "unit-test"},
                "nodes": [{"name": "Root", "scale": [1.0, 1.0, 1.0]}],
                "meshes": [
                    {
                        "name": "Box",
                        "primitives": [
                            {"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}}
                        ],
                    }
                ],
            }
            with open(fp, "w", encoding="utf-8") as f:
                json.dump(doc, f)
            res = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "audit_mesh.py"), fp],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


class TestAuditMcJson(unittest.TestCase):
    def test_uv_warning_uses_face_rotation_and_identifies_location(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "rotated.json")
            face = {"uv": [0, 0, 16, 2], "rotation": 90, "texture": "#all"}
            doc = {"textures": {"all": "block/test"}, "elements": [
                {"from": [0, 0, 0], "to": [2, 16, 2], "faces": {"north": face}}
            ]}
            for angle in (90, 270, 0, 180):
                face["rotation"] = angle
                with open(path, "w", encoding="utf-8") as stream:
                    json.dump(doc, stream)
                issues, warnings = audit_mc_json.audit_model_file(path)
                self.assertEqual(issues, [])
                if angle in (90, 270):
                    self.assertEqual(warnings, [])
                else:
                    self.assertIn("elements[0].north face=2x16 uv=16x2", str(warnings))

    def test_empty_directory_and_malformed_json_fail_cli(self):
        with tempfile.TemporaryDirectory() as td:
            for empty in (True, False):
                if not empty:
                    with open(os.path.join(td, "broken.json"), "w", encoding="utf-8") as stream:
                        stream.write("{")
                result = subprocess.run(
                    [sys.executable, os.path.join(SCRIPTS_DIR, "audit_mc_json.py"), td],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 1)
                self.assertNotIn("Traceback", result.stderr)

    def test_clean_mc_block_passes(self):
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "clean_block.json")
            doc = {
                "textures": {
                    "top": "mymod:block/crate_top",
                    "side": "mymod:block/crate_side",
                    "particle": "#side",
                },
                "elements": [
                    {
                        "from": [0, 0, 0],
                        "to": [16, 16, 16],
                        "faces": {
                            "up": {"uv": [0, 0, 16, 16], "texture": "#top"},
                            "north": {"uv": [0, 0, 16, 16], "texture": "#side"},
                        },
                    }
                ],
            }
            with open(fp, "w", encoding="utf-8") as f:
                json.dump(doc, f)
            issues, warnings = audit_mc_json.audit_model_file(fp)
            self.assertEqual(issues, [])
            self.assertEqual(warnings, [])

    def test_uv_aspect_squash_and_single_texture_warn(self):
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "bad_prop.json")
            doc = {
                "textures": {"all": "mymod:block/wood"},
                "elements": [
                    {
                        "from": [0, 0, 0],
                        "to": [2, 16, 2],
                        "faces": {
                            "north": {"uv": [0, 0, 16, 16], "texture": "#all"},
                        },
                    },
                    {"from": [14, 0, 0], "to": [16, 16, 2], "faces": {"north": {"uv": [0, 0, 2, 16], "texture": "#all"}}},
                    {"from": [0, 0, 14], "to": [2, 16, 16], "faces": {"north": {"uv": [0, 0, 2, 16], "texture": "#all"}}},
                    {"from": [14, 0, 14], "to": [16, 16, 16], "faces": {"north": {"uv": [0, 0, 2, 16], "texture": "#all"}}},
                ],
            }
            with open(fp, "w", encoding="utf-8") as f:
                json.dump(doc, f)
            issues, warnings = audit_mc_json.audit_model_file(fp)
            self.assertEqual(issues, [])
            joined = " ".join(warnings)
            self.assertIn("uv_aspect_squash", joined)
            self.assertIn("multi_part_single_texture", joined)

    def test_unresolved_alias_and_oob_fail(self):
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "broken.json")
            doc = {
                "textures": {"side": "mymod:block/side"},
                "elements": [
                    {
                        "from": [-20, 0, 0],
                        "to": [16, 16, 16],
                        "faces": {
                            "north": {"uv": [0, 0, 16, 16], "texture": "#missing"},
                        },
                    }
                ],
            }
            with open(fp, "w", encoding="utf-8") as f:
                json.dump(doc, f)
            issues, _ = audit_mc_json.audit_model_file(fp)
            joined = " ".join(issues)
            self.assertIn("Unresolved #texture", joined)
            self.assertIn("[-16, 32]", joined)


if __name__ == "__main__":
    unittest.main()
