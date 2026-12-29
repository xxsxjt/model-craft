#!/usr/bin/env python3
"""Scaffold & Register Complete YSM (2.3 - 2.6.5) Animations, Controllers & i18n.

Non-destructively generates and registers ALL 12 official YSM animation modules,
controllers (including their referenced animations with zero dangling refs),
and i18n language packs into an unpacked YSM `spec: 2` pack directory without
overwriting existing user-authored animations.

Uses canonical YSM 2.6.5 manifest slot keys:
  - `irons_spell_books` -> animations/iss.animation.json
  - `immersive_melodies` -> animations/im.animation.json

Usage:
  python3 scripts/scaffold_animations.py <pack_dir> --all
  python3 scripts/scaffold_animations.py <pack_dir> --vanilla --iss --tlm --tac --parcool --i18n
"""

import argparse
import json
import os
import sys

VANILLA_MAIN_ANIMS = {
    "idle": {
        "loop": True,
        "animation_length": 3.0,
        "bones": {
            "UpperBody": {"rotation": ["math.sin(query.anim_time * 120) * 1.2", 0, 0]},
            "RightArm": {"rotation": [0, 0, "3 + math.sin(query.anim_time * 120) * 1.5"]},
            "LeftArm": {"rotation": [0, 0, "-3 - math.sin(query.anim_time * 120) * 1.5"]},
        },
    },
    "idle_alt_1": {
        "loop": False,
        "animation_length": 2.0,
        "bones": {
            "Head": {"rotation": {"0.0": [0, 0, 0], "0.6": [-4, 10, 6], "1.4": [-4, 10, 6], "2.0": [0, 0, 0]}},
        },
    },
    "idle_alt_2": {
        "loop": False,
        "animation_length": 2.2,
        "bones": {
            "Head": {"rotation": {"0.0": [0, 0, 0], "0.7": [4, -10, -5], "1.5": [4, -10, -5], "2.2": [0, 0, 0]}},
        },
    },
    "walk": {
        "loop": True,
        "animation_length": 1.0,
        "bones": {
            "RightLeg": {"rotation": ["math.sin(query.anim_time * 360) * 28", 0, 0]},
            "LeftLeg": {"rotation": ["-math.sin(query.anim_time * 360) * 28", 0, 0]},
            "RightArm": {"rotation": ["-math.sin(query.anim_time * 360) * 22", 0, 3]},
            "LeftArm": {"rotation": ["math.sin(query.anim_time * 360) * 22", 0, -3]},
        },
    },
    "run": {
        "loop": True,
        "animation_length": 0.7,
        "bones": {
            "UpperBody": {"rotation": [12, 0, 0]},
            "RightLeg": {"rotation": ["math.sin(query.anim_time * 514) * 46", 0, 0]},
            "LeftLeg": {"rotation": ["-math.sin(query.anim_time * 514) * 46", 0, 0]},
            "RightArm": {"rotation": ["-math.sin(query.anim_time * 514) * 42", 0, 6]},
            "LeftArm": {"rotation": ["math.sin(query.anim_time * 514) * 42", 0, -6]},
        },
    },
    "sneak": {
        "loop": True,
        "animation_length": 1.2,
        "bones": {
            "UpperBody": {"rotation": [22, 0, 0]},
            "RightLeg": {"rotation": ["math.sin(query.anim_time * 300) * 18", 0, 0]},
            "LeftLeg": {"rotation": ["-math.sin(query.anim_time * 300) * 18", 0, 0]},
        },
    },
    "swim": {"loop": True, "animation_length": 1.2, "bones": {"UpperBody": {"rotation": [75, 0, 0]}}},
    "fly": {"loop": True, "animation_length": 1.6, "bones": {"UpperBody": {"rotation": [10, 0, 0]}}},
    "elytra": {"loop": True, "animation_length": 1.6, "bones": {"UpperBody": {"rotation": [72, 0, 0]}}},
    "climb": {"loop": True, "animation_length": 0.8, "bones": {"RightArm": {"rotation": ["-90 + math.sin(query.anim_time * 450) * 25", 0, 0]}, "LeftArm": {"rotation": ["-90 - math.sin(query.anim_time * 450) * 25", 0, 0]}}},
    "sleep": {"loop": True, "animation_length": 2.0, "bones": {"Head": {"rotation": [6, 0, 0]}}},
    "sit": {"loop": True, "animation_length": 2.0, "bones": {"RightLeg": {"rotation": [-78, 0, 4]}, "LeftLeg": {"rotation": [-78, 0, -4]}}},
    "ride": {"loop": True, "animation_length": 2.0, "bones": {"RightLeg": {"rotation": [-70, 0, 14]}, "LeftLeg": {"rotation": [-70, 0, -14]}}},
    "boat": {"loop": True, "animation_length": 2.0, "bones": {"RightLeg": {"rotation": [-80, 0, 6]}, "LeftLeg": {"rotation": [-80, 0, -6]}}},
    "riptide": {"loop": True, "animation_length": 0.6, "bones": {"UpperBody": {"rotation": [0, "query.anim_time * 600", 0]}}},
    "parallel4": {
        "loop": True,
        "animation_length": 4.0,
        "bones": {
            "OuterSkirt": {"scale": "1 - v.roaming.hide_outer_skirt"},
            "OuterSkirt_Front": {"rotation": ["math.min(34, 14 * query.ground_speed + math.abs(math.sin(query.modified_distance_moved * 38.17)) * 18 * math.min(1, query.ground_speed) + 28 * query.is_riding + 10 * query.is_sneaking)", 0, 0]},
            "OuterSkirt_Back": {"rotation": ["-(16 * math.min(1.5, query.ground_speed) + math.abs(math.sin(query.modified_distance_moved * 38.17)) * 12 * math.min(1, query.ground_speed) + 18 * query.is_sneaking + 14 * query.is_riding + math.sin(query.anim_time * 120) * 2.5)", 0, 0]},
            "OuterSkirt_Left": {"rotation": [0, 0, "-(10 * math.min(1.5, query.ground_speed) + math.sin(query.modified_distance_moved * 38.17) * 10 * math.min(1, query.ground_speed) + 12 * query.is_riding)"]},
            "OuterSkirt_Right": {"rotation": [0, 0, "10 * math.min(1.5, query.ground_speed) - math.sin(query.modified_distance_moved * 38.17) * 10 * math.min(1, query.ground_speed) + 12 * query.is_riding"]},
            "HairOrnament": {"scale": "1 - v.roaming.hide_hairpin"},
            "LongBackHair": {"rotation": ["-(10 * math.min(1.5, query.ground_speed) + math.sin(query.anim_time * 90) * 2.5)", 0, 0]},
        },
    },
}

