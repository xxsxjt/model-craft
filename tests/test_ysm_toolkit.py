#!/usr/bin/env python3
"""Synthetic unit tests for ysm-model-craft CLI tools and JSON templates."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
ASSETS_DIR = os.path.join(REPO_ROOT, "assets")


def make_synthetic_pack(root_dir, include_mirror_bug=False, include_orphan=False):
    os.makedirs(os.path.join(root_dir, "models"), exist_ok=True)
    os.makedirs(os.path.join(root_dir, "textures"), exist_ok=True)

    Image.new("RGBA", (256, 256), (220, 230, 245, 255)).save(
        os.path.join(root_dir, "textures", "default.png")
    )

    cube = {
        "origin": [-2, 12, -2],
        "size": [4, 8, 4],
        "uv": {
            "north": {"uv": [0, 0], "uv_size": [4, 8]},
            "south": {"uv": [4, 0], "uv_size": [4, 8]},
            "east": {"uv": [8, 0], "uv_size": [4, 8]},
            "west": {"uv": [12, 0], "uv_size": [4, 8]},
            "up": {"uv": [0, 8], "uv_size": [4, 4]},
            "down": {"uv": [4, 8], "uv_size": [4, 4]},
        },
    }
    if include_mirror_bug:
        cube["mirror"] = True

    bones = [
        {"name": "UpperBody", "pivot": [0, 12, 0], "cubes": [cube]},
        {"name": "RightHand", "parent": "UpperBody", "pivot": [-3, 14, 0]},
        {"name": "RightHandLocator", "parent": "RightHand", "pivot": [-3, 14, 0]},
        {"name": "BackpackLocator", "parent": "UpperBody", "pivot": [0, 20, 2]},
    ]
    if include_orphan:
        bones.append({"name": "BrokenChild", "parent": "MissingParent", "pivot": [0, 0, 0]})

    model = {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": "geometry.synthetic_test",
                    "texture_width": 256,
                    "texture_height": 256,
                },
                "bones": bones,
            }
        ],
    }
    with open(os.path.join(root_dir, "models", "main.json"), "w", encoding="utf-8") as f:
        json.dump(model, f)

    ysm = {
        "spec": 2,
        "metadata": {
            "name": "SyntheticTest",
            "tips": "Unit test fixture",
            "authors": [{"name": "CI", "role": "Test"}],
        },
        "files": {
            "player": {
                "model": {"main": "models/main.json"},
                "texture": ["textures/default.png"],
                "animation": {},
            }
        },
    }
    with open(os.path.join(root_dir, "ysm.json"), "w", encoding="utf-8") as f:
        json.dump(ysm, f)


class TestYsmToolkit(unittest.TestCase):
    def test_all_asset_templates_valid_json(self):
        json_files = [f for f in os.listdir(ASSETS_DIR) if f.endswith(".json")]
        self.assertGreaterEqual(len(json_files), 6)
        for fn in json_files:
            with open(os.path.join(ASSETS_DIR, fn), "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertIsInstance(data, dict)

    def test_audit_detects_and_fixes_perface_mirror_bug(self):
        with tempfile.TemporaryDirectory() as td:
            make_synthetic_pack(td, include_mirror_bug=True)
            res_fail = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "audit_ysm.py"), td],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_fail.returncode, 1)
            self.assertIn("mirror: true", res_fail.stdout)

            res_fix = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "audit_ysm.py"), td, "--fix"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_fix.returncode, 0)
            self.assertIn("[FIXED]", res_fix.stdout)

            res_recheck = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "audit_ysm.py"), td],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_recheck.returncode, 0)

    def test_audit_detects_orphan_bones(self):
        with tempfile.TemporaryDirectory() as td:
            make_synthetic_pack(td, include_orphan=True)
            res = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "audit_ysm.py"), td],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 1)
            self.assertIn("Orphan bones", res.stdout)

    def test_scaffold_all_and_pack_non_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            pack_dir = os.path.join(td, "pack")
            out_zip = os.path.join(td, "out.zip")
            make_synthetic_pack(pack_dir, include_mirror_bug=True)

            res_scaf = subprocess.run(
                [
                    sys.executable,
                    os.path.join(SCRIPTS_DIR, "scaffold_animations.py"),
                    pack_dir,
                    "--all",
                    "--draw-bone",
                    "CustomWeapon",
                    "--hide-bone",
                    "BackStaff",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_scaf.returncode, 0, res_scaf.stderr)
            self.assertTrue(os.path.exists(os.path.join(pack_dir, "animations", "iss.animation.json")))
            self.assertTrue(os.path.exists(os.path.join(pack_dir, "animations", "tlm.animation.json")))
            self.assertTrue(os.path.exists(os.path.join(pack_dir, "animations", "fp.arm.animation.json")))
            self.assertTrue(os.path.exists(os.path.join(pack_dir, "controller", "combat_and_idle.json")))
            self.assertTrue(os.path.exists(os.path.join(pack_dir, "lang", "zh_cn.json")))
            self.assertTrue(os.path.exists(os.path.join(pack_dir, "lang", "en_us.json")))

            res_pack = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "pack_ysm.py"), pack_dir, out_zip, "--auto-fix"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_pack.returncode, 0, res_pack.stderr)
            self.assertTrue(os.path.exists(out_zip))

            # Second pack without --overwrite must fail cleanly
            res_overwrite = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "pack_ysm.py"), pack_dir, out_zip],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_overwrite.returncode, 0)

    def test_render_3view_smoke(self):
        with tempfile.TemporaryDirectory() as td:
            make_synthetic_pack(td)
            out_png = os.path.join(td, "preview.png")
            crops_dir = os.path.join(td, "crops")
            res = subprocess.run(
                [
                    sys.executable,
                    os.path.join(SCRIPTS_DIR, "render_3view.py"),
                    os.path.join(td, "models", "main.json"),
                    os.path.join(td, "textures", "default.png"),
                    out_png,
                    "--title",
                    "Synthetic",
                    "--audit-crops",
                    crops_dir,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(os.path.exists(out_png))
            self.assertTrue(os.path.exists(os.path.join(crops_dir, "audit_upper.png")))
            self.assertTrue(os.path.exists(os.path.join(crops_dir, "audit_lower.png")))


if __name__ == "__main__":
    unittest.main()
