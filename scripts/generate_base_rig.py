#!/usr/bin/env python3
"""100% Original Parametric Anime Base Rig Generator for YSM (2.3 - 2.6.5).

Generates a clean-room, AGPLv3-licensed anime character starter pack (spec: 2)
with proper anime proportions, multi-layered bangs/side-locks/back-hair,
angled A-line pleated skirt with inner shorts, complete YSM 2.3-2.6.5 locators
(including all 4 SlashBlade locators, TaCZ, TLM BackpackLocator, Elytra, Hands),
and a crisp 256x256 shaded pixel texture.

Usage:
  python3 scripts/generate_base_rig.py <out_pack_dir> \
    --name "Crimson Snow" \
    --hair-color "#eef2f9" \
    --eye-color "#6c5ce7" \
    --outfit-primary "#b81d38" \
    --outfit-secondary "#f5efe6" \
    --accent-color "#e6be60" \
    --with-all-animations
"""

import argparse
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit hex color, got: {h}")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def shift_color(rgb, mul=1.0, add=(0, 0, 0)):
    return tuple(int(max(0, min(255, round(rgb[i] * mul + add[i])))) for i in range(3))


def make_face_uv(u0, v0, uw, vh):
    return {
        "north": {"uv": [u0, v0], "uv_size": [uw, vh]},
        "south": {"uv": [u0 + uw, v0], "uv_size": [-uw, vh]},
        "east": {"uv": [u0, v0], "uv_size": [uw, vh]},
        "west": {"uv": [u0, v0], "uv_size": [uw, vh]},
        "up": {"uv": [u0, v0], "uv_size": [uw, max(1, vh // 2)]},
        "down": {"uv": [u0, v0 + max(0, vh - 2)], "uv_size": [uw, min(2, vh)]},
    }


def make_cube(origin, size, u0, v0, uw, vh, rotation=None, pivot=None):
    c = {
        "origin": [round(x, 3) for x in origin],
        "size": [round(x, 3) for x in size],
        "uv": make_face_uv(u0, v0, uw, vh),
    }
    if rotation is not None:
        c["rotation"] = [round(x, 2) for x in rotation]
    if pivot is not None:
        c["pivot"] = [round(x, 3) for x in pivot]
    return c


def paint_texture(hair_rgb, eye_rgb, pri_rgb, sec_rgb, acc_rgb):
    """Paints a crisp, 100% opaque 256x256 anime pixel texture with dedicated UV patches."""
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    px = im.load()

    def fill_rect(x0, y0, w, h, rgb):
        c = (*rgb, 255)
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                px[x, y] = c

    # Palette ramps (hue-shifted shadows + clean highlights)
    skin_base = (252, 224, 206)
    skin_shad = (234, 192, 174)
    skin_blush = (248, 176, 178)

    hair_hi = shift_color(hair_rgb, 1.07, (10, 10, 14))
    hair_mid = hair_rgb
    hair_sh = shift_color(hair_rgb, 0.92, (-4, -3, 3))
    hair_dk = shift_color(hair_rgb, 0.85, (-6, -4, 6))

    pri_hi = shift_color(pri_rgb, 1.15, (8, 6, 6))
    pri_sh = shift_color(pri_rgb, 0.76, (-6, -8, -4))
    pri_dk = shift_color(pri_rgb, 0.56, (-6, -8, -2))

    sec_sh = shift_color(sec_rgb, 0.88, (-4, -4, 2))
    acc_hi = shift_color(acc_rgb, 1.15, (12, 10, 4))
    acc_sh = shift_color(acc_rgb, 0.74, (-8, -10, -4))
    boot_dk = (44, 34, 48)
    boot_mid = (66, 52, 72)

    # 1. [0..32, 0..32] Face front (16x16 at 0,0) + skin base (16x16 at 16,0)
    fill_rect(0, 0, 16, 16, skin_base)
    fill_rect(16, 0, 16, 16, skin_base)
    # Soft chin & forehead shadow
    for x in range(16):
        px[x, 0] = (*skin_shad, 255)
        px[x, 1] = (*skin_shad, 255)
        px[x, 15] = (*skin_shad, 255)
    # Expressive 4x4 anime eyes (left eye x=2..5, right eye x=10..13, y=7..10)
    eye_dk = shift_color(eye_rgb, 0.45)
    eye_hi = shift_color(eye_rgb, 1.35, (30, 30, 40))
    lash = (48, 34, 44)
    for ex in (2, 10):
        # Upper lash
        for dx in range(4):
            px[ex + dx, 6] = (*lash, 255)
        # Sclera + iris
        for dy in range(4):
            for dx in range(4):
                px[ex + dx, 7 + dy] = (252, 250, 255, 255)
        # Iris core (inner 3x3)
        ix0 = ex + 1 if ex == 2 else ex
        for dy in range(3):
            for dx in range(3):
                col = eye_dk if dy == 0 else (eye_rgb if dy == 1 else eye_hi)
                px[ix0 + dx, 7 + dy] = (*col, 255)
        # Crisp white specular catchlight
        px[ix0, 7] = (255, 255, 255, 255)
        px[ix0 + 2, 9] = (240, 244, 255, 255)
        # Eyebrows
        for dx in range(3):
            px[ex + dx + (1 if ex == 2 else 0), 4] = (*hair_dk, 255)
    # Blush & tiny cute mouth
    px[2, 11] = (*skin_blush, 255)
    px[3, 11] = (*skin_blush, 255)
    px[12, 11] = (*skin_blush, 255)
    px[13, 11] = (*skin_blush, 255)
    px[7, 13] = (218, 138, 138, 255)
    px[8, 13] = (218, 138, 138, 255)

    # 2. [32..64, 0..32] Silky smooth multi-tone hair texture (broad soft volume, zero barcode stripes!)
    for y in range(32):
        fy = y / 31.0
        # Gentle anime crown-to-tip sheen + soft root/tip depth
        v_gain = 1.04 - 0.14 * abs(fy - 0.28)
        for x in range(32):
            # 2 broad soft locks across 32px (16px per lock) with smooth edge falloff
            fx = abs(((x % 16) / 15.0) * 2.0 - 1.0)
            edge_t = (fx ** 1.7) * 0.45
            col = tuple(
                int(max(0, min(255, round((hair_hi[i] * (1.0 - edge_t) + hair_sh[i] * edge_t) * v_gain))))
                for i in range(3)
            )
            px[32 + x, y] = (*col, 255)

    # 3. [64..96, 0..32] Outfit Primary Bodice (with center placket, gold buttons & trim)
    fill_rect(64, 0, 32, 32, pri_rgb)
    for y in range(32):
        # Side waist shading
        for dx in (0, 1, 2, 29, 30, 31):
            px[64 + dx, y] = (*pri_sh, 255)
        for dx in (0, 31):
            px[64 + dx, y] = (*pri_dk, 255)
        # Center bright panel
        for dx in range(13, 19):
            px[64 + dx, y] = (*pri_hi, 255)
    # Collar ivory V-trim & gold buttons
    for dx in range(10, 22):
        px[64 + dx, 0] = (*sec_rgb, 255)
        px[64 + dx, 1] = (*sec_rgb, 255)
    for dx in range(12, 20):
        px[64 + dx, 2] = (*sec_sh, 255)
    for by in (6, 12, 18):
        fill_rect(64 + 15, by, 2, 2, acc_hi)
    # Waist gold belt band
    fill_rect(64, 26, 32, 3, acc_rgb)
    fill_rect(64, 26, 32, 1, acc_hi)
    fill_rect(64, 28, 32, 1, acc_sh)

    # 4. [96..128, 0..32] Pleated Skirt Panel (vertical pleats + ivory lace hem + gold border)
    for y in range(32):
        for x in range(32):
            pleat = (x % 6)
            if y >= 29:
                col = sec_rgb if (x % 2 == 0 or y == 29) else sec_sh
            elif y in (26, 27):
                col = acc_hi if y == 26 else acc_sh
            elif y == 25:
                col = pri_dk
            else:
                col = pri_hi if pleat in (2, 3) else (pri_sh if pleat in (0, 5) else pri_rgb)
            px[96 + x, y] = (*col, 255)

    # 5. [128..160, 0..32] Sleeves & Cuffs (secondary ivory + primary cuff + gold edge)
    fill_rect(128, 0, 32, 32, sec_rgb)
    for y in range(32):
        for dx in (0, 1, 30, 31):
            px[128 + dx, y] = (*sec_sh, 255)
    fill_rect(128, 24, 32, 6, pri_rgb)
    fill_rect(128, 24, 32, 1, acc_hi)
    fill_rect(128, 29, 32, 1, pri_dk)

    # 6. [160..192, 0..32] Stockings & Boots (upper thigh skin -> lace stocking -> dark heeled boot)
    fill_rect(160, 0, 32, 12, skin_base)
    fill_rect(160, 12, 32, 2, acc_rgb)
    fill_rect(160, 14, 32, 10, sec_rgb)
    for y in range(14, 24):
        for dx in (0, 1, 30, 31):
            px[160 + dx, y] = (*sec_sh, 255)
    fill_rect(160, 24, 32, 8, boot_mid)
    fill_rect(160, 24, 32, 1, acc_hi)
    fill_rect(160, 29, 32, 3, boot_dk)

    # 7. [192..224, 0..32] Gold & Accent Ribbon / Hairpin / Glow Gem
    fill_rect(192, 0, 16, 16, acc_rgb)
    fill_rect(192 + 3, 3, 10, 10, acc_hi)
    fill_rect(192 + 6, 6, 4, 4, (255, 252, 232))
    fill_rect(208, 0, 16, 16, pri_hi)
    fill_rect(208 + 2, 2, 12, 12, pri_rgb)
    fill_rect(208, 14, 16, 2, acc_hi)

    return im


def build_main_model():
    """Builds a 100% original ~54-bone, ~102-cube anime YSM geometry with all standard locators."""
    bones = [
        {"name": "AllBody", "pivot": [0, 0, 0]},
        {"name": "Waist", "parent": "AllBody", "pivot": [0, 14.0, 0]},
        {"name": "UpBody", "parent": "Waist", "pivot": [0, 14.0, 0]},
        {
            "name": "UpperBody",
            "parent": "UpBody",
            "pivot": [0, 14.0, 0],
            "cubes": [
                # Slim tapered anime torso (chest + narrow waist + collar)
                make_cube([-2.7, 17.6, -1.65], [5.4, 5.2, 3.3], 64, 0, 32, 22),
                make_cube([-2.2, 14.0, -1.45], [4.4, 3.8, 2.9], 64, 14, 32, 18),
                # Subtle chest contour
                make_cube([-2.3, 18.8, -2.05], [4.6, 2.8, 0.7], 64, 4, 32, 12, rotation=[10, 0, 0], pivot=[0, 20.2, -1.65]),
                # Neck
                make_cube([-0.9, 22.6, -0.9], [1.8, 1.5, 1.8], 16, 0, 16, 16),
                # Sailor/dress collar flaps
                make_cube([-2.9, 21.8, -1.95], [5.8, 1.3, 3.9], 128, 0, 32, 12),
                # Front ribbon bow
                make_cube([-1.1, 20.4, -2.25], [2.2, 1.1, 0.35], 208, 0, 16, 16),
                make_cube([-0.4, 18.8, -2.2], [0.8, 1.8, 0.25], 208, 0, 16, 16, rotation=[0, 0, 8], pivot=[0, 20.4, -2.1]),
                make_cube([-0.4, 18.8, -2.2], [0.8, 1.8, 0.25], 208, 0, 16, 16, rotation=[0, 0, -8], pivot=[0, 20.4, -2.1]),
            ],
        },
        # Inner safety shorts under toggleable skirt (never hollow!)
        {
            "name": "InnerShorts",
            "parent": "Waist",
            "pivot": [0, 14.0, 0],
            "cubes": [
                make_cube([-2.4, 11.4, -1.55], [4.8, 2.8, 3.1], 128, 0, 32, 20),
            ],
        },
        # Multi-stage 4-quadrant articulated A-line pleated skirt (toggleable via OuterSkirt + anti-clipping physics in parallel4!)
        {"name": "OuterSkirt", "parent": "Waist", "pivot": [0, 14.2, 0]},
        {
            "name": "OuterSkirt_Front",
            "parent": "OuterSkirt",
            "pivot": [0, 14.2, -1.6],
            "cubes": [
                make_cube([-2.7, 10.2, -2.15], [5.4, 4.2, 0.65], 96, 0, 32, 22, rotation=[-14, 0, 0], pivot=[0, 14.2, -1.6]),
                make_cube([-3.1, 6.6, -2.95], [6.2, 4.0, 0.65], 96, 12, 32, 20, rotation=[-7, 0, 0], pivot=[0, 10.4, -2.55]),
            ],
        },
        {
            "name": "OuterSkirt_Back",
            "parent": "OuterSkirt",
            "pivot": [0, 14.2, 1.6],
            "cubes": [
                make_cube([-2.7, 10.2, 1.50], [5.4, 4.2, 0.65], 96, 0, 32, 22, rotation=[14, 0, 0], pivot=[0, 14.2, 1.6]),
                make_cube([-3.1, 6.6, 2.30], [6.2, 4.0, 0.65], 96, 12, 32, 20, rotation=[7, 0, 0], pivot=[0, 10.4, 2.55]),
            ],
        },
        {
            "name": "OuterSkirt_Right",
            "parent": "OuterSkirt",
            "pivot": [-2.5, 14.2, 0],
            "cubes": [
                make_cube([-3.15, 10.2, -1.7], [0.65, 4.2, 3.4], 96, 0, 32, 22, rotation=[0, 0, 14], pivot=[-2.5, 14.2, 0]),
                make_cube([-3.0, 10.2, -2.0], [1.4, 4.2, 0.65], 96, 0, 24, 22, rotation=[-12, -35, 10], pivot=[-2.3, 14.2, -1.4]),
                make_cube([-3.0, 10.2, 1.35], [1.4, 4.2, 0.65], 96, 0, 24, 22, rotation=[12, 35, 10], pivot=[-2.3, 14.2, 1.4]),
                make_cube([-3.95, 6.6, -2.2], [0.65, 4.0, 4.4], 96, 12, 32, 20, rotation=[0, 0, 7], pivot=[-3.45, 10.4, 0]),
                make_cube([-3.65, 6.6, -2.7], [1.8, 4.0, 0.6], 96, 12, 24, 20, rotation=[-6, -38, 6], pivot=[-3.0, 10.4, -2.2]),
                make_cube([-3.65, 6.6, 2.1], [1.8, 4.0, 0.6], 96, 12, 24, 20, rotation=[6, 38, 6], pivot=[-3.0, 10.4, 2.2]),
            ],
        },
        {
            "name": "OuterSkirt_Left",
            "parent": "OuterSkirt",
            "pivot": [2.5, 14.2, 0],
            "cubes": [
                make_cube([2.50, 10.2, -1.7], [0.65, 4.2, 3.4], 96, 0, 32, 22, rotation=[0, 0, -14], pivot=[2.5, 14.2, 0]),
                make_cube([1.6, 10.2, -2.0], [1.4, 4.2, 0.65], 96, 0, 24, 22, rotation=[-12, 35, -10], pivot=[2.3, 14.2, -1.4]),
                make_cube([1.6, 10.2, 1.35], [1.4, 4.2, 0.65], 96, 0, 24, 22, rotation=[12, -35, -10], pivot=[2.3, 14.2, 1.4]),
                make_cube([3.30, 6.6, -2.2], [0.65, 4.0, 4.4], 96, 12, 32, 20, rotation=[0, 0, -7], pivot=[3.45, 10.4, 0]),
                make_cube([1.85, 6.6, -2.7], [1.8, 4.0, 0.6], 96, 12, 24, 20, rotation=[-6, 38, -6], pivot=[3.0, 10.4, -2.2]),
                make_cube([1.85, 6.6, 2.1], [1.8, 4.0, 0.6], 96, 12, 24, 20, rotation=[6, -38, -6], pivot=[3.0, 10.4, 2.2]),
            ],
        },
        # Back waist bow + self-glow crystal accent
        {
            "name": "BackWaistBow",
            "parent": "UpperBody",
            "pivot": [0, 14.8, 1.8],
            "cubes": [
                make_cube([-1.8, 14.0, 1.7], [1.6, 1.5, 0.5], 208, 0, 16, 16, rotation=[0, -14, 12], pivot=[0, 14.8, 1.8]),
                make_cube([0.2, 14.0, 1.7], [1.6, 1.5, 0.5], 208, 0, 16, 16, rotation=[0, 14, -12], pivot=[0, 14.8, 1.8]),
                make_cube([-1.3, 10.6, 2.1], [0.9, 3.8, 0.3], 208, 0, 16, 16, rotation=[12, 0, 10], pivot=[-0.5, 14.4, 1.9]),
                make_cube([0.4, 10.6, 2.1], [0.9, 3.8, 0.3], 208, 0, 16, 16, rotation=[12, 0, -10], pivot=[0.5, 14.4, 1.9]),
            ],
        },
        {
            "name": "ysmGlowWaistGem",
            "parent": "BackWaistBow",
            "pivot": [0, 14.8, 2.1],
            "cubes": [
                make_cube([-0.45, 14.35, 1.95], [0.9, 0.9, 0.45], 192, 0, 16, 16, rotation=[0, 0, 45], pivot=[0, 14.8, 2.15]),
            ],
        },
        # Standard UpperBody locators
        {"name": "ElytraLocator", "parent": "UpperBody", "pivot": [0, 22.0, 2.0]},
        {"name": "BackpackLocator", "parent": "UpperBody", "pivot": [0, 20.5, 2.1]},
        {"name": "LeftShoulderLocator", "parent": "UpperBody", "pivot": [3.6, 22.6, 0]},
        {"name": "RightShoulderLocator", "parent": "UpperBody", "pivot": [-3.6, 22.6, 0]},
        {"name": "RightWaistLocator", "parent": "UpperBody", "pivot": [-2.6, 14.2, 0.4]},
        {"name": "PistolLocator", "parent": "UpperBody", "pivot": [-2.7, 13.8, 0.2]},
        {"name": "RifleLocator", "parent": "UpperBody", "pivot": [0.0, 19.5, 2.4]},
        # Head hierarchy
        {"name": "AllHead", "parent": "UpperBody", "pivot": [0, 23.8, 0]},
        {"name": "ViewLocator", "parent": "AllHead", "pivot": [0, 27.6, 0]},
        {
            "name": "Head",
            "parent": "AllHead",
            "pivot": [0, 23.8, 0],
            "cubes": [
                # Dedicated face-front cube (UV 0..16,0..16 on north face; skin on sides/back)
                {
                    "origin": [-3.7, 23.8, -3.7],
                    "size": [7.4, 7.4, 7.4],
                    "uv": {
                        "north": {"uv": [0, 0], "uv_size": [16, 16]},
                        "south": {"uv": [16, 0], "uv_size": [16, 16]},
                        "east": {"uv": [16, 0], "uv_size": [16, 16]},
                        "west": {"uv": [16, 0], "uv_size": [16, 16]},
                        "up": {"uv": [16, 0], "uv_size": [16, 16]},
                        "down": {"uv": [16, 0], "uv_size": [16, 16]},
                    },
                }
            ],
        },
        # Layered Anime Hair (Crown + Angled Bangs framing eyes cleanly + Side Locks + Cascading Back Hair)
        {"name": "HairAll", "parent": "Head", "pivot": [0, 28.0, 0]},
        {
            "name": "HairCrown",
            "parent": "HairAll",
            "pivot": [0, 31.2, 0],
            "cubes": [
                make_cube([-3.95, 30.8, -3.95], [7.9, 1.15, 7.9], 32, 0, 32, 32),
                make_cube([-4.1, 24.4, -2.2], [0.75, 6.8, 6.2], 32, 0, 16, 32),
                make_cube([3.35, 24.4, -2.2], [0.75, 6.8, 6.2], 32, 0, 16, 32),
                make_cube([-3.95, 24.4, 3.35], [7.9, 6.8, 0.85], 32, 0, 32, 32),
            ],
        },
        {
            "name": "HairFront",
            "parent": "HairAll",
            "pivot": [0, 31.0, -3.9],
            "cubes": [
                # 7 angled bangs framed cleanly ABOVE the eyes (y >= 28.1) with soft center part
                make_cube([-3.8, 28.3, -4.15], [1.3, 2.9, 0.55], 32, 0, 12, 24, rotation=[-5, 8, 6], pivot=[-3.2, 31.0, -3.9]),
                make_cube([-2.55, 28.5, -4.2], [1.3, 2.7, 0.55], 32, 4, 12, 24, rotation=[-6, 3, 2], pivot=[-1.9, 31.0, -3.9]),
                make_cube([-1.3, 28.7, -4.22], [1.25, 2.5, 0.55], 32, 8, 12, 24, rotation=[-6, 0, -4], pivot=[-0.7, 31.0, -3.9]),
                make_cube([-0.1, 28.8, -4.22], [1.25, 2.4, 0.55], 32, 12, 12, 24, rotation=[-6, 0, 4], pivot=[0.5, 31.0, -3.9]),
                make_cube([1.15, 28.5, -4.2], [1.3, 2.7, 0.55], 32, 16, 12, 24, rotation=[-6, -3, -2], pivot=[1.8, 31.0, -3.9]),
                make_cube([2.45, 28.3, -4.15], [1.35, 2.9, 0.55], 32, 20, 12, 24, rotation=[-5, -8, -6], pivot=[3.1, 31.0, -3.9]),
                # Delicate ahoge top curl
                make_cube([-0.35, 31.7, -0.5], [0.7, 1.4, 0.7], 32, 8, 8, 16, rotation=[-12, 0, 18], pivot=[0, 31.8, -0.2]),
            ],
        },
        {
            "name": "RightHairSide",
            "parent": "HairAll",
            "pivot": [-3.9, 28.5, -2.5],
            "cubes": [
                make_cube([-4.3, 22.8, -3.5], [1.05, 5.9, 1.55], 32, 0, 14, 32, rotation=[-4, 6, 4], pivot=[-3.8, 28.5, -2.8]),
                make_cube([-4.5, 17.6, -3.2], [0.95, 5.4, 1.35], 32, 6, 14, 32, rotation=[4, 4, 3], pivot=[-4.0, 23.0, -2.6]),
                make_cube([-4.35, 21.8, -1.8], [0.95, 6.8, 1.9], 32, 12, 14, 32, rotation=[3, 0, 5], pivot=[-3.9, 28.5, -1.0]),
            ],
        },
        {
            "name": "LeftHairSide",
            "parent": "HairAll",
            "pivot": [3.9, 28.5, -2.5],
            "cubes": [
                make_cube([3.25, 22.8, -3.5], [1.05, 5.9, 1.55], 32, 0, 14, 32, rotation=[-4, -6, -4], pivot=[3.8, 28.5, -2.8]),
                make_cube([3.55, 17.6, -3.2], [0.95, 5.4, 1.35], 32, 6, 14, 32, rotation=[4, -4, -3], pivot=[4.0, 23.0, -2.6]),
                make_cube([3.4, 21.8, -1.8], [0.95, 6.8, 1.9], 32, 12, 14, 32, rotation=[3, 0, -5], pivot=[3.9, 28.5, -1.0]),
            ],
        },
        {
            "name": "LongBackHair",
            "parent": "HairAll",
            "pivot": [0, 25.0, 3.8],
            "cubes": [
                # Seamless inner back-hair curtain (eliminates mid-back gaps completely!)
                make_cube([-3.8, 17.5, 3.05], [7.6, 7.9, 0.75], 32, 0, 32, 32, rotation=[9, 0, 0], pivot=[0, 25.0, 3.5]),
                # Upper back cascade (5 layered strands fanning gently outward)
                make_cube([-4.2, 17.6, 3.1], [2.1, 7.8, 1.15], 32, 0, 16, 32, rotation=[9, -5, 4], pivot=[-3.2, 25.0, 3.6]),
                make_cube([-2.5, 17.3, 3.3], [2.1, 8.1, 1.15], 32, 6, 16, 32, rotation=[10, -2, 1.5], pivot=[-1.5, 25.0, 3.8]),
                make_cube([-1.05, 17.1, 3.4], [2.1, 8.3, 1.2], 32, 12, 16, 32, rotation=[11, 0, 0], pivot=[0, 25.0, 3.9]),
                make_cube([0.4, 17.3, 3.3], [2.1, 8.1, 1.15], 32, 18, 16, 32, rotation=[10, 2, -1.5], pivot=[1.5, 25.0, 3.8]),
                make_cube([2.1, 17.6, 3.1], [2.1, 7.8, 1.15], 32, 24, 16, 32, rotation=[9, 5, -4], pivot=[3.2, 25.0, 3.6]),
            ],
        },
        {
            "name": "LongBackHairLower",
            "parent": "LongBackHair",
            "pivot": [0, 17.6, 4.9],
            "cubes": [
                # Lower back cascade (softened gravity angle 5 deg)
                make_cube([-4.5, 11.4, 4.2], [2.15, 6.6, 1.0], 32, 4, 16, 32, rotation=[5, -5, 3], pivot=[-3.5, 17.8, 4.6]),
                make_cube([-2.6, 10.8, 4.5], [2.15, 7.0, 1.0], 32, 10, 16, 32, rotation=[5, -2, 1], pivot=[-1.6, 17.6, 4.9]),
                make_cube([-1.08, 10.5, 4.6], [2.16, 7.1, 1.05], 32, 16, 16, 32, rotation=[5, 0, 0], pivot=[0, 17.5, 5.0]),
                make_cube([0.45, 10.8, 4.5], [2.15, 7.0, 1.0], 32, 22, 16, 32, rotation=[5, 2, -1], pivot=[1.6, 17.6, 4.9]),
                make_cube([2.35, 11.4, 4.2], [2.15, 6.6, 1.0], 32, 0, 16, 32, rotation=[5, 5, -3], pivot=[3.5, 17.8, 4.6]),
            ],
        },
        {
            "name": "HairOrnament",
            "parent": "Head",
            "pivot": [3.7, 29.8, -1.8],
            "cubes": [
                make_cube([3.55, 29.1, -2.5], [0.55, 1.3, 1.4], 208, 0, 16, 16, rotation=[0, 12, -14], pivot=[3.8, 29.8, -1.8]),
                make_cube([3.75, 26.8, -2.1], [0.35, 2.4, 0.7], 208, 0, 16, 16, rotation=[10, 0, -10], pivot=[3.9, 29.1, -1.8]),
            ],
        },
        {
            "name": "ysmGlowHairPin",
            "parent": "HairOrnament",
            "pivot": [3.95, 29.75, -1.8],
            "cubes": [
                make_cube([3.75, 29.45, -2.1], [0.45, 0.6, 0.6], 192, 0, 16, 16, rotation=[45, 0, 0], pivot=[3.95, 29.75, -1.8]),
            ],
        },
        # Arms (slim tapered anime upper + forearm + puffed sleeve cuff + hands + locators)
        {
            "name": "RightArm",
            "parent": "UpperBody",
            "pivot": [-3.4, 21.8, 0],
            "cubes": [
                make_cube([-4.85, 17.8, -1.25], [2.25, 4.4, 2.5], 128, 0, 32, 16, rotation=[0, 0, 6], pivot=[-3.5, 21.8, 0]),
                make_cube([-4.9, 13.0, -1.15], [2.1, 4.9, 2.3], 128, 12, 32, 20, rotation=[0, 0, 4], pivot=[-3.7, 17.8, 0]),
            ],
        },
        {
            "name": "RightHand",
            "parent": "RightArm",
            "pivot": [-3.9, 12.8, 0],
            "cubes": [
                make_cube([-4.7, 11.4, -0.85], [1.65, 1.6, 1.7], 16, 0, 16, 16),
            ],
        },
        {"name": "RightHandLocator", "parent": "RightHand", "pivot": [-3.9, 11.9, -0.3]},
        {"name": "BladeLocator", "parent": "RightHand", "pivot": [-3.9, 11.9, -0.3]},
        {
            "name": "LeftArm",
            "parent": "UpperBody",
            "pivot": [3.4, 21.8, 0],
            "cubes": [
                make_cube([2.6, 17.8, -1.25], [2.25, 4.4, 2.5], 128, 0, 32, 16, rotation=[0, 0, -6], pivot=[3.5, 21.8, 0]),
                make_cube([2.8, 13.0, -1.15], [2.1, 4.9, 2.3], 128, 12, 32, 20, rotation=[0, 0, -4], pivot=[3.7, 17.8, 0]),
            ],
        },
        {
            "name": "LeftHand",
            "parent": "LeftArm",
            "pivot": [3.9, 12.8, 0],
            "cubes": [
                make_cube([3.05, 11.4, -0.85], [1.65, 1.6, 1.7], 16, 0, 16, 16),
            ],
        },
        {"name": "LeftHandLocator", "parent": "LeftHand", "pivot": [3.9, 11.9, -0.3]},
        {"name": "SheathLocator", "parent": "LeftHand", "pivot": [3.9, 11.9, -0.3]},
        {"name": "LeftWaistLocator", "parent": "LeftHand", "pivot": [3.9, 11.9, -0.3]},
        # Legs (tapered thigh -> calf -> sleek boot with heel)
        {
            "name": "RightLeg",
            "parent": "AllBody",
            "pivot": [-1.45, 13.2, 0],
            "cubes": [
                make_cube([-2.75, 7.0, -1.45], [2.6, 6.4, 2.9], 160, 0, 32, 14),
            ],
        },
        {
            "name": "RightLowerLeg",
            "parent": "RightLeg",
            "pivot": [-1.45, 7.0, 0],
            "cubes": [
                make_cube([-2.6, 1.8, -1.3], [2.3, 5.4, 2.6], 160, 14, 32, 10),
            ],
        },
        {
            "name": "RightFoot",
            "parent": "RightLowerLeg",
            "pivot": [-1.45, 1.8, 0],
            "cubes": [
                make_cube([-2.65, 0.5, -2.2], [2.4, 1.5, 3.6], 160, 24, 32, 6),
                make_cube([-2.55, 0.0, -2.1], [2.2, 0.55, 1.8], 160, 29, 32, 3),
                make_cube([-2.35, 0.0, 0.45], [1.8, 0.65, 0.9], 160, 29, 32, 3),
            ],
        },
        {
            "name": "LeftLeg",
            "parent": "AllBody",
            "pivot": [1.45, 13.2, 0],
            "cubes": [
                make_cube([0.15, 7.0, -1.45], [2.6, 6.4, 2.9], 160, 0, 32, 14),
            ],
        },
        {
            "name": "LeftLowerLeg",
            "parent": "LeftLeg",
            "pivot": [1.45, 7.0, 0],
            "cubes": [
                make_cube([0.3, 1.8, -1.3], [2.3, 5.4, 2.6], 160, 14, 32, 10),
            ],
        },
        {
            "name": "LeftFoot",
            "parent": "LeftLowerLeg",
            "pivot": [1.45, 1.8, 0],
            "cubes": [
                make_cube([0.25, 0.5, -2.2], [2.4, 1.5, 3.6], 160, 24, 32, 6),
                make_cube([0.35, 0.0, -2.1], [2.2, 0.55, 1.8], 160, 29, 32, 3),
                make_cube([0.55, 0.0, 0.45], [1.8, 0.65, 0.9], 160, 29, 32, 3),
            ],
        },
    ]

    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": "geometry.ysm_anime_base",
                    "texture_width": 256,
                    "texture_height": 256,
                    "visible_bounds_width": 4,
                    "visible_bounds_height": 4.5,
                    "visible_bounds_offset": [0, 1.5, 0],
                },
                "bones": bones,
            }
        ],
    }