VANILLA_ARM_ANIMS = {
    "hold_mainhand": {"loop": True, "animation_length": 1.0, "bones": {"RightArm": {"rotation": [-18, 0, 0]}}},
    "hold_offhand": {"loop": True, "animation_length": 1.0, "bones": {"LeftArm": {"rotation": [-18, 0, 0]}}},
    "swing_hand": {
        "loop": False,
        "animation_length": 0.35,
        "bones": {"RightArm": {"rotation": {"0.0": [-20, 0, 0], "0.14": [-95, -24, 10], "0.35": [-15, 0, 0]}}},
    },
    "swing_offhand": {
        "loop": False,
        "animation_length": 0.35,
        "bones": {"LeftArm": {"rotation": {"0.0": [-20, 0, 0], "0.14": [-95, 24, -10], "0.35": [-15, 0, 0]}}},
    },
    "use_mainhand:eat": {"loop": True, "animation_length": 0.5, "bones": {"RightArm": {"rotation": ["-65 + math.sin(query.anim_time * 720) * 8", -24, 0]}}},
    "use_offhand:eat": {"loop": True, "animation_length": 0.5, "bones": {"LeftArm": {"rotation": ["-65 + math.sin(query.anim_time * 720) * 8", 24, 0]}}},
    "use_mainhand:drink": {"loop": True, "animation_length": 0.6, "bones": {"RightArm": {"rotation": [-78, -22, 0]}}},
    "use_offhand:drink": {"loop": True, "animation_length": 0.6, "bones": {"LeftArm": {"rotation": [-78, 22, 0]}}},
    "use_mainhand:shield": {"loop": "hold_on_last_frame", "animation_length": 0.25, "bones": {"RightArm": {"rotation": [-48, -32, 0]}}},
    "use_offhand:shield": {"loop": "hold_on_last_frame", "animation_length": 0.25, "bones": {"LeftArm": {"rotation": [-48, 32, 0]}}},
    "use_mainhand:block": {"loop": "hold_on_last_frame", "animation_length": 0.25, "bones": {"RightArm": {"rotation": [-52, -30, 0]}}},
    "use_offhand:block": {"loop": "hold_on_last_frame", "animation_length": 0.25, "bones": {"LeftArm": {"rotation": [-52, 30, 0]}}},
    "use_mainhand:bow": {"loop": "hold_on_last_frame", "animation_length": 0.5, "bones": {"RightArm": {"rotation": [-88, -10, 0]}, "LeftArm": {"rotation": [-86, 36, 0]}}},
    "use_offhand:bow": {"loop": "hold_on_last_frame", "animation_length": 0.5, "bones": {"LeftArm": {"rotation": [-88, 10, 0]}, "RightArm": {"rotation": [-86, -36, 0]}}},
    "use_mainhand:spear": {"loop": "hold_on_last_frame", "animation_length": 0.4, "bones": {"RightArm": {"rotation": [-145, -8, 10]}}},
    "use_offhand:spear": {"loop": "hold_on_last_frame", "animation_length": 0.4, "bones": {"LeftArm": {"rotation": [-145, 8, -10]}}},
}

