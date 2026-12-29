"""Synthetic regression checks for reviewed inputs, archive bytes and rollback."""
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
import audit_ysm
import delivery
import pack_ysm


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.root = self.base / "runtime"
        make_synthetic_pack(self.root)
        self.archive = self.base / "model.zip"
        self.receipt = self.base / "receipt.json"
        self.preview = self.base / "front.png"
        self.preview.write_bytes((self.root / "textures/default.png").read_bytes())

    def run_receipt(self, operation, success):
        result = subprocess.run(
            [sys.executable, SCRIPTS / "delivery.py", operation, self.root, self.receipt,
             "--ysm", "--zip", self.archive, "--evidence", self.preview],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return result.stderr

    def test_round_trip_and_stale_preview(self):
        (self.root / "_preview_ignore.png").write_bytes(b"draft")
        pack_ysm.pack_ysm(self.root, self.archive)
        self.run_receipt("record", True)
        frozen = self.receipt.read_bytes()
        doc = json.loads(frozen)
        self.assertNotIn("_preview_ignore.png", doc["runtime"])
        self.assertNotIn(str(self.base), str(doc))
        self.assertEqual(doc["zip_sha256"], delivery.file_digest(self.archive))
        self.run_receipt("verify", True)
        self.preview.write_bytes(b"updated")
        self.assertIn("front.png", self.run_receipt("verify", False))
        self.run_receipt("record", False)
        self.assertEqual(self.receipt.read_bytes(), frozen)

    def test_repacked_zip_requires_fresh_receipt(self):
        pack_ysm.pack_ysm(self.root, self.archive)
        self.run_receipt("record", True)
        with zipfile.ZipFile(self.archive, "a") as zf:
            zf.comment = b"changed archive; same members"
        self.assertIn("zip_sha256", self.run_receipt("verify", False))

    def test_changed_runtime_and_wrong_archive_members(self):
        pack_ysm.pack_ysm(self.root, self.archive)
        path = self.root / "models/main.json"
        path.write_bytes(path.read_bytes() + b"\n")
        self.assertIn("models/main.json", self.run_receipt("record", False))
        self.assertFalse(self.receipt.exists())
        with zipfile.ZipFile(self.archive, "w") as zf:
            zf.writestr("extra.json", b"{}")
        self.assertIn("Unexpected ZIP member", self.run_receipt("record", False))
        with zipfile.ZipFile(self.archive, "w"):
            pass
        self.assertIn("ZIP members", self.run_receipt("record", False))

    def test_duplicate_and_crc_errors(self):
        with zipfile.ZipFile(self.archive, "w") as zf:
            zf.writestr("sample", b"original-bytes")
            with self.assertWarns(UserWarning):
                zf.writestr("sample", b"duplicate")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            delivery.verify_archive(self.archive, {})
        with zipfile.ZipFile(self.archive, "w", zipfile.ZIP_STORED) as zf:
            zf.writestr("sample", b"original-bytes")
        self.archive.write_bytes(self.archive.read_bytes().replace(b"original-bytes", b"modified-bytes"))
        with self.assertRaises(zipfile.BadZipFile):
            delivery.verify_archive(self.archive, {"sample": "not used"})

    def test_output_must_be_separate_from_input(self):
        with self.assertRaises(ValueError):
            pack_ysm.pack_ysm(self.root, self.root / "out.zip")
        with self.assertRaises(ValueError):
            delivery.snapshot(self.root, self.root / "review.json")
        with self.assertRaises(ValueError):
            delivery.snapshot(self.root, self.receipt, [self.preview, self.preview])
        with self.assertRaises(ValueError):
            delivery.snapshot(self.root, self.receipt, [self.base])

    def test_failed_check_preserves_previous_archive(self):
        self.archive.write_bytes(b"previous")
        with patch.object(pack_ysm, "verify_archive", side_effect=ValueError("check failed")):
            with self.assertRaisesRegex(ValueError, "check failed"):
                pack_ysm.pack_ysm(self.root, self.archive, force=True)
        self.assertEqual(self.archive.read_bytes(), b"previous")

    def test_write_failure_does_not_publish_partial_zip(self):
        original = pack_ysm.shutil.copyfileobj

        def interrupt(source, target, *args, **kwargs):
            if getattr(target, "name", None) == str(self.archive):
                target.write(b"partial")
                raise OSError("write failed")
            return original(source, target, *args, **kwargs)

        with patch.object(pack_ysm.shutil, "copyfileobj", side_effect=interrupt):
            with self.assertRaisesRegex(OSError, "write failed"):
                pack_ysm.pack_ysm(self.root, self.archive)
        self.assertFalse(self.archive.exists())

    def test_missing_secondary_texture_and_invalid_manifest_fail(self):
        manifest = self.root / "ysm.json"
        doc = json.loads(manifest.read_text(encoding="utf-8"))
        doc["files"]["player"]["texture"].append({"uv": "textures/missing.png"})
        manifest.write_text(json.dumps(doc), encoding="utf-8")
        issues, _ = audit_ysm.audit_pack(self.root)
        self.assertIn("textures/missing.png", str(issues))
        manifest.write_bytes(b"{")
        issues, _ = audit_ysm.audit_pack(self.root)
        self.assertIn("Invalid YSM input", str(issues))

    def test_excluded_required_file_fails_archive_audit(self):
        manifest = self.root / "ysm.json"
        doc = json.loads(manifest.read_text(encoding="utf-8"))
        doc["files"]["player"]["texture"] = ["textures/audit_default.png"]
        (self.root / "textures/default.png").rename(self.root / "textures/audit_default.png")
        manifest.write_text(json.dumps(doc), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Packed ZIP failed audit"):
            pack_ysm.pack_ysm(self.root, self.archive)
        self.assertFalse(self.archive.exists())
