#!/usr/bin/env python3
"""Plan, apply or check exact replacements of already installed YSM ZIPs."""

import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import sys
import tempfile
import zipfile

if __package__:
    from .delivery import check_plain, file_digest, verify_archive
else:
    from delivery import check_plain, file_digest, verify_archive


def plain_path(path):
    path = Path(path).absolute()
    for parent in reversed(path.parents):
        check_plain(parent)
    check_plain(path)
    return path.resolve(strict=True)


def check_hash(path, expected):
    check_plain(path)
    if not path.is_file() or file_digest(path) != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")


def reviewed_zip(archive, receipt):
    """Bind the ZIP to a previously verified delivery, not a new snapshot."""
    saved = json.loads(receipt.read_bytes())
    if not (isinstance(saved, dict) and saved.get("schema") == 1
            and saved.get("profile") == "ysm" and isinstance(saved.get("runtime"), dict)
            and "ysm.json" in saved["runtime"] and isinstance(saved.get("evidence"), dict)):
        raise ValueError(f"Expected a YSM delivery receipt for one character: {receipt}")
    check_hash(archive, saved.get("zip_sha256"))
    verify_archive(archive, saved["runtime"])
    return saved["zip_sha256"]


def prepare(target, replacements):
    before, after, sources = {}, {}, {}
    used = set()
    for old, digest, archive, receipt in replacements:
        archive, receipt = plain_path(archive), plain_path(receipt)
        if archive.is_relative_to(target) or receipt.is_relative_to(target):
            raise ValueError("Keep reviewed ZIPs and receipts outside the instance model directory")
        new = archive.name
        for name in {old, new}:
            if (PureWindowsPath(name).name != name or ":" in name
                    or Path(name).suffix.lower() != ".zip" or name.casefold() in used):
                raise ValueError(f"Invalid or overlapping ZIP name: {name}")
            used.add(name.casefold())
        if not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            raise ValueError(f"Expected the previous SHA-256 for {old}")
        before[old] = digest.lower()
        after[new] = reviewed_zip(archive, receipt)
        sources[old] = archive
    if not sources:
        raise ValueError("No replacements selected")
    return before, after, sources


def check_state(target, expected, excluded):
    for name in excluded.keys() - expected.keys():
        if os.path.lexists(target / name):
            raise FileExistsError(f"Unexpected active name: {name}")
    for name, digest in expected.items():
        check_hash(target / name, digest)


def copy_checked(source, output, digest):
    check_plain(source)
    with source.open("rb") as src, output.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    check_hash(output, digest)


def write_record(path, record):
    pending = path.with_suffix(".tmp")
    with pending.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(record, stream, indent=2, sort_keys=True, ensure_ascii=False)
        stream.write("\n")
    pending.rename(path)


def retract(staged, active):
    if not staged.samefile(active):
        raise RuntimeError(f"Active file changed during rollback: {active}")
    active.unlink()


def apply_batch(target, backup, before, after, sources):
    # Stage on the instance volume. Only the verified backups outlive the update.
    backup = plain_path(backup.parent) / backup.name
    if backup.is_relative_to(target) or backup.name in ("", ".", ".."):
        raise ValueError("Choose a new backup directory outside the instance model directory")
    backup.mkdir()
    with tempfile.TemporaryDirectory(dir=target, prefix=".ysm-") as folder:
        stage = Path(folder)
        for old, archive in sources.items():
            copy_checked(target / old, backup / old, before[old])
            copy_checked(archive, stage / (old + ".next"), after[archive.name])
        write_record(backup / "before.json", {
            "previous": before, "replacements": {k: v.name for k, v in sources.items()},
            "expected": after,
        })
        check_state(target, before, after)
        with ExitStack() as rollback:
            for old, archive in sources.items():
                current, dest = target / old, target / archive.name
                staged, original = stage / (old + ".next"), stage / (old + ".previous")
                check_hash(current, before[old])
                if old == archive.name:
                    copy_checked(backup / old, original, before[old])
                    os.replace(staged, current)
                    rollback.callback(os.replace, original, current)
                else:
                    # Publish exclusively: a late name collision must never be overwritten.
                    os.link(staged, dest)
                    rollback.callback(retract, staged, dest)
                    os.replace(current, original)
                    rollback.callback(os.link, original, current)
            check_state(target, after, before)
            write_record(backup / "installed.json", {"installed": after})
            rollback.pop_all()


def update(target, replacements, *, backup=None, check=False):
    target = plain_path(target)
    if not target.is_dir() or (backup is not None and check):
        raise ValueError("Use an existing model directory and one operation")
    before, after, sources = prepare(target, replacements)
    if check:
        check_state(target, after, before)
        return
    check_state(target, before, after)
    for old, archive in sources.items():
        print(f"{old} -> {archive.name}  {after[archive.name]}")
    if backup is not None:
        apply_batch(target, Path(backup), before, after, sources)


def main():
    parser = argparse.ArgumentParser(description=__doc__ + " Default: read-only plan.")
    parser.add_argument("target", help="Existing instance model directory")
    parser.add_argument("--replace", action="append", nargs=4, required=True,
                        metavar=("OLD_NAME", "OLD_SHA256", "NEW_ZIP", "RECEIPT"),
                        help="Exact installed basename and pinned hash, new archive and receipt; repeat per role")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", metavar="BACKUP_DIR", help="Apply with a fresh external backup")
    mode.add_argument("--check", action="store_true", help="Check installed hashes and retired names only")
    args = parser.parse_args()
    if not args.target.strip() or (args.apply is not None and not args.apply.strip()):
        parser.error("Model and backup paths must not be empty")
    try:
        update(args.target, args.replace, backup=args.apply, check=args.check)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as exc:
        sys.exit(f"[ERROR] {exc}")
    action = "verified" if args.check else "installed" if args.apply else "planned (no writes)"
    print(f"[OK] {action}: {len(args.replace)} replacement(s)")


if __name__ == "__main__":
    main()
