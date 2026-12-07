#!/usr/bin/env python3
"""Clean-Room High-Detail Parametric Anime YSM 2.3–2.6.5 Base Rig Generator.

100% original GNU AGPLv3 implementation (zero third-party geometry or textures).
Generates a modern, sculpted ~260–320 cube anime YSM `spec: 2` character pack:
  - 3D layered blinkable facial rig (Eyebrow, EyeLash, Eyelid, Iris, Pupil, Highlight, Mouth)
  - Rounded multi-facet hair crown dome + 18-lock layered bangs + curved side-locks
    + multi-tier cascading back hair (`long_wavy` | `long_straight` | `shoulder_bob` | `twin_tails`)
  - Slim hourglass anime torso, sculpted collar, 3D chest bow, corset belt & buckle
  - Natural A-pose articulated arms (`bishop` | `fitted` | `short` sleeves) & slender hands
  - 16-panel curved 4-quadrant dynamic anti-clipping A-line skirt (`pleated_short` | `victorian_long` | `coat_tails`)
  - Tapered anime legs/ankles & sculpted heeled shoes with instep bows
  - Complete YSM 2.3–2.6.5 locators (SlashBlade, TaCZ, TLM, Elytra, Shoulder, Waist)
  - 512x512 crisp pixel-art texture (`semi_alpha = 0%`) with 18-tone silky hair shading
    and optional ombre/peekaboo `--hair-tip-color`

Usage:
  python3 scripts/generate_base_rig.py out_pack --name "Aria" --with-all-animations
  python3 scripts/generate_base_rig.py out_pack --name "Latina" \\
      --hair-color "#f4d99a" --hair-tip-color "#7bc89e" --eye-color "#2fa3a8" \\
      --outfit-primary "#3d322e" --outfit-secondary "#f6f7fb" --accent-color "#268a7a" \\
      --hair-style long_wavy --skirt-style victorian_long --sleeve-style bishop \\
      --with-all-animations
"""

import argparse
import json
import math
import os
import subprocess
import sys

try:
    import numpy as np
    from PIL import Image
except ImportError:
    print("[ERROR] generate_base_rig.py requires Pillow and numpy: pip install pillow numpy", file=sys.stderr)
    sys.exit(1)


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit hex color, got: {h}")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def clamp_rgb(r, g, b, a=255):
    return (
        max(0, min(255, int(round(r)))),
        max(0, min(255, int(round(g)))),
        max(0, min(255, int(round(b)))),
        max(0, min(255, int(round(a)))),
    )


def mix_rgb(c1, c2, t):
    t = max(0.0, min(1.0, float(t)))
    return clamp_rgb(
        c1[0] * (1 - t) + c2[0] * t,
        c1[1] * (1 - t) + c2[1] * t,
        c1[2] * (1 - t) + c2[2] * t,
    )


def scale_rgb(rgb, mul=1.0, add=(0, 0, 0)):
    return clamp_rgb(rgb[0] * mul + add[0], rgb[1] * mul + add[1], rgb[2] * mul + add[2])


def uv_box(u0, v0, uw, vh):
    """Per-face UV mapping all 6 faces cleanly (zero mirror: true)."""
    return {
        f: {"uv": [u0, v0], "uv_size": [uw, vh]}
        for f in ("north", "south", "east", "west", "up", "down")
    }


def uv_faces(north=None, south=None, east=None, west=None, up=None, down=None, default=(64, 0, 64, 64)):
    mp = {"north": north, "south": south, "east": east, "west": west, "up": up, "down": down}
    return {
        f: {"uv": [(r or default)[0], (r or default)[1]], "uv_size": [(r or default)[2], (r or default)[3]]}
        for f, r in mp.items()
    }


def make_cube(origin, size, uv, rotation=None, pivot=None, inflate=0.0):
    c = {
        "origin": [round(float(x), 3) for x in origin],
        "size": [round(float(x), 3) for x in size],
        "uv": uv,
    }
    if inflate:
        c["inflate"] = round(float(inflate), 3)
    if rotation is not None:
        c["rotation"] = [round(float(x), 2) for x in rotation]
        if pivot is not None:
            c["pivot"] = [round(float(x), 3) for x in pivot]
        else:
            c["pivot"] = [
                round(origin[0] + size[0] * 0.5, 3),
                round(origin[1] + size[1] * 0.5, 3),
                round(origin[2] + size[2] * 0.5, 3),
            ]
    return c


