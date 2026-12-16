"""Keep public entry points, documentation and supported commands in sync."""
from pathlib import Path
import re
import shlex
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def commands(path):
    return [line for line in (ROOT / path).read_text(encoding="utf-8").splitlines()
            if line.startswith(("python ", "python3 "))]


class RepositoryTests(unittest.TestCase):
    def test_local_document_links_resolve(self):
        for doc in [*ROOT.glob("*.md"), *(ROOT / "references").glob("*.md")]:
            text = doc.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)\s]+)\)", text):
                path = target.split("#", 1)[0]
                if not path or path.startswith(("http://", "https://", "mailto:")):
                    continue
                with self.subTest(document=doc.name, link=target):
                    resolved = (doc.parent / path).resolve()
                    self.assertTrue(resolved.is_relative_to(ROOT))
                    self.assertTrue(resolved.exists())

    def test_skill_routes_every_cli_and_reference(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: model-craft\n"))
        for pattern in ("scripts/*.py", "references/*.md"):
            for path in ROOT.glob(pattern):
                self.assertIn(path.relative_to(ROOT).as_posix(), skill)
        for path in re.findall(r"(?:scripts|references|templates)/[\w./-]+", skill):
            with self.subTest(route=path):
                self.assertTrue((ROOT / path).exists())

    def test_bilingual_cli_examples_match(self):
        english = commands("README.md")
        self.assertTrue(english)
        self.assertEqual(english, commands("README.zh-CN.md"))
        for doc in ("README.md", "SKILL.md"):
            steps = commands(doc)
            pack = next(line for line in steps if "scripts/pack_ysm.py" in line)
            self.assertNotIn("--auto-fix", pack)
            self.assertTrue(any("scripts/delivery.py verify" in step for step in steps))

    def test_cli_help_and_documented_options(self):
        # Never execute commands from Markdown. Run only the known local CLIs with --help.
        options = {}
        for script in (ROOT / "scripts").glob("*.py"):
            result = subprocess.run([sys.executable, script, "--help"], capture_output=True,
                                    text=True, timeout=30, cwd=ROOT)
            self.assertEqual(result.returncode, 0, result.stderr)
            options["scripts/" + script.name] = set(re.findall(r"--[\w-]+", result.stdout))
        for doc in ("README.md", "SKILL.md", "references/delivery.md"):
            for command in commands(doc):
                _, script, *args = shlex.split(command)
                if script == "-m":
                    continue
                self.assertIn(script, options)
                for arg in args:
                    if arg.startswith("--"):
                        self.assertIn(arg.split("=")[0], options[script], command)
