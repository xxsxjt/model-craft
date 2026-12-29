#!/usr/bin/env python3
"""Exact Bedrock / YSM Orthographic 3-View Renderer (0 deg Front / 90 deg Side / 180 deg Back).

Implements Bedrock's exact rotation order R = Rz(-rz) @ Ry(+ry) @ Rx(-rx),
cube inflate, int(abs(...)) Box-UV truncation, two-pass translucent blending,
optional backface culling for thin translucent planes, and optional 2x close-up audit crops.

Usage:
  python3 scripts/render_3view.py <main.json> <tex.png> <out.png> [options]
"""

import argparse
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw


def make_R_ysm(deg_xyz):
    rx, ry, rz = math.radians(-deg_xyz[0]), math.radians(deg_xyz[1]), math.radians(-deg_xyz[2])
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def render_3view(
    main_json_path,
    tex_png_path,
    out_png_path,
    title="YSM Preview",
    scale=None,
    cy_world=None,
    cull_substrings=None,
    hide_bones=None,
    true_handedness=True,
    audit_crops_dir=None,
):
    with open(main_json_path, 'r', encoding='utf-8') as f:
        model = json.load(f)
    geo = model['minecraft:geometry'][0]
    desc = geo['description']
    uv_w = desc.get('texture_width', 256)
    uv_h = desc.get('texture_height', 256)
    bones = geo['bones']

    tex_im = Image.open(tex_png_path).convert('RGBA')
    tex_arr = np.array(tex_im)
    TH, TW = tex_arr.shape[0], tex_arr.shape[1]
    UV_SX, UV_SY = TW / float(uv_w), TH / float(uv_h)

    hide_set = set(hide_bones or [])
    cull_keys = tuple(cull_substrings or [])
    bmap = {b['name']: b for b in bones}

    def is_hidden(bn):
        cur = bn
        while cur and cur in bmap:
            if cur in hide_set:
                return True
            cur = bmap[cur].get('parent')
        return False

    xf_cache = {}

    def get_xf(bn):
        if bn in xf_cache:
            return xf_cache[bn]
        b = bmap[bn]
        piv = np.array(b.get('pivot', [0, 0, 0]), dtype=np.float64)
        rot = b.get('rotation', [0, 0, 0])
        R_l = make_R_ysm(rot)
        t_l = piv - R_l @ piv
        p = b.get('parent')
        if p and p in bmap:
            Rp, tp = get_xf(p)
            R = Rp @ R_l
            t = Rp @ t_l + tp
        else:
            R, t = R_l, t_l
        xf_cache[bn] = (R, t)
        return R, t

    quads = []
    ys_all = []
    for b in bones:
        if is_hidden(b['name']):
            continue
        Rb, tb = get_xf(b['name'])
        is_cull = any(k in b['name'] for k in cull_keys)
        is_glow = b['name'].startswith('ysmGlow')
        for c in b.get('cubes', []):
            ox, oy, oz = c['origin']
            sx, sy, sz = c['size']
            inf = c.get('inflate', 0.0) or 0.0
            x0, y0, z0 = ox - inf, oy - inf, oz - inf
            x1, y1, z1 = ox + sx + inf, oy + sy + inf, oz + sz + inf
            if 'rotation' in c:
                cpiv = np.array(c.get('pivot', [ox + sx / 2, oy + sy / 2, oz + sz / 2]), dtype=np.float64)
                Rc = make_R_ysm(c['rotation'])
                tc = cpiv - Rc @ cpiv
                R = Rb @ Rc
                t = Rb @ tc + tb
            else:
                R, t = Rb, tb
            fdef = {
                'north': [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)],
                'south': [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
                'east':  [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)],
                'west':  [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
                'up':    [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
                'down':  [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)],
            }
            u = c.get('uv')
            if isinstance(u, list):
                ux, uy = u[0], u[1]
                w, h, d = int(abs(sx)), int(abs(sy)), int(abs(sz))
                fuv = {
                    'north': (ux + d, uy + d, w, h),
                    'south': (ux + d + w + d, uy + d, w, h),
                    'east':  (ux, uy + d, d, h),
                    'west':  (ux + d + w, uy + d, d, h),
                    'up':    (ux + d, uy, w, d),
                    'down':  (ux + d + w, uy, w, d),
                }
            elif isinstance(u, dict):
                fuv = {
                    fn: (fd['uv'][0], fd['uv'][1], fd['uv_size'][0], fd['uv_size'][1])
                    for fn, fd in u.items() if isinstance(fd, dict) and 'uv' in fd
                }
            else:
                continue
            for fn, verts in fdef.items():
                if fn not in fuv:
                    continue
                u0, v0, uw, vh = fuv[fn]
                wv = [R @ np.array(v, dtype=np.float64) + t for v in verts]
                for pt in wv:
                    ys_all.append(pt[1])
                out_n = R @ np.array({
                    'north': (0, 0, -1), 'south': (0, 0, 1),
                    'east': (1, 0, 0), 'west': (-1, 0, 0),
                    'up': (0, 1, 0), 'down': (0, -1, 0)
                }[fn], dtype=np.float64)
                uvs = [
                    (u0 * UV_SX, v0 * UV_SY),
                    ((u0 + uw) * UV_SX, v0 * UV_SY),
                    ((u0 + uw) * UV_SX, (v0 + vh) * UV_SY),
                    (u0 * UV_SX, (v0 + vh) * UV_SY),
                ]
                quads.append((wv, uvs, out_n, is_cull, is_glow))

    if ys_all:
        miny_w, maxy_w = min(ys_all), max(ys_all)
    else:
        miny_w, maxy_w = 0.0, 44.0
    if cy_world is None:
        cy_world = (miny_w + maxy_w) * 0.5
    if scale is None:
        scale = min(440.0 / max(1.0, (maxy_w - miny_w)), 8.6)

    x_sign = 1.0 if true_handedness else -1.0

    def render_yaw(yaw_deg, W=360, H=540):
        bg = np.full((H, W, 3), 24, dtype=np.uint8)
        zbuf = np.full((H, W), -1e9, dtype=np.float32)
        yaw = math.radians(yaw_deg)
        cy, sy = math.cos(yaw), math.sin(yaw)
        cam_dir = np.array([x_sign * sy, 0.0, -cy])
        L = np.array([-0.25, 0.72, -0.65])
        L /= np.linalg.norm(L)
        sheer = []
        for wv, uvs, out_n, is_cull, is_glow in quads:
            if is_cull and float(np.dot(out_n, cam_dir)) <= 0.0:
                continue
            pv = [
                (W * 0.5 + (x_sign * pt[0] * cy + pt[2] * sy) * scale,
                 H * 0.52 - (pt[1] - cy_world) * scale,
                 -(-x_sign * pt[0] * sy + pt[2] * cy))
                for pt in wv
            ]
            shade = 1.0 if (is_cull or is_glow) else (0.78 + 0.22 * max(0.0, abs(float(np.dot(out_n, L)))))
            has_tr = False
            for tri in [(0, 1, 2), (0, 2, 3)]:
                a, b_, c_ = pv[tri[0]], pv[tri[1]], pv[tri[2]]
                ua, ub, uc = uvs[tri[0]], uvs[tri[1]], uvs[tri[2]]
                area = (b_[0] - a[0]) * (c_[1] - a[1]) - (b_[1] - a[1]) * (c_[0] - a[0])
                if abs(area) < 0.2:
                    continue
                minx = max(0, int(math.floor(min(a[0], b_[0], c_[0]))))
                maxx = min(W - 1, int(math.ceil(max(a[0], b_[0], c_[0]))))
                miny = max(0, int(math.floor(min(a[1], b_[1], c_[1]))))
                maxy = min(H - 1, int(math.ceil(max(a[1], b_[1], c_[1]))))
                if minx > maxx or miny > maxy:
                    continue
                xs, ys = np.meshgrid(np.arange(minx, maxx + 1) + 0.5, np.arange(miny, maxy + 1) + 0.5)
                w0 = ((b_[0] - xs) * (c_[1] - ys) - (b_[1] - ys) * (c_[0] - xs)) / area
                w1 = ((c_[0] - xs) * (a[1] - ys) - (c_[1] - ys) * (a[0] - xs)) / area
                w2 = 1.0 - w0 - w1
                mask = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
                if not np.any(mask):
                    continue
                zs = w0 * a[2] + w1 * b_[2] + w2 * c_[2]
                vis = mask & (zs > zbuf[miny:maxy + 1, minx:maxx + 1])
                if not np.any(vis):
                    continue
                ui = np.clip(np.floor(w0 * ua[0] + w1 * ub[0] + w2 * uc[0]).astype(int), 0, TW - 1)
                vi = np.clip(np.floor(w0 * ua[1] + w1 * ub[1] + w2 * uc[1]).astype(int), 0, TH - 1)
                cols = tex_arr[vi[vis], ui[vis]]
                op = cols[:, 3] >= 220
                if np.any(op):
                    vy, vx = np.where(vis)
                    vy, vx = vy[op] + miny, vx[op] + minx
                    zbuf[vy, vx] = zs[vis][op]
                    bg[vy, vx] = np.clip(cols[op, :3].astype(np.float32) * shade, 0, 255).astype(np.uint8)
                if np.any((cols[:, 3] > 20) & (cols[:, 3] < 220)):
                    has_tr = True
            if has_tr:
                sheer.append((pv, uvs, shade))
        for pv, uvs, shade in sheer:
            for tri in [(0, 1, 2), (0, 2, 3)]:
                a, b_, c_ = pv[tri[0]], pv[tri[1]], pv[tri[2]]
                ua, ub, uc = uvs[tri[0]], uvs[tri[1]], uvs[tri[2]]
                area = (b_[0] - a[0]) * (c_[1] - a[1]) - (b_[1] - a[1]) * (c_[0] - a[0])
                if abs(area) < 0.2:
                    continue
                minx = max(0, int(math.floor(min(a[0], b_[0], c_[0]))))
                maxx = min(W - 1, int(math.ceil(max(a[0], b_[0], c_[0]))))
                miny = max(0, int(math.floor(min(a[1], b_[1], c_[1]))))
                maxy = min(H - 1, int(math.ceil(max(a[1], b_[1], c_[1]))))
                if minx > maxx or miny > maxy:
                    continue
                xs, ys = np.meshgrid(np.arange(minx, maxx + 1) + 0.5, np.arange(miny, maxy + 1) + 0.5)
                w0 = ((b_[0] - xs) * (c_[1] - ys) - (b_[1] - ys) * (c_[0] - xs)) / area
                w1 = ((c_[0] - xs) * (a[1] - ys) - (c_[1] - ys) * (a[0] - xs)) / area
                w2 = 1.0 - w0 - w1
                mask = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
                if not np.any(mask):
                    continue
                zs = w0 * a[2] + w1 * b_[2] + w2 * c_[2]
                vis = mask & (zs > zbuf[miny:maxy + 1, minx:maxx + 1])
                if not np.any(vis):
                    continue
                ui = np.clip(np.floor(w0 * ua[0] + w1 * ub[0] + w2 * uc[0]).astype(int), 0, TW - 1)
                vi = np.clip(np.floor(w0 * ua[1] + w1 * ub[1] + w2 * uc[1]).astype(int), 0, TH - 1)
                cols = tex_arr[vi[vis], ui[vis]]
                tr = (cols[:, 3] > 20) & (cols[:, 3] < 220)
                if not np.any(tr):
                    continue
                vy, vx = np.where(vis)
                vy, vx = vy[tr] + miny, vx[tr] + minx
                af = cols[tr, 3:4].astype(np.float32) / 255.0
                bg[vy, vx] = np.clip(
                    cols[tr, :3].astype(np.float32) * shade * af + bg[vy, vx].astype(np.float32) * (1 - af),
                    0, 255
                ).astype(np.uint8)
        return Image.fromarray(bg, 'RGB')

    vf, vs, vb = render_yaw(0), render_yaw(90), render_yaw(180)
    sh = Image.new('RGB', (1080, 540), (14, 16, 22))
    sh.paste(vf, (0, 0))
    sh.paste(vs, (360, 0))
    sh.paste(vb, (720, 0))
    dr = ImageDraw.Draw(sh)
    for xl in (360, 720):
        dr.line([(xl, 0), (xl, 540)], fill=(55, 65, 80), width=2)
    dr.text((12, 10), f"Front (0 deg - {title})", fill=(235, 220, 255))
    dr.text((372, 10), f"True Side (90 deg - {title})", fill=(235, 220, 255))
    dr.text((732, 10), f"Back (180 deg - {title})", fill=(235, 220, 255))
    os.makedirs(os.path.dirname(os.path.abspath(out_png_path)), exist_ok=True)
    sh.save(out_png_path, 'PNG')
    print(f"[OK] Rendered 3-view -> {out_png_path} (scale={scale:.2f}, cy={cy_world:.1f})")

    if audit_crops_dir:
        os.makedirs(audit_crops_dir, exist_ok=True)
        sh.crop((0, 70, 1080, 270)).save(os.path.join(audit_crops_dir, 'audit_upper.png'), 'PNG')
        sh.crop((0, 270, 1080, 515)).save(os.path.join(audit_crops_dir, 'audit_lower.png'), 'PNG')
        print(f"[OK] Saved upper/lower audit crops in {audit_crops_dir}")


def main():
    ap = argparse.ArgumentParser(description="Render exact Bedrock orthographic 3-view PNG for a YSM model.")
    ap.add_argument('main_json', help="Path to models/main.json")
    ap.add_argument('tex_png', help="Path to textures/tex.png")
    ap.add_argument('out_png', help="Output 3-view PNG path")
    ap.add_argument('--title', default='YSM Preview', help="Label shown in header")
    ap.add_argument('--scale', type=float, default=None, help="Manual orthographic scale")
    ap.add_argument('--cy', type=float, default=None, help="Manual world center Y")
    ap.add_argument('--cull', nargs='*', default=[], help="Bone name substrings to backface-cull (e.g. HaloShard_)")
    ap.add_argument('--hide', nargs='*', default=[], help="Bone names (and descendants) to hide in preview")
    ap.add_argument('--audit-crops', default=None, help="Optional directory to save upper/lower close-up audit crops")
    args = ap.parse_args()
    render_3view(
        args.main_json, args.tex_png, args.out_png,
        title=args.title, scale=args.scale, cy_world=args.cy,
        cull_substrings=args.cull, hide_bones=args.hide,
        audit_crops_dir=args.audit_crops
    )


if __name__ == '__main__':
    main()