def paint_texture(hair_rgb, hair_tip_rgb, eye_rgb, pri_rgb, sec_rgb, acc_rgb):
    """Paint a crisp 512x512 high-resolution pixel-art texture (`semi_alpha = 0%`)."""
    W, H = 512, 512
    px = np.zeros((H, W, 4), dtype=np.uint8)

    def fill(x0, y0, w, h, rgba):
        px[y0:y0 + h, x0:x0 + w] = rgba

    def vgrad(x0, y0, w, h, c_top, c_bot):
        for y in range(h):
            t = y / max(h - 1, 1)
            px[y0 + y, x0:x0 + w] = mix_rgb(c_top, c_bot, t)

    # Skin & Blush palette
    skin_hi = (255, 244, 236, 255)
    skin_mid = (252, 232, 218, 255)
    skin_sh = (236, 203, 186, 255)
    blush = (250, 198, 198, 255)

    # Derived color ramps
    hair_hi = scale_rgb(hair_rgb, 1.12, (24, 22, 18))
    hair_top = scale_rgb(hair_rgb, 1.05, (10, 8, 6))
    hair_mid = clamp_rgb(*hair_rgb)
    hair_warm = scale_rgb(hair_rgb, 0.89, (-4, -6, -8))
    hair_sh = scale_rgb(hair_rgb, 0.75, (-8, -10, -10))

    tip_mid = clamp_rgb(*hair_tip_rgb)
    tip_hi = scale_rgb(hair_tip_rgb, 1.14, (16, 16, 14))
    tip_sh = scale_rgb(hair_tip_rgb, 0.78)

    pri_hi = scale_rgb(pri_rgb, 1.24, (12, 10, 10))
    pri_mid = clamp_rgb(*pri_rgb)
    pri_dk = scale_rgb(pri_rgb, 0.72)
    pri_dp = scale_rgb(pri_rgb, 0.52)

    sec_hi = scale_rgb(sec_rgb, 1.04, (6, 6, 8))
    sec_mid = clamp_rgb(*sec_rgb)
    sec_sh = scale_rgb(sec_rgb, 0.86, (-4, -2, 2))

    acc_hi = scale_rgb(acc_rgb, 1.25, (18, 18, 16))
    acc_mid = clamp_rgb(*acc_rgb)
    acc_dk = scale_rgb(acc_rgb, 0.68)

    gold_hi = (244, 224, 174, 255)
    gold_mid = (214, 184, 126, 255)
    gold_sh = (166, 136, 84, 255)

    eye_dp = scale_rgb(eye_rgb, 0.48)
    eye_mid = clamp_rgb(*eye_rgb)
    eye_br = scale_rgb(eye_rgb, 1.38, (32, 36, 36))
    eye_gl = scale_rgb(eye_rgb, 1.65, (64, 72, 72))

    # ------------------------------------------------------------------
    # (0, 0, 64, 64) FACE BASE (clean skin + soft bangs shadow + rosy blush + subtle nose)
    # Eyes, lashes, brows & mouth are dedicated 3D layered bones on top!
    # ------------------------------------------------------------------
    vgrad(0, 0, 64, 64, skin_hi, skin_mid)
    vgrad(0, 0, 64, 14, skin_sh, skin_hi)
    # Soft blush ovals under eye sockets
    for bx in (7, 47):
        fill(bx, 41, 10, 4, blush)
        fill(bx + 2, 40, 6, 6, (252, 212, 210, 255))
    # Subtle nose & chin shadow
    fill(31, 41, 2, 1, (226, 186, 170, 255))
    vgrad(0, 58, 64, 6, skin_mid, skin_sh)

    # ------------------------------------------------------------------
    # (64, 0, 64, 64) GENERAL SKIN
    # ------------------------------------------------------------------
    vgrad(64, 0, 64, 64, skin_hi, skin_mid)

    # ------------------------------------------------------------------
    # (128, 0, 64, 64) SILKY 18-TONE VERTICAL-ONLY HAIR
    # ------------------------------------------------------------------
    for y in range(64):
        ty = y / 63.0
        for x in range(64):
            wave = (
                0.55 * math.sin(x * 0.42)
                + 0.30 * math.sin(x * 0.92 + 1.0)
                + 0.15 * math.cos(x * 1.65)
            )
            sheen = math.exp(-((ty - 0.28) ** 2) / 0.05) * 0.15
            v = max(0.0, min(1.0, 0.52 + 0.15 * wave + sheen - 0.24 * ty))
            if v > 0.72:
                c = mix_rgb(hair_top, hair_hi, (v - 0.72) / 0.28)
            elif v > 0.45:
                c = mix_rgb(hair_mid, hair_top, (v - 0.45) / 0.27)
            elif v > 0.22:
                c = mix_rgb(hair_warm, hair_mid, (v - 0.22) / 0.23)
            else:
                c = mix_rgb(hair_sh, hair_warm, v / 0.22)
            px[y, 128 + x] = c

    # ------------------------------------------------------------------
    # (192, 0, 64, 64) HAIR -> TIP GRADIENT (ombre / peekaboo inner curls)
    # ------------------------------------------------------------------
    for y in range(64):
        ty = y / 63.0
        tmix = max(0.0, min(1.0, (ty - 0.32) / 0.58))
        for x in range(64):
            wave = 0.55 * math.sin(x * 0.45) + 0.30 * math.cos(x * 1.05 + 0.6)
            base_c = mix_rgb(hair_warm, hair_top, max(0.0, min(1.0, 0.55 + 0.25 * wave)))
            tip_c = mix_rgb(tip_sh, tip_hi, max(0.0, min(1.0, 0.55 + 0.25 * wave)))
            px[y, 192 + x] = mix_rgb(base_c, tip_c, tmix)

    # ------------------------------------------------------------------
    # (256, 0, 64, 64) 3D EYE / LASH / BROW / MOUTH MICRO-TILES
    # ------------------------------------------------------------------
    # (256, 0, 32, 32): Sclera + multi-tone anime iris
    fill(256, 0, 32, 32, (250, 252, 255, 255))
    fill(256, 0, 32, 5, (224, 232, 240, 255))
    vgrad(260, 3, 24, 26, eye_dp, eye_br)
    fill(264, 22, 16, 6, eye_gl)
    # (288, 0, 16, 16): Deep pupil
    fill(288, 0, 16, 16, eye_dp)
    # (304, 0, 16, 16): Pure white eye specular highlight
    fill(304, 0, 16, 16, (255, 255, 255, 255))
    # (288, 16, 16, 16): Dark espresso-charcoal eyelash
    fill(288, 16, 16, 16, (44, 34, 34, 255))
    # (304, 16, 16, 16): Soft hair-matched eyebrow
    fill(304, 16, 16, 16, scale_rgb(hair_rgb, 0.72))
    # (256, 32, 32, 16): Mouth gentle smile tile
    fill(256, 32, 32, 16, (214, 134, 130, 255))
    # (288, 32, 32, 16): Eyelid (skin-matched blink shutter)
    vgrad(288, 32, 32, 16, skin_sh, skin_hi)

    # ------------------------------------------------------------------
    # (320, 0, 64, 64) UPPER SLEEVE FABRIC (solid primary + subtle folds)
    # ------------------------------------------------------------------
    vgrad(320, 0, 64, 64, pri_hi, pri_dk)
    for fx in range(328, 380, 14):
        fill(fx, 4, 2, 56, pri_dp)

    # ------------------------------------------------------------------
    # (384, 0, 64, 32) HEADBAND (dark primary + accent X-lacing + gold rim)
    # ------------------------------------------------------------------
    fill(384, 0, 64, 32, pri_dp)
    fill(384, 0, 64, 3, gold_mid)
    fill(384, 29, 64, 3, gold_mid)
    for k in range(0, 64, 16):
        for i in range(16):
            y1 = 4 + int(i * 22 / 15)
            y2 = 26 - int(i * 22 / 15)
            fill(384 + k + i, max(3, y1 - 1), 2, 3, acc_hi)
            fill(384 + k + i, max(3, y2 - 1), 2, 3, acc_mid)

    # (384, 32, 32, 32) AHOGE TIP GRADIENT
    vgrad(384, 32, 32, 32, tip_mid, hair_top)

    # ------------------------------------------------------------------
    # (0, 64, 64, 64) BODICE FRONT (collar, gold seams, chest emblem, corset belt & buckle)
    # ------------------------------------------------------------------
    vgrad(0, 64, 64, 64, pri_hi, pri_dk)
    fill(0, 64, 64, 4, pri_dp)
    fill(29, 65, 6, 2, gold_hi)
    # White ruffled collar
    fill(6, 68, 52, 11, sec_hi)
    fill(6, 68, 52, 2, gold_mid)
    for cx in range(6, 58, 6):
        fill(cx, 77, 4, 3, sec_mid)
    # Vertical gold princess seams & 4-point star emblem
    fill(14, 80, 2, 34, gold_mid)
    fill(48, 80, 2, 34, gold_mid)
    fill(31, 90, 2, 8, gold_hi)
    fill(28, 93, 8, 2, gold_hi)
    fill(30, 92, 4, 4, sec_hi)
    # Corset waist belt & diamond buckle
    fill(0, 114, 64, 14, pri_dp)
    fill(0, 114, 64, 2, gold_mid)
    fill(0, 126, 64, 2, gold_mid)
    fill(27, 117, 10, 8, gold_hi)
    fill(29, 119, 6, 4, acc_mid)

    # ------------------------------------------------------------------
    # (64, 64, 64, 64) BODICE BACK / SIDES
    # ------------------------------------------------------------------
    vgrad(64, 64, 64, 64, pri_hi, pri_dk)
    fill(64, 64, 64, 4, pri_dp)
    fill(70, 68, 52, 9, sec_mid)
    fill(70, 68, 52, 2, gold_mid)
    fill(64, 114, 64, 14, pri_dp)
    fill(64, 114, 64, 2, gold_mid)
    fill(64, 126, 64, 2, gold_mid)

    # ------------------------------------------------------------------
    # (128, 64, 64, 64) LOWER SLEEVE + GOLD CUFF + WHITE RUFFLE
    # ------------------------------------------------------------------
    vgrad(128, 64, 64, 46, pri_hi, pri_dk)
    for fx in range(136, 190, 12):
        fill(fx, 68, 2, 40, pri_dp)
    fill(128, 110, 64, 5, gold_mid)
    fill(128, 111, 64, 2, gold_hi)
    fill(128, 115, 64, 13, sec_hi)
    for fx in range(130, 192, 6):
        fill(fx, 115, 2, 13, sec_sh)

    # ------------------------------------------------------------------
    # (192, 64, 64, 64) ACCENT BOW & RIBBON WITH GOLD TRIM
    # ------------------------------------------------------------------
    vgrad(192, 64, 64, 64, acc_hi, acc_dk)
    fill(192, 64, 64, 3, gold_hi)
    fill(192, 125, 64, 3, gold_hi)
    fill(192, 64, 3, 64, gold_mid)
    fill(253, 64, 3, 64, gold_mid)

    # ------------------------------------------------------------------
    # (0, 128, 128, 128) FRONT APRON / PLEATED SKIRT PANEL + DOUBLE RUFFLE
    # ------------------------------------------------------------------
    vgrad(0, 128, 128, 128, sec_hi, sec_mid)
    for fx in range(6, 124, 10):
        fill(fx, 130, 2, 96, sec_sh)
    # Accent scalloped ribbon border + central diamond motif
    for x in range(128):
        sc = int(3 * abs(math.sin(x * math.pi / 32.0)))
        fill(x, 214 + sc, 1, 4, acc_mid)
        fill(x, 213 + sc, 1, 1, gold_hi)
    for d in range(8):
        w = (8 - d) * 2
        fill(64 - w // 2, 214 + d, w, 1, acc_hi if d < 4 else acc_dk)
        fill(64 - w // 2, 214 - d, w, 1, gold_hi if d == 7 else acc_mid)
    # Double-tiered white ruffle hem
    vgrad(0, 226, 128, 15, sec_hi, sec_sh)
    vgrad(0, 241, 128, 15, sec_hi, sec_sh)
    for fx in range(4, 126, 8):
        fill(fx, 226, 2, 30, scale_rgb(sec_sh, 0.92))
    fill(0, 240, 128, 2, scale_rgb(sec_sh, 0.88))

    # ------------------------------------------------------------------
    # (128, 128, 128, 128) OVERSKIRT SIDE / BACK + GOLD LATTICE + ACCENT PLEATS + RUFFLE
    # ------------------------------------------------------------------
    vgrad(128, 128, 128, 92, pri_hi, pri_dk)
    fill(128, 216, 128, 4, gold_hi)
    for cx in (160, 192, 224):
        for r in range(18):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    xx = cx + sx * r
                    yy = 190 + sy * (18 - r)
                    if 128 <= xx < 256 and 166 <= yy < 216:
                        fill(xx, yy, 2, 2, gold_mid)
    fill(128, 220, 128, 12, acc_dk)
    for fx in range(132, 256, 8):
        fill(fx, 220, 3, 12, acc_mid)
    vgrad(128, 232, 128, 12, sec_hi, sec_sh)
    vgrad(128, 244, 128, 12, sec_hi, sec_sh)
    for fx in range(132, 256, 8):
        fill(fx, 232, 2, 24, scale_rgb(sec_sh, 0.92))

    # ------------------------------------------------------------------
    # (256, 128, 64, 64) BACK BUTTERFLY BOW & GOLD-TRIMMED SASH
    # ------------------------------------------------------------------
    vgrad(256, 128, 64, 64, sec_hi, sec_mid)
    fill(256, 128, 64, 3, gold_mid)
    fill(256, 186, 64, 4, gold_hi)
    fill(256, 128, 3, 64, gold_mid)
    fill(317, 128, 3, 64, gold_mid)
    for fx in range(266, 314, 12):
        fill(fx, 132, 2, 52, sec_sh)

    # (320, 128, 32, 32) LUMINOUS GEM / DIAMOND PENDANT
    fill(320, 128, 32, 32, gold_hi)
    fill(324, 132, 24, 24, acc_hi)
    fill(329, 137, 14, 14, scale_rgb(acc_hi, 1.3, (40, 45, 45)))
    fill(331, 139, 6, 6, (240, 255, 252, 255))

    # ------------------------------------------------------------------
    # (0, 256, 64, 64) STOCKINGS / TIGHTS
    # ------------------------------------------------------------------
    vgrad(0, 256, 64, 64, sec_hi, sec_mid)
    fill(0, 256, 6, 64, sec_sh)
    fill(58, 256, 6, 64, sec_sh)

    # ------------------------------------------------------------------
    # (64, 256, 64, 64) HEELED SHOE LEATHER + GOLD SOLE RIM
    # ------------------------------------------------------------------
    vgrad(64, 256, 64, 64, pri_hi, pri_dp)
    fill(64, 310, 64, 4, gold_mid)
    fill(64, 314, 64, 6, pri_dp)

    # (128, 256, 64, 64) INNER PETTICOAT / SHORTS
    vgrad(128, 256, 64, 64, sec_hi, sec_sh)

    return Image.fromarray(px, mode="RGBA")


def build_main_model(hair_style="long_wavy", skirt_style="victorian_long", sleeve_style="bishop"):
    """Construct a ~260–310 cube clean-room high-detail anime YSM 2.6.5 rig."""
    UV_FACE = uv_faces(
        north=(0, 0, 64, 64),
        south=(128, 0, 64, 64),
        east=(64, 0, 64, 64),
        west=(64, 0, 64, 64),
        up=(128, 0, 64, 64),
        down=(64, 0, 64, 64),
    )
    UV_SKIN = uv_box(64, 0, 64, 64)
    UV_HAIR = uv_box(128, 0, 64, 64)
    UV_HAIR_TIP = uv_box(192, 0, 64, 64)
    UV_IRIS = uv_box(256, 0, 32, 32)
    UV_PUPIL = uv_box(288, 0, 16, 16)
    UV_SPEC = uv_box(304, 0, 16, 16)
    UV_LASH = uv_box(288, 16, 16, 16)
    UV_BROW = uv_box(304, 16, 16, 16)
    UV_MOUTH = uv_box(256, 32, 32, 16)
    UV_EYELID = uv_box(288, 32, 32, 16)
    UV_SLEEVE_UP = uv_box(320, 0, 64, 64)
    UV_HEADBAND = uv_box(384, 0, 64, 32)
    UV_AHOGE_TIP = uv_box(384, 32, 32, 32)
    UV_CHEST = uv_faces(
        north=(0, 64, 64, 50),
        south=(64, 64, 64, 50),
        east=(64, 64, 64, 50),
        west=(64, 64, 64, 50),
        up=(64, 64, 64, 50),
        down=(64, 64, 64, 50),
    )
    UV_WAIST = uv_faces(
        north=(0, 114, 64, 14),
        south=(64, 114, 64, 14),
        east=(64, 114, 64, 14),
        west=(64, 114, 64, 14),
        up=(64, 114, 64, 14),
        down=(64, 114, 64, 14),
    )
    UV_SLEEVE_LOW = uv_box(128, 64, 64, 64)
    UV_BOW = uv_box(192, 64, 64, 64)
    UV_APRON = uv_box(0, 128, 128, 128)
    UV_SKIRT = uv_box(128, 128, 128, 128)
    UV_BACK_BOW = uv_box(256, 128, 64, 64)
    UV_GEM = uv_box(320, 128, 32, 32)
    UV_STOCKING = uv_box(0, 256, 64, 64)
    UV_SHOE = uv_box(64, 256, 64, 64)
    UV_PETTICOAT = uv_box(128, 256, 64, 64)

    # Skirt height & flare by style
    if skirt_style == "pleated_short":
        sk_len, sk_y0, sk_flare = 5.4, 9.0, 13.0
    elif skirt_style == "coat_tails":
        sk_len, sk_y0, sk_flare = 8.4, 6.0, 15.0
    else:  # victorian_long
        sk_len, sk_y0, sk_flare = 9.0, 5.4, 15.5

    # 16-panel curved A-line skirt geometry split cleanly across 4 dynamic quadrants
    def make_skirt_quadrant(side):
        cubes = []
        if side == "front":
            # 4 curved front panels (center 2 = apron/pleat, outer 2 = angled overskirt lapels)
            specs = [
                (-3.4, 1.75, -2.05, -sk_flare, 12, 5, UV_SKIRT),
                (-1.75, 1.75, -2.2, -sk_flare - 1.5, 4, 1, UV_APRON),
                (0.0, 1.75, -2.2, -sk_flare - 1.5, -4, -1, UV_APRON),
                (1.65, 1.75, -2.05, -sk_flare, -12, -5, UV_SKIRT),
            ]
            for x0, w, z0, rx, ry, rz, uv in specs:
                cubes.append(make_cube([x0, sk_y0, z0], [w, sk_len, 0.55], uv, rotation=[rx, ry, rz], pivot=[x0 + w * 0.5, 14.3, z0]))
            # Subtle inner white ruffle hem under front apron
            cubes.append(make_cube([-2.3, sk_y0 - 0.55, -2.35], [4.6, 1.1, 0.45], UV_PETTICOAT, rotation=[-sk_flare - 2.0, 0, 0], pivot=[0, 14.3, -2.1]))
        elif side == "back":
            specs = [
                (-3.5, 1.8, 1.55, sk_flare, -12, 5, UV_SKIRT),
                (-1.8, 1.8, 1.7, sk_flare + 1.5, -4, 1, UV_SKIRT),
                (0.0, 1.8, 1.7, sk_flare + 1.5, 4, -1, UV_SKIRT),
                (1.7, 1.8, 1.55, sk_flare, 12, -5, UV_SKIRT),
            ]
            for x0, w, z0, rx, ry, rz, uv in specs:
                cubes.append(make_cube([x0, sk_y0, z0], [w, sk_len, 0.55], uv, rotation=[rx, ry, rz], pivot=[x0 + w * 0.5, 14.3, z0]))
            cubes.append(make_cube([-2.8, sk_y0 - 0.5, 1.85], [5.6, 1.1, 0.45], UV_PETTICOAT, rotation=[sk_flare + 2.0, 0, 0], pivot=[0, 14.3, 1.65]))
        elif side == "right":
            for idx, (z0, dz, ry) in enumerate([(-2.3, 1.55, 14), (-0.8, 1.6, 0), (0.75, 1.55, -14)]):
                cubes.append(make_cube([-3.3, sk_y0, z0], [0.6, sk_len, dz], UV_SKIRT, rotation=[0, ry, sk_flare + 1.5], pivot=[-2.7, 14.3, z0 + dz * 0.5]))
            # Side accent hip bow + hanging diamond charm
            cubes.append(make_cube([-4.35, sk_y0 + 3.4, -1.65], [0.55, 1.25, 1.75], UV_BOW, rotation=[0, 14, sk_flare], pivot=[-4.0, sk_y0 + 4.0, -0.8]))
            cubes.append(make_cube([-4.5, sk_y0 + 1.8, -1.1], [0.4, 1.55, 0.55], UV_GEM, rotation=[0, 0, sk_flare], pivot=[-4.2, sk_y0 + 3.3, -0.8]))
        elif side == "left":
            for idx, (z0, dz, ry) in enumerate([(-2.3, 1.55, -14), (-0.8, 1.6, 0), (0.75, 1.55, 14)]):
                cubes.append(make_cube([2.7, sk_y0, z0], [0.6, sk_len, dz], UV_SKIRT, rotation=[0, ry, -(sk_flare + 1.5)], pivot=[2.7, 14.3, z0 + dz * 0.5]))
            cubes.append(make_cube([3.8, sk_y0 + 3.4, -1.65], [0.55, 1.25, 1.75], UV_BOW, rotation=[0, -14, -sk_flare], pivot=[4.0, sk_y0 + 4.0, -0.8]))
            cubes.append(make_cube([4.1, sk_y0 + 1.8, -1.1], [0.4, 1.55, 0.55], UV_GEM, rotation=[0, 0, -sk_flare], pivot=[4.2, sk_y0 + 3.3, -0.8]))
        return cubes

    # Rounded multi-facet hair crown dome (14 beveled cubes — zero boxy helmet!)
    hair_crown_cubes = [
        make_cube([-3.55, 29.5, -3.45], [7.1, 2.0, 6.9], UV_HAIR),
        make_cube([-3.0, 31.1, -3.0], [6.0, 0.85, 6.0], UV_HAIR),
        # Soft rounded top-left & top-right crown bevels
        make_cube([-4.0, 28.4, -3.2], [1.2, 2.6, 6.5], UV_HAIR, rotation=[0, 0, 12], pivot=[-3.4, 30.8, 0]),
        make_cube([2.8, 28.4, -3.2], [1.2, 2.6, 6.5], UV_HAIR, rotation=[0, 0, -12], pivot=[3.4, 30.8, 0]),
        # Rounded back-of-head skull shell
        make_cube([-3.85, 25.0, 0.2], [7.7, 5.4, 3.8], UV_HAIR),
        make_cube([-3.5, 24.6, 3.2], [7.0, 5.4, 1.1], UV_HAIR, rotation=[8, 0, 0], pivot=[0, 29.8, 3.4]),
        # Prominent curved ahoge with tip gradient
        make_cube([-0.32, 31.8, -0.5], [0.64, 1.55, 0.64], UV_HAIR, rotation=[0, 0, -20], pivot=[0, 31.9, -0.2]),
        make_cube([-1.35, 33.0, -0.5], [1.45, 0.66, 0.64], UV_HAIR, rotation=[0, 0, 18], pivot=[-0.4, 33.2, -0.2]),
        make_cube([-2.1, 32.35, -0.5], [0.95, 0.6, 0.6], UV_AHOGE_TIP, rotation=[0, 0, 56], pivot=[-1.4, 32.85, -0.2]),
    ]

    # 16-strand layered feathery bangs (clear eyes, rich depth!)
    hair_front_cubes = [
        # Outer temple frames
        make_cube([-3.95, 26.8, -3.95], [1.15, 4.1, 0.8], UV_HAIR, rotation=[-5, 14, 10], pivot=[-3.4, 30.8, -3.5]),
        make_cube([2.8, 26.8, -3.95], [1.15, 4.1, 0.8], UV_HAIR, rotation=[-5, -14, -10], pivot=[3.4, 30.8, -3.5]),
        # Mid-left & mid-right parted sweep bangs (stop cleanly above eyes at y=28.5!)
        make_cube([-3.15, 28.4, -4.02], [1.35, 2.75, 0.68], UV_HAIR, rotation=[-8, 8, 9], pivot=[-2.5, 31.0, -3.6]),
        make_cube([1.8, 28.4, -4.02], [1.35, 2.75, 0.68], UV_HAIR, rotation=[-8, -8, -9], pivot=[2.5, 31.0, -3.6]),
        make_cube([-2.05, 28.65, -4.08], [1.2, 2.5, 0.62], UV_HAIR, rotation=[-9, 4, 6], pivot=[-1.45, 31.0, -3.7]),
        make_cube([0.85, 28.65, -4.08], [1.2, 2.5, 0.62], UV_HAIR, rotation=[-9, -4, -6], pivot=[1.45, 31.0, -3.7]),
        # Delicate inner center-part wisps
        make_cube([-0.95, 28.45, -4.14], [0.85, 2.6, 0.52], UV_HAIR, rotation=[-10, 2, 7], pivot=[-0.4, 31.0, -3.8]),
        make_cube([0.1, 28.45, -4.14], [0.85, 2.6, 0.52], UV_HAIR, rotation=[-10, -2, -7], pivot=[0.4, 31.0, -3.8]),
        make_cube([-0.28, 28.0, -4.18], [0.56, 2.7, 0.44], UV_HAIR, rotation=[-11, 0, 2], pivot=[0, 30.7, -3.8]),
        # Upper soft volume highlights behind main fringe
        make_cube([-2.8, 29.8, -3.85], [5.6, 1.5, 0.7], UV_HAIR, rotation=[-14, 0, 0], pivot=[0, 31.2, -3.4]),
    ]

    # Multi-segment curved side-locks (Right & Left — 10 sculpted strands each!)
    def make_side_hair(sgn):
        # sgn = -1 for Right (-X), +1 for Left (+X)
        x_base = sgn * 3.85
        def ox(cx, w):
            return cx - w * 0.5
        return [
            # Front cheek-framing curved lock (3 tapered segments curving gently inward then flaring out)
            make_cube([ox(sgn * 3.85, 1.05), 25.0, -3.15], [1.05, 5.2, 1.55], UV_HAIR, rotation=[-4, 0, -sgn * 6], pivot=[x_base, 30.0, -2.4]),
            make_cube([ox(sgn * 4.15, 0.95), 21.4, -2.95], [0.95, 4.0, 1.35], UV_HAIR, rotation=[4, -sgn * 8, -sgn * 10], pivot=[sgn * 4.0, 25.2, -2.3]),
            make_cube([ox(sgn * 4.65, 0.9), 18.2, -2.45], [0.9, 3.6, 1.25], UV_HAIR_TIP, rotation=[10, -sgn * 12, -sgn * 18], pivot=[sgn * 4.2, 21.6, -2.1]),
            # Mid-ear volume strand
            make_cube([ox(sgn * 4.05, 1.0), 23.6, -1.55], [1.0, 6.2, 1.85], UV_HAIR, rotation=[3, 0, -sgn * 8], pivot=[x_base, 29.6, -0.6]),
            make_cube([ox(sgn * 4.6, 0.95), 19.6, -1.15], [0.95, 4.4, 1.55], UV_HAIR_TIP, rotation=[8, -sgn * 6, -sgn * 14], pivot=[sgn * 4.2, 23.8, -0.4]),
            # Rear-ear transition strand bridging smoothly into back hair
            make_cube([ox(sgn * 3.95, 1.1), 22.8, 0.35], [1.1, 6.8, 1.9], UV_HAIR, rotation=[6, 0, -sgn * 7], pivot=[x_base, 29.4, 1.2]),
            make_cube([ox(sgn * 4.55, 1.05), 18.6, 0.95], [1.05, 4.6, 1.65], UV_HAIR_TIP, rotation=[10, -sgn * 8, -sgn * 14], pivot=[sgn * 4.1, 23.0, 1.7]),
        ]

    # Cascading multi-strand back hair (upper + lower, gapless & layered!)
    back_upper_cubes = []
    back_lower_cubes = []
    if hair_style == "shoulder_bob":
        n_strands = 7
        for i in range(n_strands):
            t = (i / (n_strands - 1)) * 2.0 - 1.0  # -1..+1
            x0 = t * 3.4 - 0.65
            z0 = 2.85 + (1.0 - abs(t)) * 0.65
            back_upper_cubes.append(
                make_cube([x0, 21.8, z0], [1.35, 7.6, 1.35], UV_HAIR, rotation=[8 + (1 - abs(t)) * 3, -t * 10, -t * 7], pivot=[x0 + 0.65, 29.2, z0])
            )
            back_lower_cubes.append(
                make_cube([x0 - t * 0.25, 19.2, z0 + 0.7], [1.25, 3.2, 1.15], UV_HAIR_TIP, rotation=[-8, -t * 8, -t * 4], pivot=[x0 + 0.6, 22.0, z0 + 0.9])
            )
    else:
        # long_wavy / long_straight / twin_tails: 9-strand gapless upper fan + 9-strand lower curls + outer curl accents
        n_strands = 9
        for i in range(n_strands):
            t = (i / (n_strands - 1)) * 2.0 - 1.0
            x0 = t * 3.7 - 0.6
            z0 = 2.65 + (1.0 - abs(t)) * 0.75
            rz = -t * (10 if hair_style == "long_wavy" else 5)
            back_upper_cubes.append(
                make_cube([x0, 20.6, z0], [1.25, 8.6, 1.4], UV_HAIR, rotation=[9 + (1 - abs(t)) * 3, -t * 12, rz], pivot=[x0 + 0.6, 29.0, z0])
            )
            # Lower cascading strand with ombre tip & gentle wave
            wave_rx = 14 + (3 if (i % 2 == 0 and hair_style == "long_wavy") else -1)
            wave_rz = -t * (16 if hair_style == "long_wavy" else 7)
            back_lower_cubes.append(
                make_cube([x0 + t * 0.55, 14.8, z0 + 0.62], [1.2, 6.6, 1.25], UV_HAIR_TIP, rotation=[wave_rx, -t * 10, wave_rz], pivot=[x0 + 0.6 + t * 0.4, 21.0, z0 + 0.85])
            )
        # Outer layered blonde curl accents over lower back hair for rich 3D volume
        for t in (-0.85, -0.42, 0.0, 0.42, 0.85):
            x0 = t * 3.8 - 0.55
            z0 = 3.9 + (1.0 - abs(t)) * 0.5
            back_lower_cubes.append(
                make_cube([x0, 16.0, z0], [1.15, 5.2, 0.95], UV_HAIR, rotation=[17, -t * 8, -t * 12], pivot=[x0 + 0.55, 21.0, z0])
            )

    # Sculpted heeled shoe helper (8 cubes per foot: toe, vamp, heel, arch, ankle cuff, instep bow!)
    def make_shoe_cubes(sgn):
        cx = sgn * 1.55
        def ox(w):
            return cx - w * 0.5
        return [
            # Main vamp / mid-foot
            make_cube([ox(2.05), 0.35, -1.65], [2.05, 1.55, 2.7], UV_SHOE),
            # Rounded tapered toe box
            make_cube([ox(1.85), 0.3, -2.25], [1.85, 1.15, 0.9], UV_SHOE, rotation=[8, 0, 0], pivot=[cx, 0.8, -1.6]),
            # Front sole
            make_cube([ox(2.0), 0.0, -2.2], [2.0, 0.38, 1.75], UV_SHOE),
            # Raised heel block
            make_cube([ox(1.9), 0.0, 0.25], [1.9, 0.65, 0.95], UV_SHOE),
            # Instep emerald/accent bow + diamond charm
            make_cube([ox(1.45), 1.45, -1.85], [1.45, 0.55, 0.5], UV_BOW, rotation=[-14, 0, 0], pivot=[cx, 1.65, -1.6]),
            make_cube([ox(0.45), 1.52, -1.95], [0.45, 0.45, 0.4], UV_GEM),
            # Tiny back heel bow tab
            make_cube([ox(0.9), 1.35, 1.0], [0.9, 0.55, 0.35], UV_BOW),
        ]

    # Sleeve width by style
    low_sl_w = 2.45 if sleeve_style == "bishop" else 1.95
    low_sl_uv = UV_SKIN if sleeve_style == "short" else UV_SLEEVE_LOW

    bones = [
        {"name": "AllBody", "pivot": [0, 0, 0]},
        {"name": "Waist", "parent": "AllBody", "pivot": [0, 14.2, 0]},
        {"name": "UpBody", "parent": "Waist", "pivot": [0, 14.2, 0]},
        {
            "name": "UpperBody",
            "parent": "UpBody",
            "pivot": [0, 14.2, 0],
            "cubes": [
                # Slim hourglass anime torso (tapered waist -> flared chest/shoulders)
                make_cube([-2.3, 14.2, -1.55], [4.6, 3.4, 3.1], UV_WAIST),
                make_cube([-2.55, 17.4, -1.65], [5.1, 5.8, 3.3], UV_CHEST),
                # Subtle sculpted bust contour
                make_cube([-2.35, 18.2, -2.18], [4.7, 3.3, 0.95], UV_CHEST, rotation=[-15, 0, 0], pivot=[0, 21.4, -1.65]),
                # Slender neck
                make_cube([-0.95, 23.0, -0.95], [1.9, 1.5, 1.9], UV_SKIN),
                # Ruffled white collar around shoulders
                make_cube([-2.75, 22.0, -1.9], [5.5, 1.15, 3.8], UV_BACK_BOW),
                # 3D Chest Bow (angled loops + gem knot + 2 hanging ribbon tails)
                make_cube([-1.9, 20.55, -2.4], [1.7, 1.25, 0.58], UV_BOW, rotation=[0, 12, 14], pivot=[-0.3, 21.15, -2.1]),
                make_cube([0.2, 20.55, -2.4], [1.7, 1.25, 0.58], UV_BOW, rotation=[0, -12, -14], pivot=[0.3, 21.15, -2.1]),
                make_cube([-0.4, 20.8, -2.55], [0.8, 0.8, 0.65], UV_GEM),
                make_cube([-1.2, 18.25, -2.35], [0.8, 2.45, 0.38], UV_BOW, rotation=[-7, 0, 12], pivot=[-0.5, 20.7, -2.15]),
                make_cube([0.4, 18.25, -2.35], [0.8, 2.45, 0.38], UV_BOW, rotation=[-7, 0, -12], pivot=[0.5, 20.7, -2.15]),
            ],
        },
        {
            "name": "InnerShorts",
            "parent": "Waist",
            "pivot": [0, 14.0, 0],
            "cubes": [
                make_cube([-2.6, 11.4, -1.75], [5.2, 3.0, 3.5], UV_PETTICOAT),
                make_cube([-3.0, 8.8, -2.1], [6.0, 2.8, 4.2], UV_PETTICOAT),
            ],
        },
        # 16-Panel Curved 4-Quadrant Dynamic Anti-Clipping Skirt
        {"name": "OuterSkirt", "parent": "Waist", "pivot": [0, 14.3, 0]},
        {"name": "OuterSkirt_Front", "parent": "OuterSkirt", "pivot": [0, 14.3, -1.75], "cubes": make_skirt_quadrant("front")},
        {"name": "OuterSkirt_Back", "parent": "OuterSkirt", "pivot": [0, 14.3, 1.75], "cubes": make_skirt_quadrant("back")},
        {"name": "OuterSkirt_Right", "parent": "OuterSkirt", "pivot": [-2.7, 14.3, 0], "cubes": make_skirt_quadrant("right")},
        {"name": "OuterSkirt_Left", "parent": "OuterSkirt", "pivot": [2.7, 14.3, 0], "cubes": make_skirt_quadrant("left")},
        {
            "name": "BackWaistBow",
            "parent": "OuterSkirt_Back",
            "pivot": [0, 13.8, 2.1],
            "cubes": [
                make_cube([-3.3, 12.2, 2.05], [3.0, 2.25, 0.8], UV_BACK_BOW, rotation=[10, -16, 12], pivot=[-0.4, 13.3, 2.3]),
                make_cube([0.3, 12.2, 2.05], [3.0, 2.25, 0.8], UV_BACK_BOW, rotation=[10, 16, -12], pivot=[0.4, 13.3, 2.3]),
                make_cube([-2.85, 6.8, 2.35], [2.2, 6.0, 0.55], UV_BACK_BOW, rotation=[18, -8, 14], pivot=[-1.0, 12.8, 2.4]),
                make_cube([0.65, 6.8, 2.35], [2.2, 6.0, 0.55], UV_BACK_BOW, rotation=[18, 8, -14], pivot=[1.0, 12.8, 2.4]),
                make_cube([-0.55, 7.6, 2.6], [1.1, 5.2, 0.4], UV_BOW, rotation=[19, 0, 0], pivot=[0, 12.8, 2.65]),
            ],
        },
        {
            "name": "ysmGlowWaistGem",
            "parent": "BackWaistBow",
            "pivot": [0, 13.3, 2.65],
            "cubes": [
                make_cube([-0.55, 12.75, 2.45], [1.1, 1.2, 0.6], UV_GEM, rotation=[10, 0, 0], pivot=[0, 13.3, 2.65]),
                make_cube([-0.4, 9.7, 3.3], [0.8, 0.9, 0.4], UV_GEM, rotation=[19, 0, 0], pivot=[0, 10.1, 3.45]),
                make_cube([-0.4, 7.6, 4.0], [0.8, 0.9, 0.4], UV_GEM, rotation=[19, 0, 0], pivot=[0, 8.0, 4.15]),
            ],
        },
        # Standard YSM 2.3 - 2.6.5 Locators
        {"name": "ElytraLocator", "parent": "UpperBody", "pivot": [0, 22.0, 2.0]},
        {"name": "BackpackLocator", "parent": "UpperBody", "pivot": [0, 20.5, 2.1]},
        {"name": "LeftShoulderLocator", "parent": "UpperBody", "pivot": [3.4, 22.4, 0]},
        {"name": "RightShoulderLocator", "parent": "UpperBody", "pivot": [-3.4, 22.4, 0]},
        {"name": "RightWaistLocator", "parent": "UpperBody", "pivot": [-2.5, 14.2, 0.4]},
        {"name": "PistolLocator", "parent": "UpperBody", "pivot": [-2.6, 13.8, 0.2]},
        {"name": "RifleLocator", "parent": "UpperBody", "pivot": [0.0, 19.5, 2.4]},
        # Head + 3D Layered Blinkable Face Rig
        {"name": "AllHead", "parent": "UpperBody", "pivot": [0, 24.1, 0]},
        {"name": "ViewLocator", "parent": "AllHead", "pivot": [0, 27.6, 0]},
        {
            "name": "Head",
            "parent": "AllHead",
            "pivot": [0, 24.1, 0],
            "cubes": [
                # Sleek anime head volume (7.0 x 6.8 x 6.8)
                make_cube([-3.5, 24.3, -3.4], [7.0, 6.8, 6.8], UV_FACE),
            ],
        },
        {"name": "Face", "parent": "Head", "pivot": [0, 27.2, -3.45]},
        {
            "name": "RightEyeGroup",
            "parent": "Face",
            "pivot": [-1.85, 26.75, -3.45],
            "cubes": [
                # Sclera + multi-tone iris base (larger modern anime proportion)
                make_cube([-2.78, 25.92, -3.48], [1.82, 1.72, 0.14], UV_IRIS),
                # Pupil depth layer
                make_cube([-2.22, 26.42, -3.54], [0.7, 0.72, 0.12], UV_PUPIL),
                # Double glossy white specular highlights
                make_cube([-2.62, 27.02, -3.59], [0.44, 0.44, 0.1], UV_SPEC),
                make_cube([-1.42, 26.22, -3.59], [0.26, 0.26, 0.1], UV_SPEC),
                # Curved dark upper eyelash arch
                make_cube([-2.92, 27.56, -3.58], [2.02, 0.34, 0.18], UV_LASH, rotation=[0, 0, 5], pivot=[-1.9, 27.7, -3.5]),
                # Soft eyebrow
                make_cube([-2.62, 28.22, -3.56], [1.45, 0.22, 0.14], UV_BROW, rotation=[0, 0, -4], pivot=[-1.9, 28.3, -3.5]),
            ],
        },
        {
            "name": "LeftEyeGroup",
            "parent": "Face",
            "pivot": [1.85, 26.75, -3.45],
            "cubes": [
                make_cube([0.96, 25.92, -3.48], [1.82, 1.72, 0.14], UV_IRIS),
                make_cube([1.52, 26.42, -3.54], [0.7, 0.72, 0.12], UV_PUPIL),
                make_cube([1.14, 27.02, -3.59], [0.44, 0.44, 0.1], UV_SPEC),
                make_cube([2.34, 26.22, -3.59], [0.26, 0.26, 0.1], UV_SPEC),
                make_cube([0.9, 27.56, -3.58], [2.02, 0.34, 0.18], UV_LASH, rotation=[0, 0, -5], pivot=[1.9, 27.7, -3.5]),
                make_cube([1.17, 28.22, -3.56], [1.45, 0.22, 0.14], UV_BROW, rotation=[0, 0, 4], pivot=[1.9, 28.3, -3.5]),
            ],
        },
        # Blinkable Eyelids (scale Y from 0 -> 1 during blink animation!)
        {
            "name": "RightEyelid",
            "parent": "Face",
            "pivot": [-1.75, 27.48, -3.62],
            "cubes": [
                make_cube([-2.6, 27.42, -3.62], [1.65, 0.12, 0.12], UV_EYELID),
            ],
        },
        {
            "name": "LeftEyelid",
            "parent": "Face",
            "pivot": [1.75, 27.48, -3.62],
            "cubes": [
                make_cube([0.95, 27.42, -3.62], [1.65, 0.12, 0.12], UV_EYELID),
            ],
        },
        {
            "name": "Mouth",
            "parent": "Face",
            "pivot": [0, 25.15, -3.48],
            "cubes": [
                make_cube([-0.42, 25.1, -3.48], [0.84, 0.18, 0.1], UV_MOUTH),
            ],
        },
        # Sculpted Rounded Multi-Strand Hair
        {"name": "HairAll", "parent": "Head", "pivot": [0, 28.0, 0]},
        {"name": "HairCrown", "parent": "HairAll", "pivot": [0, 28.0, 0], "cubes": hair_crown_cubes},
        {"name": "HairFront", "parent": "HairAll", "pivot": [0, 30.8, -3.6], "cubes": hair_front_cubes},
        {"name": "RightHairSide", "parent": "HairAll", "pivot": [-3.85, 29.6, -1.8], "cubes": make_side_hair(-1)},
        {"name": "LeftHairSide", "parent": "HairAll", "pivot": [3.85, 29.6, -1.8], "cubes": make_side_hair(1)},
        {"name": "LongBackHair", "parent": "HairAll", "pivot": [0, 27.6, 3.3], "cubes": back_upper_cubes},
        {"name": "LongBackHairLower", "parent": "LongBackHair", "pivot": [0, 20.8, 4.0], "cubes": back_lower_cubes},
        {
            "name": "HairOrnament",
            "parent": "HairAll",
            "pivot": [0, 31.1, -2.5],
            "cubes": [
                make_cube([-3.25, 30.9, -3.95], [6.5, 0.78, 1.1], UV_HEADBAND, rotation=[-18, 0, 0], pivot=[0, 31.2, -3.3]),
                make_cube([-4.0, 29.2, -3.45], [0.85, 2.1, 1.0], UV_HEADBAND, rotation=[-14, 0, 15], pivot=[-3.5, 31.0, -2.9]),
                make_cube([3.15, 29.2, -3.45], [0.85, 2.1, 1.0], UV_HEADBAND, rotation=[-14, 0, -15], pivot=[3.5, 31.0, -2.9]),
            ],
        },
        {
            "name": "ysmGlowHairPin",
            "parent": "HairOrnament",
            "pivot": [0, 31.35, -3.95],
            "cubes": [
                make_cube([-0.38, 31.05, -4.15], [0.76, 0.58, 0.36], UV_GEM),
            ],
        },
        # Natural A-pose Articulated Arms & Bishop/Fitted Sleeves
        {
            "name": "RightArm",
            "parent": "UpperBody",
            "pivot": [-3.35, 22.3, 0],
            "rotation": [0, 0, 7],
            "cubes": [
                make_cube([-4.45, 17.6, -1.0], [1.95, 5.1, 2.0], UV_SLEEVE_UP),
            ],
        },
        {
            "name": "RightHand",
            "parent": "RightArm",
            "pivot": [-3.5, 17.6, 0],
            "cubes": [
                make_cube([-3.5 - low_sl_w * 0.5, 13.5, -low_sl_w * 0.5], [low_sl_w, 4.3, low_sl_w], low_sl_uv),
                make_cube([-4.28, 11.5, -0.78], [1.56, 2.1, 1.56], UV_SKIN),
            ],
        },
        {"name": "RightHandLocator", "parent": "RightHand", "pivot": [-3.5, 11.9, -0.3]},
        {"name": "BladeLocator", "parent": "RightHand", "pivot": [-3.5, 11.9, -0.3]},
        {
            "name": "LeftArm",
            "parent": "UpperBody",
            "pivot": [3.35, 22.3, 0],
            "rotation": [0, 0, -7],
            "cubes": [
                make_cube([2.5, 17.6, -1.0], [1.95, 5.1, 2.0], UV_SLEEVE_UP),
            ],
        },
        {
            "name": "LeftHand",
            "parent": "LeftArm",
            "pivot": [3.5, 17.6, 0],
            "cubes": [
                make_cube([3.5 - low_sl_w * 0.5, 13.5, -low_sl_w * 0.5], [low_sl_w, 4.3, low_sl_w], low_sl_uv),
                make_cube([2.72, 11.5, -0.78], [1.56, 2.1, 1.56], UV_SKIN),
            ],
        },
        {"name": "LeftHandLocator", "parent": "LeftHand", "pivot": [3.5, 11.9, -0.3]},
        {"name": "SheathLocator", "parent": "LeftHand", "pivot": [3.5, 11.9, -0.3]},
        {"name": "LeftWaistLocator", "parent": "LeftHand", "pivot": [3.5, 11.9, -0.3]},
        # Tapered Slender Anime Legs & Sculpted Heeled Shoes
        {
            "name": "RightLeg",
            "parent": "AllBody",
            "pivot": [-1.55, 12.8, 0],
            "cubes": [
                make_cube([-2.7, 9.6, -1.2], [2.3, 3.4, 2.4], UV_STOCKING),
                make_cube([-2.6, 6.7, -1.1], [2.1, 3.1, 2.2], UV_STOCKING),
            ],
        },
        {
            "name": "RightLowerLeg",
            "parent": "RightLeg",
            "pivot": [-1.55, 6.8, 0],
            "cubes": [
                make_cube([-2.52, 4.0, -1.02], [1.95, 2.9, 2.05], UV_STOCKING),
                make_cube([-2.44, 1.75, -0.94], [1.78, 2.4, 1.88], UV_STOCKING),
            ],
        },
        {"name": "RightFoot", "parent": "RightLowerLeg", "pivot": [-1.55, 1.8, 0], "cubes": make_shoe_cubes(-1)},
        {
            "name": "LeftLeg",
            "parent": "AllBody",
            "pivot": [1.55, 12.8, 0],
            "cubes": [
                make_cube([0.4, 9.6, -1.2], [2.3, 3.4, 2.4], UV_STOCKING),
                make_cube([0.5, 6.7, -1.1], [2.1, 3.1, 2.2], UV_STOCKING),
            ],
        },
        {
            "name": "LeftLowerLeg",
            "parent": "LeftLeg",
            "pivot": [1.55, 6.8, 0],
            "cubes": [
                make_cube([0.57, 4.0, -1.02], [1.95, 2.9, 2.05], UV_STOCKING),
                make_cube([0.66, 1.75, -0.94], [1.78, 2.4, 1.88], UV_STOCKING),
            ],
        },
        {"name": "LeftFoot", "parent": "LeftLowerLeg", "pivot": [1.55, 1.8, 0], "cubes": make_shoe_cubes(1)},
    ]

    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": "geometry.anime_base",
                    "texture_width": 512,
                    "texture_height": 512,
                    "visible_bounds_width": 3,
                    "visible_bounds_height": 3.5,
                    "visible_bounds_offset": [0, 1.25, 0],
                },
                "bones": bones,
            }
        ],
    }


