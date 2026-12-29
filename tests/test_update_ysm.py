"""Exercise an isolated instance with synthetic, receipt-bound character ZIPs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from test_ysm_toolkit import make_synthetic_pack

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/ysm/scripts"
sys.path.insert(0, str(SCRIPTS))
import delivery
import update_ysm


class UpdateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.target = self.base / "custom"
        self.target.mkdir()
        (self.target / "unrelated.zip").write_bytes(b"leave alone")
        self.backup = self.base / "rollback"
        self.stable = self.character("Mage.zip", "Mage.zip")
        self.renamed = self.character("Scout_v1.zip", "Scout_v2.zip")
        self.batch = [self.stable, self.renamed]
        self.previous = delivery.inventory(self.target)

    def character(self, old, new):
        root = self.base / Path(old).stem
        make_synthetic_pack(root)
        prior = self.target / old
        archive = self.base / new
        receipt = archive.with_suffix(".json")
        for version, dest in enumerate((prior, archive), 1):
            manifest = root / "ysm.json"
            doc = json.loads(manifest.read_bytes())
            doc["metadata"].update(name=root.name, tips=f"revision {version}")
            manifest.write_text(json.dumps(doc), encoding="utf-8")
            with zipfile.ZipFile(dest, "x") as bundle:
                for name in delivery.inventory(root):
                    bundle.write(root / name, name)
        record = delivery.snapshot(root, receipt, archive=archive, ysm=True)
        receipt.write_text(json.dumps(record), encoding="utf-8")
        return old, delivery.file_digest(prior), archive, receipt

    def run_cli(self, *flags, success=True):
        cmd = [sys.executable, SCRIPTS / "update_ysm.py", self.target]
        for row in self.batch:
            cmd.extend(["--replace", *row])
        result = subprocess.run([*cmd, *flags], capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return result

    def test_plan_apply_and_verify_actual_instance(self):
        self.assertIn("no writes", self.run_cli().stdout)
        self.assertEqual(delivery.inventory(self.target), self.previous)
        self.assertFalse(self.backup.exists())
        self.run_cli("--apply", self.backup)
        self.run_cli("--check")
        installed = json.loads((self.backup / "installed.json").read_bytes())["installed"]
        self.assertEqual(installed, {a.name: delivery.file_digest(a) for _, _, a, _ in self.batch})
        self.assertEqual(delivery.inventory(self.target), {
            **installed, "unrelated.zip": self.previous["unrelated.zip"],
        })
        for old, digest, _, _ in self.batch:
            self.assertEqual(delivery.file_digest(self.backup / old), digest)
        retired = self.target / self.renamed[0]
        retired.write_bytes((self.backup / retired.name).read_bytes())
        self.assertIn(retired.name, self.run_cli("--check", success=False).stderr)
        retired.unlink()
        (self.target / self.stable[0]).write_bytes(b"changed on disk")
        self.assertIn(self.stable[0], self.run_cli("--check", success=False).stderr)

    def test_stale_inputs_stop_the_whole_batch_before_writing(self):
        old, digest, archive, receipt = self.renamed
        for row in [(old, "0" * 64, archive, receipt), (old, digest, archive, self.stable[3]),
                    ("../Scout.zip", digest, archive, receipt), ("mage.ZIP", digest, archive, receipt)]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                update_ysm.update(self.target, [self.stable, row], backup=self.backup)
        with zipfile.ZipFile(archive, "a") as bundle:
            bundle.comment = b"same members, different ZIP"
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            update_ysm.update(self.target, self.batch, backup=self.backup)
        self.assertFalse(self.backup.exists())
        self.assertEqual(delivery.inventory(self.target), self.previous)

    def test_no_overwrite_of_existing_backup_or_unmapped_target(self):
        with self.assertRaises(ValueError):
            update_ysm.update(self.target, self.batch, backup=self.target / "rollback")
        with self.assertRaises(FileExistsError):
            update_ysm.update(self.target, self.batch, backup=self.base)
        (self.target / self.renamed[2].name).write_bytes(b"other character")
        before = delivery.inventory(self.target)
        with self.assertRaises(FileExistsError):
            update_ysm.update(self.target, self.batch, backup=self.backup)
        self.assertEqual(delivery.inventory(self.target), before)
        self.assertFalse(self.backup.exists())

    def test_new_name_occupied_after_preflight_is_preserved(self):
        link = update_ysm.os.link
        competing = self.target / self.renamed[2].name

        def occupy_before_link(src, dst):
            if dst == competing:
                competing.write_bytes(b"separate install")
            link(src, dst)

        with patch.object(update_ysm.os, "link", side_effect=occupy_before_link):
            with self.assertRaises(FileExistsError):
                update_ysm.update(self.target, self.batch, backup=self.backup)
        self.assertEqual(competing.read_bytes(), b"separate install")
        self.assertEqual(delivery.inventory(self.target), {
            **self.previous, competing.name: delivery.file_digest(competing),
        })

    def test_failed_second_switch_restores_first_and_retracts_new_name(self):
        replace = update_ysm.os.replace

        def fail_on_retire(src, dst):
            if src == self.target / self.renamed[0]:
                raise PermissionError("busy pack")
            replace(src, dst)

        with patch.object(update_ysm.os, "replace", side_effect=fail_on_retire):
            with self.assertRaisesRegex(PermissionError, "busy pack"):
                update_ysm.update(self.target, self.batch, backup=self.backup)
        self.assertEqual(delivery.inventory(self.target), self.previous)
        self.assertFalse((self.backup / "installed.json").exists())

    def test_failed_receipt_write_rolls_back_both_kinds_of_replacement(self):
        dump = json.dump

        def fail_install(record, stream, **kwargs):
            if "installed" in record:
                stream.write("{")
                raise OSError("disk full")
            dump(record, stream, **kwargs)

        with patch.object(json, "dump", side_effect=fail_install):
            with self.assertRaisesRegex(OSError, "disk full"):
                update_ysm.update(self.target, self.batch, backup=self.backup)
        self.assertEqual(delivery.inventory(self.target), self.previous)
        self.assertFalse((self.backup / "installed.json").exists())
        self.assertTrue((self.backup / "before.json").is_file())
