---
name: ysm-model-craft
description: "End-to-end engineering toolkit and workflow for creating, modifying, rigging, animating, auditing, and packaging Minecraft Yes Steve Model (YSM 2.3 - 2.6.5 | MC 1.20.1 / 1.21.1 / 26.1.2) anime character models and Blockbench pixel textures. Use whenever the user asks to build a new YSM character from turnaround art, refine or optimize an existing YSM zip/model, upgrade a pack to YSM 2.5/2.6 features (projectiles, vehicles, i18n, fp_arm, lance, Better Combat, Immersive Melodies, Touhou Little Maid, SlashBlade, TaCZ, ParCool, Carry On), fix in-game YSM rendering or lighting glitches (single-side black shadows, clipping, invisible weapons, reversed blades, orphan bones), add modular wheel toggles, implement SwordItem weapon replacement, or add Iron's Spells (ISS) casting animations."
license: GNU AGPLv3 (see LICENSE)
---
# YSM Model Craft

A complete, script-backed workflow for building, upgrading, auditing, and packaging Minecraft **Yes Steve Model (YSM 2.3 – 2.6.5)** character models across **Minecraft 1.20.1, 1.21.1, and 26.1.2 (Forge / Fabric / NeoForge)** without visual regressions or in-game rendering bugs.

> All script, template, and reference paths below are relative to this skill's directory.

## Quick Decision Table

| Task | Entrypoint |
| --- | --- |
| Audit or auto-fix a YSM `.zip` or folder (incl. YSM 2.5/2.6 checks) | `python3 scripts/audit_ysm.py <path> [--fix]` |
| Render exact Bedrock `0/90/180 deg` 3-view + audit crops | `python3 scripts/render_3view.py <main.json> <tex.png> <out.png> --audit-crops <dir>` |
| Scaffold multi-mod animations, controllers & i18n (`--iss`, `--tlm`, `--fp-arm`, `--lance`, `--combat-controller`, `--i18n`) | `python3 scripts/scaffold_animations.py <pack_dir> [flags]` |
| Add 19 standard Iron's Spells (ISS) casting hooks only | `python3 scripts/add_iss_hooks.py <pack_dir> [--draw-bone CustomWeapon] [--hide-bone BackStaff]` |
| Validate and safely pack without overwriting old versions | `python3 scripts/pack_ysm.py <pack_dir> <out_zip> [--auto-fix]` |

## When to Use

- Building a new YSM character from reference turnaround sheets (MC `1.20.1`, `1.21.1`, or `26.1.2`)
- Incrementally refining, upgrading to YSM `2.5` / `2.6.5`, or debugging an existing YSM `.zip` package
- Adding modular wheel switches (`extra_animation_buttons` + `v.roaming.*`, up to 64 persistent vars in 2.4+/2.5+)
- Adding action & mod animation support: `SwordItem` weapon replacement, first-person `fp_arm`, `lance` (2.6.5+), Iron's Spells (ISS), Better Combat, SlashBlade, TaCZ, Touhou Little Maid (`tlm`), Immersive Melodies (`im`), ParCool, Carry On, SWEM, custom animation controllers, projectile/vehicle model replacements, and `lang/` i18n
- Diagnosing in-game YSM lighting, performance, or geometry defects (single-side black shadows, invisible swords, blade direction, SlashBlade locator fallback, semi-alpha FPS drops, orphan bones)

## Core Workflow

### Step 1: Audit and Lock Protected Parts

Before changing any geometry or texture:

1. Run `python3 scripts/audit_ysm.py <pack_dir_or_zip>` to inspect `spec` version, bone count, `ysmGlow` count, texture dimensions, quadrant pixel occupancy, texel density, semi-transparency ratio, `mirror` + Per-Face UV hazards, mod locator completeness, and `SwordItem` traps.
2. When building from turnaround art, inspect the reference in upper/middle/lower crops and follow **Front View priority** whenever Front, Side, and Back turnarounds conflict. Read `references/blockbench-pixel-art.md`.
3. When editing an existing model, define a **Protected List** (already-good face, hair, embroidery, tailored silhouettes) and treat those bones and UV regions as read-only. Never overwrite prior `.zip` archives.

### Step 2: Construct or Surgically Refine Geometry and Textures

