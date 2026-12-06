#!/usr/bin/env python3
"""YSM 1.20.1 Model Integrity Auditor & Auto-Fixer.

Checks an unpacked YSM directory or .zip archive for common in-game bugs:
  1. Orphan parent bones
  2. Per-Face UV cubes retaining `"mirror": true` (causes inverted lighting / black shadows in-game!)
  3. Out-of-bounds UV coordinates
  4. Invisible held-item trap (RightHandLocator or its parent wrapper scaled to 0 by default in arm.animation.json)
  5. Texture size, quadrant pixel usage, and texel density (px/MC-unit) summary
  6. ysm.json metadata, ysmGlow count, and ISS animation registration

Usage:
  python3 scripts/audit_ysm.py <pack_dir_or_zip> [--fix]
"""

import argparse
import io
import json
import os
import sys
import zipfile
from collections import Counter

import numpy as np
from PIL import Image


def load_pack_files(path):
    """Returns (is_zip, files_dict_or_root) and helper readers."""
    if os.path.isdir(path):
        def read_bytes(rel):
            fp = os.path.join(path, rel)
            return open(fp, 'rb').read() if os.path.exists(fp) else None

        def list_files():
            out = []
            for r, _, fs in os.walk(path):
                for fn in fs:
                    out.append(os.path.relpath(os.path.join(r, fn), path).replace('\\', '/'))
            return sorted(out)

        return False, list_files, read_bytes
    elif zipfile.is_zipfile(path):
        zf = zipfile.ZipFile(path, 'r')
        names = sorted(zf.namelist())
        # Support optional single root folder inside zip
        prefix = ''
        if not any(n == 'ysm.json' for n in names):
            for n in names:
                if n.endswith('/ysm.json'):
                    prefix = n[:-len('ysm.json')]
                    break

        def read_bytes(rel):
            key = prefix + rel
            return zf.read(key) if key in zf.namelist() else None

        def list_files():
            return [n[len(prefix):] for n in names if n.startswith(prefix) and not n.endswith('/')]

        return True, list_files, read_bytes
    else:
        raise FileNotFoundError(f"Not a directory or zip file: {path}")