LANCE_ANIMS = {
    "use_mainhand:lance": {
        "loop": "hold_on_last_frame",
        "animation_length": 0.4,
        "bones": {
            "RightArm": {"rotation": {"0.0": [-35, -10, 0], "0.4": [-82, -16, 4]}},
            "LeftArm": {"rotation": {"0.0": [-20, 10, 0], "0.4": [-45, 22, -6]}},
        },
    },
    "use_offhand:lance": {
        "loop": "hold_on_last_frame",
        "animation_length": 0.4,
        "bones": {
            "LeftArm": {"rotation": {"0.0": [-35, 10, 0], "0.4": [-82, 16, -4]}},
            "RightArm": {"rotation": {"0.0": [-20, -10, 0], "0.4": [-45, -22, 6]}},
        },
    },
}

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
    "chair$touhou_little_maid:class_chair": {"loop": True, "animation_length": 2.0, "bones": {"RightLeg": {"rotation": [-78, 0, 4]}, "LeftLeg": {"rotation": [-78, 0, -4]}}},
    "picnic": {"loop": True, "animation_length": 2.0, "bones": {"RightLeg": {"rotation": [-60, 15, 10]}, "LeftLeg": {"rotation": [-60, -15, -10]}}},
    "beg": {"loop": True, "animation_length": 1.2, "bones": {"RightArm": {"rotation": [-65, -15, 0]}, "LeftArm": {"rotation": [-65, 15, 0]}, "Head": {"rotation": [-8, 0, 0]}}},
    "game_lost": {"loop": True, "animation_length": 2.0, "bones": {"Head": {"rotation": [20, 0, 0]}, "RightArm": {"rotation": [-15, 0, 8]}, "LeftArm": {"rotation": [-15, 0, -8]}}},
    "game_win": {"loop": True, "animation_length": 1.2, "bones": {"RightArm": {"rotation": [-135, 0, 18]}, "LeftArm": {"rotation": [-135, 0, -18]}}},
    "broom": {"loop": True, "animation_length": 1.6, "bones": {"UpperBody": {"rotation": [12, 0, 0]}, "RightArm": {"rotation": [-40, -10, 0]}, "LeftArm": {"rotation": [-40, 10, 0]}}},
    "statue": {"loop": True, "animation_length": 1.0, "bones": {}},
    "garage_kit": {"loop": True, "animation_length": 1.0, "bones": {}},
}

TAC_ANIMATIONS = {
    f"{cls}:{act}": {
        "loop": act in ("hold", "aim", "run"),
        "animation_length": 0.6 if act in ("fire", "melee") else 1.2,
        "bones": {
            "RightArm": {"rotation": [-82 if act in ("aim", "fire") else -55, -12, 0]},
            "LeftArm": {"rotation": [-78 if cls != "pistol" else -60, 26, 0]},
        },
    }
    for cls in ("pistol", "rifle", "rpg")
    for act in ("hold", "aim", "fire", "reload", "draw", "run", "melee")
}

