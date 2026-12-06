#!/usr/bin/env python3
"""Scaffold & Register Modern YSM (2.3 - 2.6.5) Animations, Controllers & i18n.

Non-destructively generates and registers standard YSM animation files, controllers,
and i18n language packs into an unpacked YSM `spec: 2` pack directory without
overwriting existing user-authored animations.

Supported modules:
  --iss                19 Iron's Spells 'n Spellbooks casting hooks (iss.animation.json)
  --tlm                12 Touhou Little Maid interaction poses (tlm.animation.json)
  --fp-arm             First-person arm parallel animation file (fp.arm.animation.json)
  --lance              YSM 2.6.5+ lance hold/use entries in arm.animation.json
  --combat-controller  YSM 2.5+/2.6+ random idle & Better Combat controller
  --i18n               YSM 2.5+ lang/zh_cn.json & lang/en_us.json from ysm.json metadata
  --all                Enable all modules above

Usage:
  python3 scripts/scaffold_animations.py <pack_dir> --iss --tlm --fp-arm --lance --i18n
  python3 scripts/scaffold_animations.py <pack_dir> --all --draw-bone CustomWeapon --hide-bone BackStaff
"""

import argparse
import json
import os
import sys

ISS_CAST_HOOKS = [
    "cast_instant", "cast_continuous", "cast_long", "cast_charging", "cast_finish",
    "cast_two_handed_instant", "cast_two_handed_continuous", "cast_two_handed_long",
    "cast_overhead_instant", "cast_overhead_continuous", "cast_overhead_long",
    "cast_channel_loop", "cast_channel_start", "cast_channel_end",
    "cast_summon", "cast_beam", "cast_teleport", "cast_shield", "cast_projectile",
]

TLM_ANIMATIONS = {
    "gomoku": {"loop": True, "animation_length": 2.0, "bones": {"RightArm": {"rotation": [-35, -10, 0]}, "LeftArm": {"rotation": [-35, 10, 0]}}},
    "bookshelf": {"loop": True, "animation_length": 2.0, "bones": {"RightArm": {"rotation": [-45, -15, 0]}, "LeftArm": {"rotation": [-45, 15, 0]}, "Head": {"rotation": [12, 0, 0]}}},
    "computer": {"loop": True, "animation_length": 1.6, "bones": {"RightArm": {"rotation": [-55, -8, 0]}, "LeftArm": {"rotation": [-55, 8, 0]}}},
    "keyboard": {"loop": True, "animation_length": 1.6, "bones": {"RightArm": {"rotation": [-50, -5, 0]}, "LeftArm": {"rotation": [-50, 5, 0]}}},
    "chair": {"loop": True, "animation_length": 2.0, "bones": {"RightLeg": {"rotation": [-75, 0, 5]}, "LeftLeg": {"rotation": [-75, 0, -5]}}},
    "picnic": {"loop": True, "animation_length": 2.0, "bones": {"RightLeg": {"rotation": [-60, 15, 10]}, "LeftLeg": {"rotation": [-60, -15, -10]}}},
    "beg": {"loop": True, "animation_length": 1.2, "bones": {"RightArm": {"rotation": [-65, -15, 0]}, "LeftArm": {"rotation": [-65, 15, 0]}, "Head": {"rotation": [-8, 0, 0]}}},
    "game_lost": {"loop": True, "animation_length": 2.0, "bones": {"Head": {"rotation": [20, 0, 0]}, "RightArm": {"rotation": [-15, 0, 8]}, "LeftArm": {"rotation": [-15, 0, -8]}}},
    "game_win": {"loop": True, "animation_length": 1.2, "bones": {"RightArm": {"rotation": [-135, 0, 18]}, "LeftArm": {"rotation": [-135, 0, -18]}}},
    "broom": {"loop": True, "animation_length": 1.6, "bones": {"UpperBody": {"rotation": [12, 0, 0]}, "RightArm": {"rotation": [-40, -10, 0]}, "LeftArm": {"rotation": [-40, 10, 0]}}},
    "statue": {"loop": True, "animation_length": 1.0, "bones": {}},
    "garage_kit": {"loop": True, "animation_length": 1.0, "bones": {}},
}