1. **Preserve inner layers under toggleable clothing**: Any removable layer (hat, veil, coat tails, cape, outer wings) must live in dedicated bone(s) with complete inner clothing underneath so toggling it off never leaves hollow gaps.
2. **Match unified pixel grain & keep cutouts crisp**: Paint new garment or weapon textures at the same texel density as the character's existing body/front coat. Prefer crisp `alpha = 0` or `255` cutouts (YSM 2.6.5 optimizes opaque models; large semi-transparent areas reduce FPS).
3. **Soften multi-stage cloth drape**: For long capes, coats, and butterfly skirts, use decreasing outward angles (`-20 deg -> -6 deg`) with recomputed hinge pivots and `0.2u` overlap rather than stiff straight ramps.
4. **Mirror asymmetric thin panes**: Flip `north` UV horizontally against `south` (`uv: [u0 + uw, v0], uv_size: [-uw, vh]`) to prevent X-crossing double vision.

### Step 3: Wire Modular YSM Features & Action/Mod Support

Read `references/ysm-architecture.md` and `references/animations-and-mods.md`, and use templates under `assets/`:

1. **Modern `spec: 2` manifest & i18n**: Reference `assets/ysm_spec2_template.json` for YSM 2.5/2.6 fields (`gui_no_lighting`, `all_cutout`, `merge_multiline_expr`, `projectiles`, `vehicles`, `language_path`). Generate `lang/zh_cn.json` & `lang/en_us.json` via `scripts/scaffold_animations.py <pack_dir> --i18n`.
2. **Modular wheel switches**: Adapt `assets/wheel_buttons_template.json` in `ysm.json` (`extra_animation_buttons` with `v.roaming.*`) and drive bone scale via `"scale": "1 - v.roaming.<var>"` inside `parallel4`.
3. **`SwordItem` dual-state weapons & `lance` (2.6.5+)**:
   - With a custom weapon (staff or katana): support both independent idle display (back-mounted or waist scabbard, toggleable via wheel) and automatic draw/replacement into a hand-mounted custom weapon bone on `SwordItem`, plus a radio toggle to revert to vanilla weapons. For curved blades inside rotated hand-weapon bones, orient via a child pivot bone (`rotation: [0, -90, 0]`) so the convex cutting edge faces forward and the tip sweeps upward.
   - Without a custom weapon: keep `RightHandLocator` visible by default (`scale: 1`).
4. **Expanded action & mod animations**: Run `python3 scripts/scaffold_animations.py <pack_dir>` with any combination of `--iss`, `--tlm`, `--fp-arm`, `--lance`, `--combat-controller`, and `--i18n`. For SlashBlade 2.3+, ensure all 4 required locators (`BladeLocator`, `SheathLocator`, `LeftWaistLocator`, `RightWaistLocator`) exist in `models/main.json`. Do not add unrequested magic circles or particle effects unless asked.

### Step 4: Validate, Render Standalone 3-View, and Visually Self-Audit

1. Run `python3 scripts/pack_ysm.py <pack_dir> <new_version.zip> --auto-fix`. This enforces `orphans == 0` and strips `"mirror": true` from every Per-Face UV cube before creating a non-overwriting `.zip`.
2. Render a standalone `0/90/180 deg` preview and close-up crops:

```bash
python3 scripts/render_3view.py <pack_dir>/models/main.json <pack_dir>/textures/tex.png <out_3view.png> --title "<Character>" --audit-crops /tmp/audit_crops
```

3. Visually inspect the 3-view and `audit_upper.png` / `audit_lower.png` before delivering. Deliver preview images **individually** at true 1:1 aspect ratio (never stitch tall multi-row strips or squash reference art). If an edit looks worse than the prior version, roll it back immediately.

## Critical Gotchas

Read `references/troubleshooting.md` for full diagnostics. The top in-game blockers are:

- **Single-side black shadow in Minecraft**: Leaving `"mirror": true` on cubes converted from Box UV to Per-Face UV inverts face lighting normals in GeckoLib/YSM. Always run `scripts/audit_ysm.py --fix` before packing.
- **Invisible held swords**: Removing a base rig's built-in weapon geometry without updating `arm.animation.json` can leave `RightHandLocator` scaled to `0` by default.
- **YSM 2.5+ particle/sound restriction**: `ysm.particle` and `ysm.play_sound` only fire inside animation command keyframes, controller `on_entry`/`on_exit`, custom GUI, or execute commands.
- **SlashBlade 4-locator rule**: Missing any one of `BladeLocator`, `SheathLocator`, `LeftWaistLocator`, or `RightWaistLocator` forces fallback to legacy flat swing.
- **Third-party model asset policy**: When studying external YSM packages, extract mechanisms only (bone naming, Molang formulas, controller patterns) and never reuse any third-party geometry, textures, or animations.