PARCOOL_ANIMATIONS = {
    name: {
        "loop": name in ("fast_run", "wall_run_left", "wall_run_right", "crawl", "cling_to_cliff", "hang_down", "horizontal_wall_run"),
        "animation_length": 0.8,
        "bones": {
            "UpperBody": {"rotation": [24 if "run" in name or "roll" in name or "crawl" in name else 10, 0, 0]},
            "RightArm": {"rotation": [-55, 0, 8]},
            "LeftArm": {"rotation": [-55, 0, -8]},
        },
    }
    for name in (
        "fast_run", "dodge_left", "dodge_right", "dodge_front", "dodge_back",
        "roll", "flipping", "cat_leap", "vault", "kong_vault", "speed_vault",
        "wall_run_left", "wall_run_right", "wall_slide", "cling_to_cliff",
        "climb_up", "crawl", "slide", "hang_down", "vertical_wall_run",
        "horizontal_wall_run", "wall_jump", "breakfall", "dive",
    )
}

CARRYON_ANIMATIONS = {
    "carry_idle": {"loop": True, "animation_length": 1.5, "bones": {"RightArm": {"rotation": [-52, -16, 0]}, "LeftArm": {"rotation": [-52, 16, 0]}}},
    "carry_walk": {"loop": True, "animation_length": 1.0, "bones": {"RightArm": {"rotation": [-52, -16, 0]}, "LeftArm": {"rotation": [-52, 16, 0]}, "RightLeg": {"rotation": ["math.sin(query.anim_time * 360) * 24", 0, 0]}, "LeftLeg": {"rotation": ["-math.sin(query.anim_time * 360) * 24", 0, 0]}}},
    "carry_block": {"loop": True, "animation_length": 1.5, "bones": {"RightArm": {"rotation": [-55, -18, 0]}, "LeftArm": {"rotation": [-55, 18, 0]}}},
    "carry_entity": {"loop": True, "animation_length": 1.5, "bones": {"RightArm": {"rotation": [-62, -14, 0]}, "LeftArm": {"rotation": [-62, 14, 0]}}},
}

SWEM_ANIMATIONS = {
    name: {
        "loop": True,
        "animation_length": 1.2,
        "bones": {
            "UpperBody": {"rotation": [12 if "gallop" in name or "jump" in name else 4, 0, 0]},
            "RightArm": {"rotation": [-42, -12, 0]},
            "LeftArm": {"rotation": [-42, 12, 0]},
            "RightLeg": {"rotation": [-55, 0, 16]},
            "LeftLeg": {"rotation": [-55, 0, -16]},
        },
    }
    for name in ("idle", "walk", "trot", "canter", "gallop", "jump", "rear", "swim", "pet")
}

IM_INSTRUMENTS = (
    "bagpipe", "didgeridoo", "flute", "lute", "piano",
    "triangle", "trumpet", "tiny_drum", "vielle", "ender_bass", "handpan",
)

IM_ANIMATIONS = {
    inst: {
        "loop": True,
        "animation_length": 1.2,
        "bones": {
            "RightArm": {"rotation": ["-55 + ctrl.im_current * 10", -16, 0]},
            "LeftArm": {"rotation": ["-55 - ctrl.im_current * 10", 16, 0]},
        },
    }
    for inst in IM_INSTRUMENTS
}

SLASHBLADE_BASE_ANIMS = {
    "idle": {"loop": True, "animation_length": 2.0, "bones": {"RightArm": {"rotation": [-18, -10, 6]}, "LeftArm": {"rotation": [-24, 18, -8]}}},
    "walk": {"loop": True, "animation_length": 1.0, "bones": {"RightArm": {"rotation": [-20, -10, 6]}, "LeftArm": {"rotation": [-26, 18, -8]}}},
    "run": {"loop": True, "animation_length": 0.7, "bones": {"UpperBody": {"rotation": [14, 0, 0]}, "RightArm": {"rotation": [28, -8, 12]}, "LeftArm": {"rotation": [-34, 20, -10]}}},
}