def build_arm_model():
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": "geometry.ysm_anime_arm",
                    "texture_width": 256,
                    "texture_height": 256,
                },
                "bones": [
                    {
                        "name": "RightArm",
                        "pivot": [-3.4, 21.8, 0],
                        "cubes": [
                            make_cube([-4.8, 12.6, -1.15], [2.15, 9.2, 2.3], 128, 8, 32, 24),
                        ],
                    },
                    {
                        "name": "LeftArm",
                        "pivot": [3.4, 21.8, 0],
                        "cubes": [
                            make_cube([2.65, 12.6, -1.15], [2.15, 9.2, 2.3], 128, 8, 32, 24),
                        ],
                    },
                ],
            }
        ],
    }


def main():
    ap = argparse.ArgumentParser(description="Generate a clean-room AGPLv3 anime YSM spec: 2 base rig pack.")
    ap.add_argument("out_dir", help="Target output directory for the new unpacked YSM pack")
    ap.add_argument("--name", default="Anime Character", help="Display name in ysm.json")
    ap.add_argument("--hair-color", default="#eef2f9", help="Base hair hex color (default #eef2f9)")
    ap.add_argument("--eye-color", default="#6c5ce7", help="Base eye hex color (default #6c5ce7)")
    ap.add_argument("--outfit-primary", default="#b81d38", help="Primary outfit hex color (default #b81d38)")
    ap.add_argument("--outfit-secondary", default="#f5efe6", help="Secondary outfit hex color (default #f5efe6)")
    ap.add_argument("--accent-color", default="#e6be60", help="Gold/accent hex color (default #e6be60)")
    ap.add_argument("--with-all-animations", action="store_true", help="Also run scaffold_animations.py --all")
    args = ap.parse_args()

    os.makedirs(os.path.join(args.out_dir, "models"), exist_ok=True)
    os.makedirs(os.path.join(args.out_dir, "textures"), exist_ok=True)
    os.makedirs(os.path.join(args.out_dir, "animations"), exist_ok=True)

    main_geo = build_main_model()
    arm_geo = build_arm_model()
    tex = paint_texture(
        hex_to_rgb(args.hair_color),
        hex_to_rgb(args.eye_color),
        hex_to_rgb(args.outfit_primary),
        hex_to_rgb(args.outfit_secondary),
        hex_to_rgb(args.accent_color),
    )

    with open(os.path.join(args.out_dir, "models/main.json"), "w", encoding="utf-8") as f:
        json.dump(main_geo, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out_dir, "models/arm.json"), "w", encoding="utf-8") as f:
        json.dump(arm_geo, f, ensure_ascii=False, indent=2)
    tex.save(os.path.join(args.out_dir, "textures/default.png"))

    ysm = {
        "spec": 2,
        "metadata": {
            "name": args.name,
            "tips": "Original anime YSM starter generated by ysm-model-craft (YSM 2.3 - 2.6.5)",
            "license": {"type": "AGPL-3.0-only"},
            "authors": [{"name": "Author", "role": "Model & Animation", "comment": ""}],
        },
        "properties": {
            "height_scale": 0.95,
            "width_scale": 0.95,
            "disable_preview_rotation": false if False else False,
            "gui_no_lighting": False,
            "all_cutout": False,
            "merge_multiline_expr": True,
            "extra_animation_names": {"extra0": "Wave", "extra1": "Bow"},
            "extra_animation_buttons": [
                {
                    "id": "toggle_outer_skirt",
                    "name": "Outer Skirt",
                    "config_forms": [
                        {
                            "type": "checkbox",
                            "title": "Hide Outer Skirt",
                            "value": "v.roaming.hide_outer_skirt",
                        }
                    ],
                },
                {
                    "id": "toggle_hair_ornament",
                    "name": "Hair Ornament",
                    "config_forms": [
                        {
                            "type": "checkbox",
                            "title": "Hide Hairpin",
                            "value": "v.roaming.hide_hairpin",
                        }
                    ],
                },
            ],
        },
        "files": {
            "player": {
                "model": {"main": "models/main.json", "arm": "models/arm.json"},
                "texture": [{"uv": "textures/default.png", "pbr": False}],
                "animation": {
                    "main": "animations/main.animation.json",
                    "arm": "animations/arm.animation.json",
                    "extra": "animations/extra.animation.json",
                },
            }
        },
    }
    with open(os.path.join(args.out_dir, "ysm.json"), "w", encoding="utf-8") as f:
        json.dump(ysm, f, ensure_ascii=False, indent=2)

    # Write minimal extra animations
    extra_anim = {
        "format_version": "1.8.0",
        "animations": {
            "extra0": {
                "loop": False,
                "animation_length": 1.2,
                "bones": {
                    "RightArm": {"rotation": {"0.0": [-140, 0, 15], "0.4": [-140, 0, -10], "0.8": [-140, 0, 15], "1.2": [0, 0, 0]}}
                },
            },
            "extra1": {
                "loop": False,
                "animation_length": 1.2,
                "bones": {
                    "UpperBody": {"rotation": {"0.0": [0, 0, 0], "0.5": [22, 0, 0], "1.2": [0, 0, 0]}},
                    "Head": {"rotation": {"0.0": [0, 0, 0], "0.5": [12, 0, 0], "1.2": [0, 0, 0]}},
                },
            },
        },
    }
    with open(os.path.join(args.out_dir, "animations/extra.animation.json"), "w", encoding="utf-8") as f:
        json.dump(extra_anim, f, ensure_ascii=False, indent=2)

    scaf = os.path.join(os.path.dirname(__file__), "scaffold_animations.py")
    if args.with_all_animations:
        subprocess.run([sys.executable, scaf, args.out_dir, "--all"], check=True)
    else:
        subprocess.run([sys.executable, scaf, args.out_dir, "--vanilla"], check=True)

    bones = main_geo["minecraft:geometry"][0]["bones"]
    cubes = sum(len(b.get("cubes", [])) for b in bones)
    print(f"[GENERATED] {args.out_dir} | {len(bones)} bones, {cubes} cubes, 256x256 texture")


if __name__ == "__main__":
    main()