def load_json(path, default=None):
    if not os.path.exists(path):
        return default if default is not None else {}
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f, strict=False)


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_iss(pack_dir, ysm, draw_bone=None, hide_bone=None):
    anim_map = ysm.setdefault('files', {}).setdefault('player', {}).setdefault('animation', {})
    rel = anim_map.get('iss', 'animations/iss.animation.json')
    out_path = os.path.join(pack_dir, rel)
    data = load_json(out_path, {"format_version": "1.8.0", "animations": {}})
    anims = data.setdefault("animations", {})

    added = 0
    for name in ISS_CAST_HOOKS:
        if name in anims:
            continue
        is_two_hand = "two_handed" in name or "overhead" in name or "channel" in name or "summon" in name or "beam" in name
        is_overhead = "overhead" in name or "summon" in name
        bones = {
            "RightArm": {"rotation": [-135, -10, 12] if is_overhead else [-72, -18, 6]},
            "LeftArm": {"rotation": ([-135, 10, -12] if is_overhead else [-68, 18, -6]) if is_two_hand else [-24, 10, -10]},
            "UpperBody": {"rotation": [-6 if is_overhead else 4, 0, 0]},
        }
        if draw_bone:
            bones[draw_bone] = {"scale": 1}
        if hide_bone:
            bones[hide_bone] = {"scale": 0}
        anims[name] = {
            "loop": "continuous" in name or "channel_loop" in name or "charging" in name or "beam" in name,
            "animation_length": 1.2 if ("long" in name or "continuous" in name or "channel" in name) else 0.7,
            "bones": bones,
        }
        added += 1

    save_json(out_path, data)
    anim_map['iss'] = rel
    print(f"[ISS] +{added} hooks -> {rel} (total {len(anims)})")


def add_tlm(pack_dir, ysm):
    anim_map = ysm.setdefault('files', {}).setdefault('player', {}).setdefault('animation', {})
    rel = anim_map.get('tlm', 'animations/tlm.animation.json')
    out_path = os.path.join(pack_dir, rel)
    data = load_json(out_path, {"format_version": "1.8.0", "animations": {}})
    anims = data.setdefault("animations", {})

    added = 0
    for name, body in TLM_ANIMATIONS.items():
        if name not in anims:
            anims[name] = body
            added += 1

    save_json(out_path, data)
    anim_map['tlm'] = rel
    print(f"[TLM] +{added} maid animations -> {rel} (total {len(anims)})")


def add_fp_arm(pack_dir, ysm):
    anim_map = ysm.setdefault('files', {}).setdefault('player', {}).setdefault('animation', {})
    rel = anim_map.get('fp_arm', 'animations/fp.arm.animation.json')
    out_path = os.path.join(pack_dir, rel)
    data = load_json(out_path, {"format_version": "1.8.0", "animations": {}})
    anims = data.setdefault("animations", {})

    added = 0
    if "parallel0" not in anims:
        anims["parallel0"] = {
            "loop": True,
            "animation_length": 2.0,
            "bones": {}
        }
        added += 1

    save_json(out_path, data)
    anim_map['fp_arm'] = rel
    print(f"[FP_ARM] +{added} first-person parallel entries -> {rel}")


def add_lance(pack_dir, ysm):
    anim_map = ysm.setdefault('files', {}).setdefault('player', {}).setdefault('animation', {})
    rel = anim_map.get('arm', 'animations/arm.animation.json')
    out_path = os.path.join(pack_dir, rel)
    data = load_json(out_path, {"format_version": "1.8.0", "animations": {}})
    anims = data.setdefault("animations", {})

    entries = {
        "use_mainhand:lance": {
            "loop": "hold_on_last_frame",
            "animation_length": 0.4,
            "bones": {
                "RightArm": {"rotation": {"0.0": [-35, -10, 0], "0.4": [-82, -16, 4]}},
                "LeftArm": {"rotation": {"0.0": [-20, 10, 0], "0.4": [-45, 22, -6]}}
            }
        },
        "use_offhand:lance": {
            "loop": "hold_on_last_frame",
            "animation_length": 0.4,
            "bones": {
                "LeftArm": {"rotation": {"0.0": [-35, 10, 0], "0.4": [-82, 16, -4]}},
                "RightArm": {"rotation": {"0.0": [-20, -10, 0], "0.4": [-45, -22, 6]}}
            }
        },
    }
    added = 0
    for k, v in entries.items():
        if k not in anims:
            anims[k] = v
            added += 1

    save_json(out_path, data)
    anim_map['arm'] = rel
    print(f"[LANCE] +{added} YSM 2.6.5+ lance animations -> {rel}")