def load_json(path, default=None):
    if not os.path.exists(path):
        return default if default is not None else {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f, strict=False)


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def merge_anims(pack_dir, ysm, slot_key, default_rel, entries, label):
    anim_map = ysm.setdefault("files", {}).setdefault("player", {}).setdefault("animation", {})
    rel = anim_map.get(slot_key, default_rel)
    out_path = os.path.join(pack_dir, rel)
    data = load_json(out_path, {"format_version": "1.8.0", "animations": {}})
    anims = data.setdefault("animations", {})
    added = 0
    for k, v in entries.items():
        if k not in anims:
            anims[k] = v
            added += 1
    save_json(out_path, data)
    anim_map[slot_key] = rel
    print(f"[{label}] +{added} -> {rel} (slot={slot_key}, total={len(anims)})")


def add_iss(pack_dir, ysm, draw_bone=None, hide_bone=None):
    entries = {}
    for name in ISS_CAST_HOOKS:
        is_two_hand = any(w in name for w in ("two_handed", "overhead", "channel", "summon", "beam"))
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
        entries[name] = {
            "loop": any(w in name for w in ("continuous", "channel_loop", "charging", "beam")),
            "animation_length": 1.2 if any(w in name for w in ("long", "continuous", "channel")) else 0.7,
            "bones": bones,
        }
    merge_anims(pack_dir, ysm, "irons_spell_books", "animations/iss.animation.json", entries, "ISS")


def add_combat_controller(pack_dir, ysm):
    # Guarantee animations referenced by controller exist (zero dangling references!)
    merge_anims(
        pack_dir, ysm, "main", "animations/main.animation.json",
        {k: VANILLA_MAIN_ANIMS[k] for k in ("idle_alt_1", "idle_alt_2")},
        "CTRL-DEPS(main)",
    )
    merge_anims(
        pack_dir, ysm, "arm", "animations/arm.animation.json",
        {k: VANILLA_ARM_ANIMS[k] for k in ("swing_hand", "swing_offhand")},
        "CTRL-DEPS(arm)",
    )
    ctrl_rel = "controller/combat_and_idle.json"
    out_path = os.path.join(pack_dir, ctrl_rel)
    if not os.path.exists(out_path):
        tpl = os.path.join(os.path.dirname(__file__), "..", "assets", "controller_combat_template.json")
        ctrl_data = load_json(tpl, {"format_version": "1.10.0", "animation_controllers": {}})
        save_json(out_path, ctrl_data)
        print(f"[CONTROLLER] Created {ctrl_rel}")
    else:
        print(f"[CONTROLLER] Preserved existing {ctrl_rel}")
    ctrls = ysm.setdefault("files", {}).setdefault("player", {}).setdefault("animation_controllers", [])
    if ctrl_rel not in ctrls:
        ctrls.append(ctrl_rel)


