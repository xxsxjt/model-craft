#!/usr/bin/env python3
"""Synthetic unit tests for model-craft CLI tools and JSON templates."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
YSM_DIR = os.path.join(REPO_ROOT, "skills", "ysm")
SCRIPTS_DIR = os.path.join(YSM_DIR, "scripts")
ASSETS_DIR = os.path.join(YSM_DIR, "assets")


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
    def test_hat_angle_screen_distinguishes_static_contact_from_appearance(self):
        with tempfile.TemporaryDirectory() as td:
            make_synthetic_pack(td)
            path = os.path.join(td, 'models', 'main.json')
            with open(path, encoding='utf-8') as stream:
                model = json.load(stream)
            bones = model['minecraft:geometry'][0]['bones']
            base = {'origin': [-1, -1, -1], 'size': [2, 2, 2], 'uv': [0, 0]}
            angled = dict(base, rotation=[0, -45, 0])
            # One distant box, an overlapping AABB with a separating diagonal,
            # tangent faces, positive volume after inflation, and a flat decal.
            cubes = [base, dict(angled, origin=[200, 0, 0]),
                     dict(angled, origin=[1, -1, 1]), dict(angled, origin=[-1, 1, -1]),
                     dict(angled, origin=[-1, 1, -1], inflate=0.125),
                     dict(angled, size=[2, 0, 2])]
            bones.append({'name': 'Hat', 'parent': 'UpperBody', 'cubes': cubes})
            # A positive Y rotation around a remote pivot moves this box away.
            bones.append({'name': 'Beret', 'parent': 'UpperBody', 'cubes': [
                base, dict(base, rotation=[0, 45, 0], pivot=[12, 0, 0])]})
            with open(path, 'w', encoding='utf-8') as stream:
                json.dump(model, stream)
            res = subprocess.run([sys.executable, os.path.join(SCRIPTS_DIR, 'audit_ysm.py'), td],
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            alerts = [line for line in res.stdout.splitlines() if 'HAT 45-DEG INTERSECTION' in line]
            self.assertEqual(len(alerts), 2)
            self.assertIn('static overlaps: 1/4 tested pairs', alerts[0])
            self.assertIn('non-solid pairs skipped: 1', alerts[0])
            self.assertIn('[(0, 4)]', alerts[0])
            self.assertIn('static overlaps: 0/1 tested pairs', alerts[1])
            self.assertNotIn('create jagged', res.stdout)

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

    def test_audit_detects_orphan_and_dangling_controller_ref(self):
        with tempfile.TemporaryDirectory() as td:
            make_synthetic_pack(td, include_orphan=True)
            os.makedirs(os.path.join(td, "controller"), exist_ok=True)
            with open(os.path.join(td, "controller", "bad.json"), "w", encoding="utf-8") as f:
                json.dump({
                    "format_version": "1.10.0",
                    "animation_controllers": {
                        "controller.animation.player.post_main": {
                            "initial_state": "default",
                            "states": {"default": {"animations": ["missing_anim_xyz"]}},
                        }
                    },
                }, f)
            ysm_p = os.path.join(td, "ysm.json")
            with open(ysm_p, encoding="utf-8") as stream:
                ysm = json.load(stream)
            ysm["files"]["player"]["animation_controllers"] = ["controller/bad.json"]
            with open(ysm_p, "w", encoding="utf-8") as stream:
                json.dump(ysm, stream)

            res = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "audit_ysm.py"), td],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 1)
            self.assertIn("Orphan bones", res.stdout)
            self.assertIn("Dangling controller animation reference", res.stdout)

    def test_audit_detects_animation_track_on_missing_bone(self):
        with tempfile.TemporaryDirectory() as td:
            make_synthetic_pack(td)
            main_model_path = os.path.join(td, "models", "main.json")
            with open(main_model_path, "r", encoding="utf-8") as f:
                main_model = json.load(f)
            main_model["minecraft:geometry"][0]["bones"].append(
                {"name": "MainOnlyBone", "pivot": [0, 0, 0]}
            )
            with open(main_model_path, "w", encoding="utf-8") as f:
                json.dump(main_model, f)

            os.makedirs(os.path.join(td, "animations"), exist_ok=True)
            anim_path = os.path.join(td, "animations", "main.animation.json")
            with open(anim_path, "w", encoding="utf-8") as f:
                json.dump({
                    "format_version": "1.8.0",
                    "animations": {
                        "animation.synthetic.walk": {
                            "animation_length": 1.0,
                            "bones": {
                                "MissingLeg": {"rotation": [0, 0, 0]},
                                "MainOnlyBone": {"rotation": [0, 0, 0]},
                            },
                        }
                    },
                }, f)
            arm_model_path = os.path.join(td, "models", "arm.json")
            arm_model = json.loads(json.dumps(main_model))
            arm_model["minecraft:geometry"][0]["bones"] = [
                bone for bone in arm_model["minecraft:geometry"][0]["bones"]
                if bone["name"] != "MainOnlyBone"
            ]
            with open(arm_model_path, "w", encoding="utf-8") as f:
                json.dump(arm_model, f)
            fp_anim_path = os.path.join(td, "animations", "fp.arm.animation.json")
            with open(fp_anim_path, "w", encoding="utf-8") as f:
                json.dump({
                    "format_version": "1.8.0",
                    "animations": {
                        "animation.synthetic.fp_idle": {
                            "animation_length": 1.0,
                            "bones": {
                                "MissingSleeve": {"rotation": [0, 0, 0]},
                                "MainOnlyBone": {"rotation": [0, 0, 0]},
                            },
                        }
                    },
                }, f)
            ysm_path = os.path.join(td, "ysm.json")
            with open(ysm_path, "r", encoding="utf-8") as f:
                ysm = json.load(f)
            ysm["files"]["player"]["model"]["arm"] = "models/arm.json"
            ysm["files"]["player"]["animation"] = {
                "main": "animations/main.animation.json",
                "fp_arm": "animations/fp.arm.animation.json",
            }
            with open(ysm_path, "w", encoding="utf-8") as f:
                json.dump(ysm, f)

            res = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS_DIR, "audit_ysm.py"), td],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 1)
            self.assertIn("Animation track references unknown bone", res.stdout)
            self.assertIn("animation.synthetic.walk", res.stdout)
            self.assertIn("animation.synthetic.fp_idle", res.stdout)
            self.assertIn("MissingSleeve", res.stdout)
            self.assertIn("fp_arm.animation.synthetic.fp_idle -> `MainOnlyBone`", res.stdout)
            self.assertNotIn("main.animation.synthetic.walk -> `MainOnlyBone`", res.stdout)

    def test_generate_base_rig_with_all_animations_and_pack(self):
        with tempfile.TemporaryDirectory() as td:
            # Exercise an isolated install without the parent scripts or official examples.
            skill = os.path.join(td, "standalone skill", "ysm")
            scripts = os.path.join(skill, "scripts")
            shutil.copytree(SCRIPTS_DIR, scripts, ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(ASSETS_DIR, os.path.join(skill, "assets"))
            pack_dir = os.path.join(td, "anime_pack")
            out_zip = os.path.join(td, "anime_pack.zip")
            out_png = os.path.join(td, "preview.png")
            crops_dir = os.path.join(td, "crops")

            res_gen = subprocess.run(
                [
                    sys.executable,
                    os.path.join(scripts, "generate_base_rig.py"),
                    pack_dir,
                    "--name", "Test Anime",
                    "--hair-color", "#eef2f9",
                    "--outfit-primary", "#b81d38",
                    "--with-all-animations",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_gen.returncode, 0, res_gen.stderr)

            # Verify canonical YSM 2.6.5 slot keys and zero audit errors
            with open(os.path.join(pack_dir, "ysm.json"), encoding="utf-8") as stream:
                ysm = json.load(stream)
            slots = ysm["files"]["player"]["animation"]
            self.assertIn("irons_spell_books", slots)
            self.assertIn("immersive_melodies", slots)
            self.assertIn("slashblade", slots)
            self.assertIn("tac", slots)
            self.assertIn("parcool", slots)
            self.assertIn("carryon", slots)
            self.assertIn("swem", slots)
            self.assertIn("tlm", slots)
            self.assertIn("fp_arm", slots)
            with open(os.path.join(pack_dir, "controller", "combat_and_idle.json"), encoding="utf-8") as stream:
                self.assertTrue(json.load(stream)["animation_controllers"])

            res_audit = subprocess.run(
                [sys.executable, os.path.join(scripts, "audit_ysm.py"), pack_dir],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_audit.returncode, 0, res_audit.stdout + res_audit.stderr)
            self.assertNotIn("Dangling controller", res_audit.stdout)
            self.assertNotIn("Low geometry complexity", res_audit.stdout)

            res_pack = subprocess.run(
                [sys.executable, os.path.join(scripts, "pack_ysm.py"), pack_dir, out_zip, "--auto-fix"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_pack.returncode, 0, res_pack.stderr)
            self.assertTrue(os.path.exists(out_zip))

            # Second pack without --force must fail cleanly
            res_ow = subprocess.run(
                [sys.executable, os.path.join(scripts, "pack_ysm.py"), pack_dir, out_zip],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_ow.returncode, 0)

            res_ren = subprocess.run(
                [
                    sys.executable,
                    os.path.join(scripts, "render_3view.py"),
                    os.path.join(pack_dir, "models", "main.json"),
                    os.path.join(pack_dir, "textures", "default.png"),
                    out_png,
                    "--title", "Base Rig Test",
                    "--audit-crops", crops_dir,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_ren.returncode, 0, res_ren.stderr)
            self.assertTrue(os.path.exists(out_png))


if __name__ == "__main__":
    unittest.main()
