"""Keep public entry points, documentation and supported commands in sync."""
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
YSM = ROOT / "skills/ysm"
LEGACY_YSM = {
    "add_iss_hooks.py", "audit_ysm.py", "generate_base_rig.py", "pack_ysm.py",
    "render_3view.py", "scaffold_animations.py", "update_ysm.py",
}


def commands(path):
    return [line for line in (ROOT / path).read_text(encoding="utf-8").splitlines()
            if line.startswith(("python ", "python3 "))]


class RepositoryTests(unittest.TestCase):
    def test_local_document_links_resolve(self):
        for base in (ROOT, YSM):
            for doc in [*base.glob("*.md"), *(base / "references").glob("*.md")]:
                text = doc.read_text(encoding="utf-8")
                for target in re.findall(r"\]\(([^)\s]+)\)", text):
                    path, _, anchor = target.partition("#")
                    if not path or path.startswith(("http://", "https://", "mailto:")):
                        continue
                    with self.subTest(document=doc.relative_to(ROOT), link=target):
                        resolved = (doc.parent / path).resolve()
                        self.assertTrue(resolved.is_relative_to(base))
                        self.assertTrue(resolved.exists())
                        if anchor:
                            self.assertIn(f'id="{anchor}"', resolved.read_text(encoding="utf-8"))

    def test_skill_routes_every_cli_and_reference(self):
        self.assertIn("](skills/ysm/SKILL.md)", (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        for base, name in ((ROOT, "model-craft"), (YSM, "ysm")):
            skill = (base / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(skill.startswith(f"---\nname: {name}\ndescription: "))
            paths = re.findall(r"(?:skills/ysm/)?(?:scripts|references|templates|assets|viewer)/[\w./-]+", skill)
            for path in paths:
                with self.subTest(skill=name, route=path):
                    self.assertTrue((base / path).exists())
            for path in [*base.glob("scripts/*.py"), *base.glob("references/*.md")]:
                if base == ROOT and path.name in LEGACY_YSM | {"ysm-three-view-review.md"}:
                    # Forwarders must point at an entry covered by the child router.
                    self.assertTrue((YSM / path.relative_to(ROOT)).is_file())
                else:
                    self.assertIn(path.relative_to(base).as_posix(), paths)

    def test_standalone_distribution(self):
        self.assertEqual((ROOT / "LICENSE").read_bytes(), (YSM / "LICENSE").read_bytes())
        self.assertIn("-r skills/ysm/requirements.txt", (ROOT / "requirements.txt").read_text(encoding="utf-8"))
        self.assertTrue((YSM / "requirements.txt").is_file())
        for filename in ("templates/ysm-cc0-default/ysm.json", "templates/ysm-cc0-default-boy/main.json",
                         "assets/controller_combat_template.json", "viewer/index.html"):
            self.assertTrue((YSM / filename).is_file(), filename)

    def test_bilingual_cli_examples_match(self):
        english = commands("README.md")
        self.assertTrue(english)
        self.assertEqual(english, commands("README.zh-CN.md"))
        example = [line.replace("skills/ysm/", "") for line in english if " --ysm " in line or "skills/ysm/scripts/" in line]
        child = commands(YSM / "SKILL.md")
        self.assertEqual(example, [line for line in child if "scripts/" in line])
        for steps in (english, child):
            pack = next(line for line in steps if "scripts/pack_ysm.py" in line)
            self.assertNotIn("--auto-fix", pack)
            self.assertTrue(any("scripts/delivery.py verify" in step for step in steps))

    def test_cli_help_and_documented_options(self):
        # Never execute commands from Markdown. Run only the known local CLIs with --help.
        options = {}
        for base in (ROOT, YSM):
            for script in (base / "scripts").glob("*.py"):
                result = subprocess.run([sys.executable, script, "--help"], capture_output=True,
                                        text=True, timeout=30, cwd=base)
                self.assertEqual(result.returncode, 0, result.stderr)
                options[script] = set(re.findall(r"--[\w-]+", result.stdout))
        for name in LEGACY_YSM | {"delivery.py"}:
            self.assertEqual(options[ROOT / "scripts" / name], options[YSM / "scripts" / name], name)
        for base in (ROOT, YSM):
            for doc in (base / "SKILL.md", base / "references/delivery.md", *base.glob("README.md")):
                for command in commands(doc):
                    _, script, *args = shlex.split(command)
                    if script == "-m":
                        continue
                    self.assertIn(base / script, options)
                    for arg in args:
                        if arg.startswith("--"):
                            self.assertIn(arg.split("=")[0], options[base / script], command)

    def test_legacy_imports_and_failure_from_unrelated_directory(self):
        # Existing callers put only the old scripts directory on sys.path and inspect __file__.
        probe = """
import sys
from pathlib import Path
scripts = Path(sys.argv[1])
sys.path.insert(0, str(scripts))
before = sys.path.copy()
import audit_ysm, delivery, pack_ysm, render_3view, update_ysm
assert Path(update_ysm.__file__).parent == scripts
assert pack_ysm.audit_pack is audit_ysm.audit_pack
assert audit_ysm.make_R_ysm is render_3view.make_R_ysm
assert delivery.verify_archive is update_ysm.verify_archive
assert sys.path == before
"""
        with tempfile.TemporaryDirectory() as td:
            result = subprocess.run([sys.executable, "-c", probe, ROOT / "scripts"], cwd=td,
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            for base in (ROOT, YSM):
                result = subprocess.run([sys.executable, base / "scripts/delivery.py", "verify", ".", "missing.json"],
                                        cwd=td, capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("No runtime files found", result.stderr)
