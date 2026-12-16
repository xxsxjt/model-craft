#!/usr/bin/env python3
"""Record or verify the bytes of a runtime tree, optional ZIP and review evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import zipfile


def digest(stream):
    result = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        result.update(chunk)
    return result.hexdigest()


def file_digest(path):
    with path.open("rb") as stream:
        return digest(stream)


def check_plain(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400):
        raise ValueError(f"Link or reparse point not supported: {path}")
    if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
        raise ValueError(f"Not a regular file or directory: {path}")


def files_under(root):
    """Walk only ordinary files. Do not silently ignore unreadable subdirectories."""
    check_plain(root)
    for path in sorted(root.iterdir()):
        check_plain(path)
        if path.is_dir():
            yield from files_under(path)
        else:
            yield path


def inventory(root, *, ysm=False):
    files = {}
    for path in files_under(root):
        if ysm and path.name.startswith(("_preview_", "audit_")):
            continue
        name = path.relative_to(root).as_posix()
        files[name] = file_digest(path)
    if not files:
        raise ValueError("No runtime files found")
    return files


def require_same(expected, actual, label):
    if actual != expected:
        changed = sorted(k for k in expected.keys() | actual.keys() if expected.get(k) != actual.get(k))
        raise ValueError(f"{label} mismatch: {changed[:8]}")


def verify_archive(archive, expected):
    """Read each member to EOF (CRC check), without extracting the archive."""
    with zipfile.ZipFile(archive) as zf:
        members = [item for item in zf.infolist() if not item.is_dir()]
        if len(members) != len({item.filename for item in members}):
            raise ValueError("Duplicate ZIP member")
        actual = {}
        for item in members:
            if item.filename not in expected:
                raise ValueError(f"Unexpected ZIP member: {item.filename}")
            with zf.open(item) as stream:
                actual[item.filename] = digest(stream)
        require_same(expected, actual, "ZIP members")


def snapshot(root, receipt, evidence=(), archive=None, *, ysm=False):
    """Use portable names, not local absolute paths, in the receipt."""
    runtime = inventory(root, ysm=ysm)
    outside = [receipt, *evidence] + ([archive] if archive else [])
    for path in outside:
        if path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"Keep receipts, ZIP and evidence outside the runtime tree: {path}")
    reviewed = {}
    for source in evidence:
        check_plain(source)
        if source.is_dir() and (receipt.resolve().is_relative_to(source.resolve())
                                or root.resolve().is_relative_to(source.resolve())):
            raise ValueError("Evidence must not contain the receipt or runtime tree")
        paths = files_under(source) if source.is_dir() else [source]
        for path in paths:
            if path.resolve() == receipt.resolve():
                raise ValueError("Receipt cannot include itself")
            name = path.relative_to(source.parent).as_posix()
            if name in reviewed:
                raise ValueError(f"Duplicate evidence name: {name}")
            reviewed[name] = file_digest(path)
    if evidence and not reviewed:
        raise ValueError("Empty evidence selection")
    result = {"schema": 1, "profile": "ysm" if ysm else "all",
              "runtime": runtime, "evidence": reviewed}
    if archive:
        check_plain(archive)
        verify_archive(archive, runtime)
        result["zip_sha256"] = file_digest(archive)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("operation", choices=("record", "verify"))
    ap.add_argument("root", type=Path, help="Runtime files only")
    ap.add_argument("receipt", type=Path, help="External JSON file (never overwritten)")
    ap.add_argument("--ysm", action="store_true", help="Match pack_ysm.py exclusions")
    ap.add_argument("--zip", type=Path, help="Check exact ZIP contents and whole-file SHA-256")
    ap.add_argument("--evidence", nargs="+", type=Path, default=[], help="External files or folders")
    args = ap.parse_args()
    try:
        current = snapshot(args.root, args.receipt, args.evidence, args.zip, ysm=args.ysm)
        if args.operation == "record":
            with args.receipt.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(current, stream, sort_keys=True, ensure_ascii=False, indent=2)
                stream.write("\n")
        else:
            saved = json.loads(args.receipt.read_text(encoding="utf-8"))
            if not isinstance(saved, dict):
                raise ValueError("Invalid receipt")
            for key in ("runtime", "evidence"):
                if not isinstance(saved.get(key), dict):
                    raise ValueError(f"Missing or malformed {key} map")
                require_same(saved[key], current[key], key)
            require_same(saved, current, "Receipt")
        print(f"[OK] {args.operation}: {len(current['runtime'])} runtime, "
              f"{len(current['evidence'])} evidence file(s)")
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