def add_i18n(pack_dir, ysm):
    lang_dir = ysm.get("files", {}).get("language_path", "lang")
    ysm.setdefault("files", {})["language_path"] = lang_dir
    meta = ysm.get("metadata", {})
    base_keys = {
        "metadata.name": meta.get("name", "Character"),
        "metadata.tips": meta.get("tips", ""),
    }
    for idx, author in enumerate(meta.get("authors", [])):
        if isinstance(author, dict):
            base_keys[f"metadata.authors.{idx}.name"] = author.get("name", "")
            if author.get("role"):
                base_keys[f"metadata.authors.{idx}.role"] = author.get("role", "")
            if author.get("comment"):
                base_keys[f"metadata.authors.{idx}.comment"] = author.get("comment", "")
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
    ap = argparse.ArgumentParser(description="Scaffold & register complete YSM (2.3 - 2.6.5) animations, controllers, and i18n.")
    ap.add_argument("pack_dir", help="Unpacked YSM model directory containing ysm.json")
    ap.add_argument("--vanilla", action="store_true", help="Add core vanilla main & arm animations")
    ap.add_argument("--iss", action="store_true", help="Add 19 Iron's Spells hooks (slot: irons_spell_books)")
    ap.add_argument("--tlm", action="store_true", help="Add Touhou Little Maid animations (slot: tlm)")
    ap.add_argument("--fp-arm", action="store_true", help="Add first-person arm parallel file (slot: fp_arm)")
    ap.add_argument("--lance", action="store_true", help="Add YSM 2.6.5+ lance animations to arm")
    ap.add_argument("--tac", action="store_true", help="Add TaCZ pistol/rifle/rpg animations (slot: tac)")
    ap.add_argument("--parcool", action="store_true", help="Add ParCool parkour animations (slot: parcool)")
    ap.add_argument("--carryon", action="store_true", help="Add Carry On lifting animations (slot: carryon)")
    ap.add_argument("--swem", action="store_true", help="Add SWEM equestrian animations (slot: swem)")
    ap.add_argument("--im", action="store_true", help="Add Immersive Melodies 11 instruments (slot: immersive_melodies)")
    ap.add_argument("--slashblade", action="store_true", help="Add SlashBlade base animations (slot: slashblade)")
    ap.add_argument("--combat-controller", action="store_true", help="Add random idle + Better Combat controller & required anims")
    ap.add_argument("--i18n", action="store_true", help="Generate YSM 2.5+ lang/zh_cn.json & en_us.json")
    ap.add_argument("--all", action="store_true", help="Enable all 13 scaffold modules above")
    ap.add_argument("--draw-bone", default=None, help="Weapon bone to scale=1 during ISS casts")
    ap.add_argument("--hide-bone", default=None, help="Holstered weapon bone to scale=0 during ISS casts")
    args = ap.parse_args()

    ysm_path = os.path.join(args.pack_dir, "ysm.json")
    if not os.path.exists(ysm_path):
        print(f"[ERROR] ysm.json not found in {args.pack_dir}", file=sys.stderr)
        sys.exit(1)

    flags = [
        args.vanilla, args.iss, args.tlm, args.fp_arm, args.lance,
        args.tac, args.parcool, args.carryon, args.swem, args.im,
        args.slashblade, args.combat_controller, args.i18n, args.all,
    ]
    if not any(flags):
        ap.print_help()
        sys.exit(1)

    ysm = load_json(ysm_path)
    if args.all or args.vanilla:
        merge_anims(args.pack_dir, ysm, "main", "animations/main.animation.json", VANILLA_MAIN_ANIMS, "VANILLA-MAIN")
        merge_anims(args.pack_dir, ysm, "arm", "animations/arm.animation.json", VANILLA_ARM_ANIMS, "VANILLA-ARM")
    if args.all or args.lance:
        merge_anims(args.pack_dir, ysm, "arm", "animations/arm.animation.json", LANCE_ANIMS, "LANCE")
    if args.all or args.iss:
        add_iss(args.pack_dir, ysm, draw_bone=args.draw_bone, hide_bone=args.hide_bone)
    if args.all or args.tlm:
        merge_anims(args.pack_dir, ysm, "tlm", "animations/tlm.animation.json", TLM_ANIMATIONS, "TLM")
    if args.all or args.fp_arm:
        merge_anims(args.pack_dir, ysm, "fp_arm", "animations/fp.arm.animation.json", {"parallel0": {"loop": True, "animation_length": 2.0, "bones": {}}}, "FP_ARM")
    if args.all or args.tac:
        merge_anims(args.pack_dir, ysm, "tac", "animations/tac.animation.json", TAC_ANIMATIONS, "TACZ")
    if args.all or args.parcool:
        merge_anims(args.pack_dir, ysm, "parcool", "animations/parcool.animation.json", PARCOOL_ANIMATIONS, "PARCOOL")
    if args.all or args.carryon:
        merge_anims(args.pack_dir, ysm, "carryon", "animations/carryon.animation.json", CARRYON_ANIMATIONS, "CARRYON")
    if args.all or args.swem:
        merge_anims(args.pack_dir, ysm, "swem", "animations/swem.animation.json", SWEM_ANIMATIONS, "SWEM")
    if args.all or args.im:
        merge_anims(args.pack_dir, ysm, "immersive_melodies", "animations/im.animation.json", IM_ANIMATIONS, "IM")
    if args.all or args.slashblade:
        merge_anims(args.pack_dir, ysm, "slashblade", "animations/slashblade.animation.json", SLASHBLADE_BASE_ANIMS, "SLASHBLADE")
    if args.all or args.combat_controller:
        add_combat_controller(args.pack_dir, ysm)
    if args.all or args.i18n:
        add_i18n(args.pack_dir, ysm)

    save_json(ysm_path, ysm)
    print(f"[DONE] Updated {ysm_path}")


if __name__ == "__main__":
    main()