def audit_pack(path, auto_fix=False):
    is_zip, list_files, read_bytes = load_pack_files(path)
    if auto_fix and is_zip:
        print("[WARN] --fix only modifies unpacked directories; ignoring --fix on .zip archive.")
        auto_fix = False

    files = list_files()
    issues = []
    warnings = []

    # 1. ysm.json
    ysm_raw = read_bytes('ysm.json')
    if not ysm_raw:
        issues.append("Missing ysm.json")
        ysm = {}
    else:
        ysm = json.loads(ysm_raw.decode('utf-8'), strict=False)

    # 2. Locate main model & primary texture
    main_rel = ysm.get('files', {}).get('player', {}).get('model', {}).get('main', 'models/main.json')
    main_raw = read_bytes(main_rel)
    if not main_raw:
        issues.append(f"Missing main model: {main_rel}")
        return issues, warnings

    model = json.loads(main_raw.decode('utf-8'))
    geo = model['minecraft:geometry'][0]
    desc = geo['description']
    uv_w = desc.get('texture_width', 256)
    uv_h = desc.get('texture_height', 256)
    bones = geo['bones']
    bmap = {b['name']: b for b in bones}

    # Check orphan bones
    orphans = [b['name'] for b in bones if b.get('parent') and b['parent'] not in bmap]
    if orphans:
        issues.append(f"Orphan bones ({len(orphans)}): {orphans[:10]}")

    # Check mirror: true on Per-Face UV cubes (CRITICAL IN-GAME BLACK SHADOW BUG!)
    mirror_perface = []
    oob_uv = 0
    total_cubes = 0
    for b in bones:
        for idx, c in enumerate(b.get('cubes', [])):
            total_cubes += 1
            u = c.get('uv')
            if c.get('mirror') and isinstance(u, dict):
                mirror_perface.append((b['name'], idx))
                if auto_fix:
                    del c['mirror']
            if isinstance(u, dict):
                for fd in u.values():
                    if isinstance(fd, dict) and 'uv' in fd and 'uv_size' in fd:
                        u0, v0 = fd['uv']
                        uw, vh = fd['uv_size']
                        if min(u0, u0 + uw) < -0.5 or max(u0, u0 + uw) > uv_w + 0.5 or min(v0, v0 + vh) < -0.5 or max(v0, v0 + vh) > uv_h + 0.5:
                            oob_uv += 1

    if mirror_perface and not auto_fix:
        issues.append(
            f"CRITICAL: {len(mirror_perface)} Per-Face UV cubes have `mirror: true` "
            f"(causes inverted normals / single-side black shadows in Minecraft!). Run with --fix."
        )
    elif mirror_perface and auto_fix:
        print(f"[FIXED] Stripped `mirror: true` from {len(mirror_perface)} Per-Face UV cubes.")

    if oob_uv > 0:
        warnings.append(f"Found {oob_uv} face UVs slightly outside [0..{uv_w}, 0..{uv_h}]")

    # Save auto-fixed main.json
    if auto_fix and mirror_perface:
        with open(os.path.join(path, main_rel), 'w', encoding='utf-8') as f:
            json.dump(model, f, ensure_ascii=False, separators=(',', ':'))

    # 3. Check generic RightHandLocator invisible-weapon trap
    arm_rel = ysm.get('files', {}).get('player', {}).get('animation', {}).get('arm', 'animations/arm.animation.json')
    arm_raw = read_bytes(arm_rel)
    if arm_raw and 'RightHandLocator' in bmap:
        arm_txt = arm_raw.decode('utf-8', errors='ignore')
        rhl_parent = bmap['RightHandLocator'].get('parent', '')
        for chk_bn in filter(None, ['RightHandLocator', rhl_parent]):
            if f'"{chk_bn}"' in arm_txt and '==1)?1:0' in arm_txt.replace(' ', ''):
                warnings.append(
                    f"CHECK HELD WEAPON VISIBILITY: `{chk_bn}` uses a conditional scale expression in `{arm_rel}` "
                    "that hides vanilla weapons when its roaming toggle is 0. Verify a custom weapon bone is populated or invert the default."
                )
                break

    # 4. Texture & texel density summary
    tex_entries = ysm.get('files', {}).get('player', {}).get('texture', [])
    tex_rel = None
    if tex_entries:
        first = tex_entries[0]
        tex_rel = first['uv'] if isinstance(first, dict) else first
    if not tex_rel:
        tex_rel = next((f for f in files if f.endswith('.png') and 'textures/' in f), None)

    tex_info = "N/A"
    if tex_rel:
        traw = read_bytes(tex_rel)
        if traw:
            im = Image.open(io.BytesIO(traw)).convert('RGBA')
            tw, th = im.size
            sx, sy = tw / uv_w, th / uv_h
            arr = np.array(im)
            a = arr[:, :, 3] > 0
            hm, wm = th // 2, tw // 2
            q_tl = int(np.sum(a[:hm, :wm]))
            q_tr = int(np.sum(a[:hm, wm:]))
            q_bl = int(np.sum(a[hm:, :wm]))
            q_br = int(np.sum(a[hm:, wm:]))
            dens = []
            for b in bones:
                for c in b.get('cubes', []):
                    sz = c['size']
                    u = c.get('uv')
                    if isinstance(u, list):
                        dens.append(sx)
                    elif isinstance(u, dict):
                        for fn, fd in u.items():
                            if not isinstance(fd, dict) or 'uv_size' not in fd:
                                continue
                            uw, vh = abs(fd['uv_size'][0]), abs(fd['uv_size'][1])
                            bw, bh = (abs(sz[0]), abs(sz[1])) if fn in ('north', 'south') else ((abs(sz[2]), abs(sz[1])) if fn in ('east', 'west') else (abs(sz[0]), abs(sz[2])))
                            if bw > 0.25 and uw > 0:
                                dens.append((uw * sx) / bw)
                            if bh > 0.25 and vh > 0:
                                dens.append((vh * sy) / bh)
            med_d = float(np.median(dens)) if dens else 0.0
            p90_d = float(np.percentile(dens, 90)) if dens else 0.0
            tex_info = (
                f"{tex_rel} ({tw}x{th}, UV {uv_w}x{uv_h}) | "
                f"quadrants TL={q_tl} TR={q_tr} BL={q_bl} BR={q_br} | "
                f"density median={med_d:.2f} (~{16*med_d:.0f}x), p90={p90_d:.2f} (~{16*p90_d:.0f}x)"
            )

    glow_cnt = sum(1 for b in bones if b['name'].startswith('ysmGlow'))
    has_iss = 'iss' in ysm.get('files', {}).get('player', {}).get('animation', {})
    btns = len(ysm.get('properties', {}).get('extra_animation_buttons', []))

    print(f"=== YSM AUDIT: {path} ===")
    print(f"  Name      : {ysm.get('metadata', {}).get('name', '(unnamed)')}")
    print(f"  Geometry  : {len(bones)} bones ({glow_cnt} ysmGlow), {total_cubes} cubes, orphans={len(orphans)}")
    print(f"  Texture   : {tex_info}")
    print(f"  YSM Extras: wheel_buttons={btns}, iss_registered={has_iss}")
    for w in warnings:
        print(f"  [WARN]  {w}")
    for e in issues:
        print(f"  [ERROR] {e}")
    if not issues:
        print("  [PASS] Zero critical integrity errors.")
    return issues, warnings


def main():
    ap = argparse.ArgumentParser(description="Audit and optionally auto-fix a YSM 1.20.1 model package.")
    ap.add_argument('path', help="Path to unpacked YSM directory or .zip file")
    ap.add_argument('--fix', action='store_true', help="Auto-fix mirror+Per-Face UV and orphan knee bones in place")
    args = ap.parse_args()
    issues, _ = audit_pack(args.path, auto_fix=args.fix)
    sys.exit(1 if issues else 0)


if __name__ == '__main__':
    main()
