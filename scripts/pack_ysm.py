#!/usr/bin/env python3
"""Safe Non-Overwriting YSM 1.20.1 Packer.

Runs audit_ysm.py before zipping and refuses to overwrite an existing .zip
unless --force is explicitly provided.

Usage:
  python3 scripts/pack_ysm.py <pack_dir> <out_zip> [--auto-fix] [--force]
"""

import argparse
import os
import sys
import zipfile

from audit_ysm import audit_pack


def pack_ysm(pack_dir, out_zip, auto_fix=False, force=False):
    if os.path.exists(out_zip) and not force:
        print(f"[ABORT] Output already exists: {out_zip} (pass --force to overwrite, or pick a new versioned filename)")
        sys.exit(2)

    issues, _ = audit_pack(pack_dir, auto_fix=auto_fix)
    if issues:
        print("[ABORT] Refusing to pack due to critical audit errors above. Fix them or pass --auto-fix.")
        sys.exit(1)

    os.makedirs(os.path.dirname(os.path.abspath(out_zip)), exist_ok=True)
    with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(pack_dir):
            for fn in sorted(files):
                if fn.startswith('_preview_') or fn.startswith('audit_'):
                    continue
                fp = os.path.join(root, fn)
                zf.write(fp, os.path.relpath(fp, pack_dir))
    print(f"[PACKED] {out_zip} ({os.path.getsize(out_zip) / 1024:.1f} KB)")


def main():
    ap = argparse.ArgumentParser(description="Validate and safely pack a YSM 1.20.1 directory into a .zip archive.")
    ap.add_argument('pack_dir', help="Unpacked YSM model directory")
    ap.add_argument('out_zip', help="Destination .zip path")
    ap.add_argument('--auto-fix', action='store_true', help="Auto-fix mirror+Per-Face UV and orphan knees before packing")
    ap.add_argument('--force', action='store_true', help="Allow overwriting an existing output zip")
    args = ap.parse_args()
    pack_ysm(args.pack_dir, args.out_zip, auto_fix=args.auto_fix, force=args.force)


if __name__ == '__main__':
    main()
