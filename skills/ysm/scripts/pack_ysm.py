#!/usr/bin/env python3
"""Validate, package and check a YSM runtime directory.

Runs audit_ysm.py before zipping and refuses to overwrite an existing .zip
unless --force is explicitly provided.

Usage:
  python3 scripts/pack_ysm.py <pack_dir> <out_zip> [--auto-fix] [--force]
"""

import argparse
import os
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile

if __package__:
    from .audit_ysm import audit_pack
    from .delivery import inventory, require_same, verify_archive
else:
    from audit_ysm import audit_pack
    from delivery import inventory, require_same, verify_archive


def pack_ysm(pack_dir, out_zip, auto_fix=False, force=False):
    root, dest = Path(pack_dir), Path(out_zip)
    if not root.is_dir() or dest.suffix.lower() != ".zip":
        raise ValueError("Expected a runtime directory and a .zip destination")
    if dest.resolve().is_relative_to(root.resolve()) or dest.is_symlink():
        raise ValueError("Choose a ZIP outside the input directory, not a link")
    if dest.exists() and not force:
        raise FileExistsError(f"Output already exists: {dest}; pick a new version")

    before = inventory(root, ysm=True)
    issues, _ = audit_pack(str(root), auto_fix=auto_fix)
    if issues:
        raise ValueError(f"Input failed audit: {issues[0]}")
    if auto_fix:
        before = inventory(root, ysm=True)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        staged = Path(temp) / "candidate.zip"
        with zipfile.ZipFile(staged, "x", zipfile.ZIP_DEFLATED) as zf:
            for name in sorted(before):
                zf.write(root / name, name)
        verify_archive(staged, before)
        issues, _ = audit_pack(str(staged))
        if issues:
            raise ValueError(f"Packed ZIP failed audit: {issues[0]}")
        require_same(before, inventory(root, ysm=True), "Runtime changed during packaging")
        if force:
            os.replace(staged, dest)
        else:
            # Exclusive creation also protects a destination created during the audit.
            with staged.open("rb") as source:
                target = dest.open("xb")
                try:
                    with target:
                        shutil.copyfileobj(source, target)
                except BaseException:
                    dest.unlink()
                    raise
    print(f"[PACKED] {dest} ({dest.stat().st_size / 1024:.1f} KB)")


def main():
    ap = argparse.ArgumentParser(description="Audit a YSM directory and verify its ZIP contents.")
    ap.add_argument('pack_dir', help="Unpacked YSM model directory")
    ap.add_argument('out_zip', help="Destination .zip path")
    ap.add_argument('--auto-fix', action='store_true', help="Modify Per-Face UV mirror flags in the input before packing")
    ap.add_argument('--force', action='store_true', help="Allow overwriting an existing output zip")
    args = ap.parse_args()
    try:
        pack_ysm(args.pack_dir, args.out_zip, auto_fix=args.auto_fix, force=args.force)
    except FileExistsError as exc:
        ap.error(str(exc))
    except (ValueError, OSError, zipfile.BadZipFile) as exc:
        sys.exit(f"[ABORT] {exc}")


if __name__ == '__main__':
    main()