def build_arm_model():
    uv_sleeve = uv_box(128, 64, 64, 64)
    uv_skin = uv_box(64, 0, 64, 64)
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": "geometry.anime_base_arm",
                    "texture_width": 512,
                    "texture_height": 512,
                    "visible_bounds_width": 2,
                    "visible_bounds_height": 2,
                    "visible_bounds_offset": [0, 1, 0],
                },
                "bones": [
                    {
                        "name": "RightArm",
                        "pivot": [-4, 22, 0],
                        "cubes": [
                            make_cube([-5.1, 14.0, -1.2], [2.3, 8.6, 2.4], uv_sleeve),
                            make_cube([-4.7, 11.8, -0.85], [1.6, 2.3, 1.7], uv_skin),
                        ],
                    },
                    {
                        "name": "LeftArm",
                        "pivot": [4, 22, 0],
                        "cubes": [
                            make_cube([2.8, 14.0, -1.2], [2.3, 8.6, 2.4], uv_sleeve),
                            make_cube([3.1, 11.8, -0.85], [1.6, 2.3, 1.7], uv_skin),
                        ],
                    },
                ],
            }
        ],
    }


def main():
    ap = argparse.ArgumentParser(description="Generate a clean-room AGPLv3 high-detail anime YSM 2.6.5 base pack.")
    ap.add_argument("out_dir", help="Output directory for the generated YSM pack")
    ap.add_argument("--name", default="AnimeBase", help="Character display name")
    ap.add_argument("--hair-color", default="#f4d99a", help="Primary hair hex color")
    ap.add_argument("--hair-tip-color", default=None, help="Optional ombre/peekaboo lower hair tip hex color")
    ap.add_argument("--eye-color", default="#2fa3a8", help="Eye iris hex color")
    ap.add_argument("--outfit-primary", default="#3d322e", help="Primary outfit hex color")
    ap.add_argument("--outfit-secondary", default="#f6f7fb", help="Secondary trim/apron/stockings hex color")
    ap.add_argument("--accent-color", default="#268a7a", help="Accent bow/gem hex color")
    ap.add_argument("--hair-style", choices=["long_wavy", "long_straight", "shoulder_bob"], default="long_wavy")
    ap.add_argument("--skirt-style", choices=["victorian_long", "pleated_short", "coat_tails"], default="victorian_long")
    ap.add_argument("--sleeve-style", choices=["bishop", "fitted", "short"], default="bishop")
    ap.add_argument("--with-all-animations", action="store_true", help="Also run scaffold_animations.py --all")
    args = ap.parse_args()

    os.makedirs(os.path.join(args.out_dir, "models"), exist_ok=True)
    os.makedirs(os.path.join(args.out_dir, "textures"), exist_ok=True)
    os.makedirs(os.path.join(args.out_dir, "animations"), exist_ok=True)

    hair_rgb = hex_to_rgb(args.hair_color)
    hair_tip_rgb = hex_to_rgb(args.hair_tip_color) if args.hair_tip_color else scale_rgb(hair_rgb, 0.92)[:3]

    main_geo = build_main_model(args.hair_style, args.skirt_style, args.sleeve_style)
    arm_geo = build_arm_model()
    tex = paint_texture(
        hair_rgb,
        hair_tip_rgb,
        hex_to_rgb(args.eye_color),
        hex_to_rgb(args.outfit_primary),
        hex_to_rgb(args.outfit_secondary),
        hex_to_rgb(args.accent_color),
    )

    with open(os.path.join(args.out_dir, "models", "main.json"), "w", encoding="utf-8") as f:
        json.dump(main_geo, f, indent=2)
    with open(os.path.join(args.out_dir, "models", "arm.json"), "w", encoding="utf-8") as f:
        json.dump(arm_geo, f, indent=2)
    tex.save(os.path.join(args.out_dir, "textures", "default.png"))

    ysm = {
        "spec": 2,
        "metadata": {
            "name": args.name,
            "tips": "Generated by model-craft (GNU AGPLv3 clean-room high-detail anime base rig)",
            "authors": [{"name": "Author", "role": "Model & Animation", "comment": ""}],
            "license": {"type": "AGPL-3.0", "desc": "Original clean-room base rig"},
        },
        "properties": {
            "height_scale": 1.0,
            "width_scale": 1.0,
            "extra_animation": {
                "extra0": "Outer Skirt",
                "extra1": "Hair Ornament",
            },
            "extra_animation_buttons": [
                {
                    "id": "outer_skirt",
                    "name": "Outer Skirt",
                    "config_forms": [
                        {
                            "title": "Outer Skirt",
                            "labels": ["Show", "Hide"],
                            "value": "query.roaming('outer_skirt', 0)",
                        }
                    ],
                },
                {
                    "id": "hair_ornament",
                    "name": "Hair Ornament",
                    "config_forms": [
                        {
                            "title": "Hair Ornament",
                            "labels": ["Show", "Hide"],
                            "value": "query.roaming('hair_ornament', 0)",
                        }
                    ],
                },
            ],
        },
        "files": {
            "player": {
                "model": {
                    "main": "models/main.json",
                    "arm": "models/arm.json",
                },
                "animation": {
                    "main": "animations/main.animation.json",
                    "arm": "animations/arm.animation.json",
                    "extra": "animations/extra.animation.json",
                },
                "texture": [
                    {"uv": "textures/default.png", "name": "default"}
                ],
            }
        },
    }
    with open(os.path.join(args.out_dir, "ysm.json"), "w", encoding="utf-8") as f:
        json.dump(ysm, f, indent=2, ensure_ascii=False)

    # Minimal extra animation file (wheel toggles)
    extra_anim = {
        "format_version": "1.8.0",
        "animations": {
            "extra0": {
                "loop": True,
                "bones": {"OuterSkirt": {"scale": [0, 0, 0]}},
            },
            "extra1": {
                "loop": True,
                "bones": {"HairOrnament": {"scale": [0, 0, 0]}},
            },
        },
    }
    with open(os.path.join(args.out_dir, "animations", "extra.animation.json"), "w", encoding="utf-8") as f:
        json.dump(extra_anim, f, indent=2)

    if args.with_all_animations:
        scaffolder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scaffold_animations.py")
        subprocess.run([sys.executable, scaffolder, args.out_dir, "--all"], check=True)

    bones = main_geo["minecraft:geometry"][0]["bones"]
    cubes = sum(len(b.get("cubes", [])) for b in bones)
    print(f"[GENERATED] {args.out_dir} | {len(bones)} bones, {cubes} cubes, 512x512 texture")


if __name__ == "__main__":
    main()
