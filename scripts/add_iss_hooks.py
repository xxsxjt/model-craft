#!/usr/bin/env python3
"""Scaffold and register the 19 standard Iron's Spells 'n Spellbooks (ISS) casting animations into a YSM pack.

Usage:
  python3 scripts/add_iss_hooks.py <pack_dir> [--draw-bone CustomWeapon] [--hide-bone BackStaff]
"""

import argparse
import json
import os


ISS_HOOKS = {
    'iss:instant_projectile':          ([-68, -12, 8],   [-15, 0, 0], False),
    'iss:instant_slash':               ([-52, -35, 22],  [-10, 0, 0], False),
    'iss:continuous_thrust':           ([-82, -6, 4],    [-20, 0, 0], True),
    'iss:continuous_overhead':         ([-148, 0, 14],   [-12, 0, 0], True),
    'iss:long_cast':                   ([-115, -18, 12], [-25, 0, 0], True),
    'iss:long_cast_finish':            ([-75, -8, 6],    [-10, 0, 0], False),
    'iss:charged_throw':               ([-95, -22, 16],  [-15, 0, 0], False),
    'iss:charge_arrow':                ([-88, -28, 6],   [-12, 0, 0], True),
    'iss:charge_wavy':                 ([-108, -15, 18], [-22, 0, 0], True),
    'iss:charge_raised_hand':          ([-152, -8, 12],  [-10, 0, 0], True),
    'iss:charge_black_hole':           ([-128, -20, 20], [-28, 0, 0], True),
    'iss:touch_ground':                ([-42, -10, 6],   [22, 0, 0],  False),
    'iss:instant_self':                ([-122, -25, 15], [-18, 0, 0], False),
    'iss:horizontal_slash_one_handed': ([-60, -40, 28],  [-8, 0, 0],  False),
    'iss:cross_arms':                  ([-75, 25, -18],  [-15, 0, 0], False),
    'iss:cast_t_pose':                 ([-90, 0, 72],    [-10, 0, 0], False),
    'iss:stomp':                       ([-55, -12, 14],  [10, 0, 0],  False),
    'iss:charge_spit':                 ([-92, -14, 10],  [-14, 0, 0], True),
    'iss:charge_spit_finish':          ([-70, -8, 6],    [-8, 0, 0],  False),
}


def add_iss_hooks(pack_dir, draw_bone=None, hide_bone=None):
    anims = {}
    for name, (r_rot, l_rot, hold) in ISS_HOOKS.items():
        bones = {
            'RightArm': {'rotation': {'0.0': [0, 0, 0], '0.2': r_rot, '0.85': r_rot}},
            'LeftArm':  {'rotation': {'0.0': [0, 0, 0], '0.2': l_rot, '0.85': l_rot}},
        }
        if draw_bone:
            bones[draw_bone] = {'scale': '1'}
        if hide_bone:
            bones[hide_bone] = {'scale': '0'}
        anims[name] = {
            'loop': 'hold_on_last_frame' if hold else False,
            'animation_length': 0.85,
            'bones': bones,
        }

    anim_dir = os.path.join(pack_dir, 'animations')
    os.makedirs(anim_dir, exist_ok=True)
    iss_path = os.path.join(anim_dir, 'iss.animation.json')
    with open(iss_path, 'w', encoding='utf-8') as f:
        json.dump({'format_version': '1.8.0', 'animations': anims}, f, ensure_ascii=False, indent=2)

    ysm_path = os.path.join(pack_dir, 'ysm.json')
    if os.path.exists(ysm_path):
        with open(ysm_path, 'r', encoding='utf-8') as f:
            ym = json.load(f, strict=False)
        ym.setdefault('files', {}).setdefault('player', {}).setdefault('animation', {})['iss'] = 'animations/iss.animation.json'
        with open(ysm_path, 'w', encoding='utf-8') as f:
            json.dump(ym, f, ensure_ascii=False, indent=2)
    print(f"[OK] Wrote 19 ISS casting hooks -> {iss_path} and registered in ysm.json")


def main():
    ap = argparse.ArgumentParser(description="Add 19 standard Iron's Spells (ISS) casting animations to a YSM pack.")
    ap.add_argument('pack_dir', help="Unpacked YSM directory")
    ap.add_argument('--draw-bone', default=None, help="Optional weapon bone to show during casting (e.g. CustomWeapon)")
    ap.add_argument('--hide-bone', default=None, help="Optional holstered bone to hide during casting (e.g. BackStaff)")
    args = ap.parse_args()
    add_iss_hooks(args.pack_dir, draw_bone=args.draw_bone, hide_bone=args.hide_bone)


if __name__ == '__main__':
    main()
