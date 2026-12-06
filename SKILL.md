---
name: ysm-model-craft
description: "End-to-end engineering toolkit and workflow for creating, modifying, rigging, animating, auditing, and packaging Minecraft Yes Steve Model (YSM 2.3 - 2.6.5 | MC 1.20.1 / 1.21.1 / 26.1.2) anime character models and Blockbench pixel textures. Includes a clean-room AGPLv3 anime base-rig generator, 12-module animation scaffolder (canonical YSM 2.6.5 slots), dangling-controller & mirror-shadow auditor, orthographic 3-view renderer, and non-overwriting packager."
license: GNU AGPLv3 (see LICENSE)
---
# YSM Model Craft

A complete, script-backed workflow for building, upgrading, auditing, and packaging Minecraft **Yes Steve Model (YSM 2.3 – 2.6.5)** character models across **Minecraft 1.20.1, 1.21.1, and 26.1.2 (Forge / Fabric / NeoForge)** without visual regressions or in-game rendering bugs.

> All script, template, and reference paths below are relative to this skill's directory.

## Quick Decision Table

| Task | Entrypoint |
| --- | --- |
| **Start a brand-new anime YSM character** (clean-room AGPLv3 base rig + all locators + 256×256 texture) | `python3 scripts/generate_base_rig.py <out_dir> --name "<Name>" --hair-color "#hex" --outfit-primary "#hex" --with-all-animations` |
| **Scaffold all 12 official YSM 2.6.5 animation modules, controllers & i18n** (zero dangling controller refs) | `python3 scripts/scaffold_animations.py <pack_dir> --all` |
| **Audit or auto-fix a YSM `.zip` or folder** (orphans, `mirror: true` black shadows, dangling controller refs, 2.6.5 slot keys, geometry complexity) | `python3 scripts/audit_ysm.py <path> [--fix]` |
| **Render exact Bedrock `0/90/180 deg` 3-view + audit crops** | `python3 scripts/render_3view.py <main.json> <tex.png> <out.png> --audit-crops <dir>` |
| **Validate and safely pack without overwriting old versions** | `python3 scripts/pack_ysm.py <pack_dir> <out_zip> [--auto-fix]` |

## Core Workflow

### Step 1: Start from Clean-Room Anime Base Rig OR Audit Existing Pack

- **New character from text or turnaround art**: Run `python3 scripts/generate_base_rig.py <out_dir> --with-all-animations` first instead of hand-coding a boxy Steve skeleton from scratch. It immediately generates an anime-proportioned rig (slim waist, 2-stage angled A-line skirt with inner shorts, layered bangs framing eyes cleanly, cascading back hair, all YSM 2.3–2.6.5 locators including all 4 SlashBlade locators + `BackpackLocator` + `PistolLocator`/`RifleLocator`, and 135 animations across all 12 official slots).
- **Existing model edit**: Run `python3 scripts/audit_ysm.py <pack_dir_or_zip>`, define a **Protected List** of already-good bones/UV regions as read-only, and never overwrite prior `.zip` archives.

### Step 2: Surgically Customize Geometry & Pixel Textures

1. Follow **Front View priority** whenever turnaround views conflict (`references/blockbench-pixel-art.md`).
2. Keep inner layers complete under any toggleable outer layer (`OuterSkirt`, `HairOrnament`, hats, capes).
3. Paint silky **vertical-only** hair shading on repeating strand tiles (never horizontal highlight stripes) and keep cutouts crisp (`alpha = 0` or `255`) for YSM 2.6.5 opaque rendering speed.
4. Use child `ysmGlow*` bones parented under animated hair/accessory bones if adding self-luminous accents so parent animations stay intact.

### Step 3: Wire YSM 2.3 – 2.6.5 Features & Mod Integrations

Read `references/ysm-architecture.md` and `references/animations-and-mods.md`:

- **Canonical YSM 2.6.5 slot keys**: Use `irons_spell_books` (not `iss`) and `immersive_melodies` (not `im`) in `ysm.json -> files.player.animation`.
- **Full 12-module scaffolding**: `scripts/scaffold_animations.py --all` populates `main`, `arm` (incl. 2.6.5 `lance`), `fp_arm`, `irons_spell_books`, `tlm`, `tac`, `parcool`, `carryon`, `swem`, `immersive_melodies`, `slashblade`, `controller/combat_and_idle.json` (plus its referenced `idle_alt_1`/`idle_alt_2`/`swing_hand` animations), and `lang/zh_cn.json` + `lang/en_us.json`.

### Step 4: Validate, Render Standalone 3-View & Visually Self-Audit

1. Run `python3 scripts/pack_ysm.py <pack_dir> <new_version.zip> --auto-fix`.
2. Render standalone `0/90/180 deg` 3-view + upper/lower crops via `scripts/render_3view.py` and visually inspect before delivering.

## Critical Gotchas

- **Single-side black shadow in Minecraft**: Leaving `"mirror": true` on Per-Face UV cubes inverts face lighting normals. Always run `scripts/audit_ysm.py --fix`.
- **Dangling controller references**: Every animation name listed in `animation_controllers` must exist in an animation JSON (`audit_ysm.py` enforces this as an error).
- **Third-party model asset policy**: Never reuse any third-party geometry, textures, or animations. See `NOTICE.md`.