def add_combat_controller(pack_dir, ysm):
    ctrl_rel = "controller/combat_and_idle.json"
    out_path = os.path.join(pack_dir, ctrl_rel)
    if not os.path.exists(out_path):
        template_path = os.path.join(os.path.dirname(__file__), "..", "assets", "controller_combat_template.json")
        if os.path.exists(template_path):
            ctrl_data = load_json(template_path)
        else:
            ctrl_data = {"format_version": "1.10.0", "animation_controllers": {}}
        save_json(out_path, ctrl_data)
        print(f"[CONTROLLER] Created {ctrl_rel}")
    else:
        print(f"[CONTROLLER] Already exists: {ctrl_rel} (preserved)")

    ctrls = ysm.setdefault('files', {}).setdefault('player', {}).setdefault('animation_controllers', [])
    if ctrl_rel not in ctrls:
        ctrls.append(ctrl_rel)


def add_i18n(pack_dir, ysm):
    lang_dir = ysm.get('files', {}).get('language_path', 'lang')
    ysm.setdefault('files', {})['language_path'] = lang_dir

    meta = ysm.get('metadata', {})
    base_keys = {
        "metadata.name": meta.get('name', 'Character'),
        "metadata.tips": meta.get('tips', ''),
    }
    for idx, author in enumerate(meta.get('authors', [])):
        if isinstance(author, dict):
            base_keys[f"metadata.authors.{idx}.name"] = author.get('name', '')
            if author.get('role'):
                base_keys[f"metadata.authors.{idx}.role"] = author.get('role', '')
            if author.get('comment'):
                base_keys[f"metadata.authors.{idx}.comment"] = author.get('comment', '')

    for code in ("zh_cn", "en_us"):
        lp = os.path.join(pack_dir, lang_dir, f"{code}.json")
        existing = load_json(lp, {})
        added = 0
        for k, v in base_keys.items():
            if k not in existing:
                existing[k] = v
                added += 1
        save_json(lp, existing)
        print(f"[I18N] +{added} keys -> {lang_dir}/{code}.json")


def main():
    ap = argparse.ArgumentParser(description="Scaffold & register modern YSM (2.3 - 2.6.5) animations, controllers, and i18n.")
    ap.add_argument('pack_dir', help="Unpacked YSM model directory containing ysm.json")
    ap.add_argument('--iss', action='store_true', help="Add 19 Iron's Spells casting hooks")
    ap.add_argument('--tlm', action='store_true', help="Add 12 Touhou Little Maid interaction animations")
    ap.add_argument('--fp-arm', action='store_true', help="Add first-person arm parallel animation file")
    ap.add_argument('--lance', action='store_true', help="Add YSM 2.6.5+ lance use animations to arm.animation.json")
    ap.add_argument('--combat-controller', action='store_true', help="Add random idle + Better Combat animation controller")
    ap.add_argument('--i18n', action='store_true', help="Generate YSM 2.5+ lang/zh_cn.json & en_us.json")
    ap.add_argument('--all', action='store_true', help="Enable all scaffold modules")
    ap.add_argument('--draw-bone', default=None, help="Weapon bone to scale=1 during ISS casts")
    ap.add_argument('--hide-bone', default=None, help="Holstered weapon bone to scale=0 during ISS casts")
    args = ap.parse_args()

    ysm_path = os.path.join(args.pack_dir, 'ysm.json')
    if not os.path.exists(ysm_path):
        print(f"[ERROR] ysm.json not found in {args.pack_dir}", file=sys.stderr)
        sys.exit(1)

    if not any([args.iss, args.tlm, args.fp_arm, args.lance, args.combat_controller, args.i18n, args.all]):
        ap.print_help()
        sys.exit(1)

    ysm = load_json(ysm_path)
    if args.all or args.iss:
        add_iss(args.pack_dir, ysm, draw_bone=args.draw_bone, hide_bone=args.hide_bone)
    if args.all or args.tlm:
        add_tlm(args.pack_dir, ysm)
    if args.all or args.fp_arm:
        add_fp_arm(args.pack_dir, ysm)
    if args.all or args.lance:
        add_lance(args.pack_dir, ysm)
    if args.all or args.combat_controller:
        add_combat_controller(args.pack_dir, ysm)
    if args.all or args.i18n:
        add_i18n(args.pack_dir, ysm)

    save_json(ysm_path, ysm)
    print(f"[DONE] Updated {ysm_path}")


if __name__ == '__main__':
    main()
