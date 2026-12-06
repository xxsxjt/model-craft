---
name: ysm-model-craft
description: "End-to-end engineering toolkit and workflow for creating, modifying, rigging, animating, auditing, and packaging Minecraft Yes Steve Model (YSM 1.20.1) anime character models and Blockbench pixel textures. Use whenever the user asks to build a new YSM character from turnaround art, refine or optimize an existing YSM zip/model, fix in-game YSM rendering or lighting glitches (single-side black shadows from Per-Face UV mirror flags, clipping, invisible SwordItem weapons, reversed blades, or orphan bones), add modular wheel toggles (hats, coats, capes, back ornaments, weapons), implement SwordItem weapon replacement, or add Iron's Spells (ISS) casting animations."
license: GNU AGPLv3 (see LICENSE)
---
# YSM Model Craft

A complete, script-backed workflow for building, modifying, auditing, and packaging Minecraft **Yes Steve Model (YSM 1.20.1)** anime character models without visual regressions or in-game rendering bugs.

> All script and reference paths below are relative to this skill's directory.

## Quick Decision Table

| Task | Entrypoint |
| --- | --- |
| Audit or auto-fix an existing YSM `.zip` or folder | `python3 scripts/audit_ysm.py <path> [--fix]` |
| Render exact Bedrock `0/90/180 deg` 3-view + audit crops | `python3 scripts/render_3view.py <main.json> <tex.png> <out.png> --audit-crops <dir>` |
| Add 19 standard Iron's Spells (ISS) casting hooks | `python3 scripts/add_iss_hooks.py <pack_dir> [--draw-bone CustomWeapon] [--hide-bone BackStaff]` |
| Validate and safely pack without overwriting old versions | `python3 scripts/pack_ysm.py <pack_dir> <out_zip> [--auto-fix]` |

## When to Use

- Building a new YSM 1.20.1 character from reference turnaround sheets
- Incrementally refining or debugging an existing YSM `.zip` package
- Adding modular wheel switches (`extra_animation_buttons` + `v.roaming.*`) for hats, coats, capes, back ornaments, or weapons
- Implementing `SwordItem` weapon replacement, back-mounted/sheathed independent weapon display, or ISS casting animations
- Diagnosing in-game YSM lighting or geometry defects (single-side black shadows, invisible swords, blade direction, clipping, orphan bones)

## Core Workflow

### Step 1: Audit and Lock Protected Parts

Before changing any geometry or texture:

1. Run `python3 scripts/audit_ysm.py <pack_dir_or_zip>` to inspect bone count, `ysmGlow` count, texture dimensions, quadrant pixel occupancy, pixel density distribution, `mirror` + Per-Face UV hazards, and `SwordItem` traps.
2. When building from turnaround art, inspect the reference in upper/middle/lower crops and follow **Front View priority** whenever Front, Side, and Back turnarounds conflict. Read `references/blockbench-pixel-art.md` for full modeling rules.
3. When editing an existing model, define a **Protected List** (already-good face, hair, embroidery, tailored silhouettes) and treat those bones and UV regions as read-only. Never overwrite prior `.zip` archives.

### Step 2: Construct or Surgically Refine Geometry and Textures

1. **Preserve inner layers under toggleable clothing**: Any removable layer (hat, veil, coat tails, cape, outer wings) must live in dedicated bone(s) with complete inner clothing underneath so toggling it off never leaves hollow gaps.
2. **Match unified pixel grain**: Paint new garment or weapon textures at the same texel density as the character's existing body/front coat (avoid mixing 16x/24x front panels with 64x back panels on the same garment). Reserve `64x` on a lossless `NEAREST`-upscaled `1024x1024` canvas strictly for standalone floating translucent magic accessories.
3. **Soften multi-stage cloth drape**: For long capes, coats, and butterfly skirts, use decreasing outward angles (`-20 deg -> -6 deg`) with recomputed hinge pivots and `0.2u` overlap rather than stiff straight ramps.
4. **Mirror asymmetric thin panes**: Flip `north` UV horizontally against `south` (`uv: [u0 + uw, v0], uv_size: [-uw, vh]`) to prevent X-crossing double vision.

### Step 3: Wire Modular YSM Features

Read `references/ysm-architecture.md` and use the templates under `assets/`:

1. **Modular wheel switches**: Adapt `assets/wheel_buttons_template.json` in `ysm.json` (`extra_animation_buttons` with `v.roaming.*`) and drive bone scale via `"scale": "1 - v.roaming.<var>"` inside `parallel4`.
2. **`SwordItem` dual-state weapons**:
   - With a custom weapon (staff or katana): support both independent idle display (back-mounted or waist scabbard, toggleable via wheel) and automatic draw/replacement into a hand-mounted custom weapon bone (e.g. `CustomWeapon`) on `SwordItem`, plus a radio toggle to revert to vanilla weapons. For curved blades inside rotated hand-weapon bones, orient via a child pivot bone (`rotation: [0, -90, 0]`) so the convex cutting edge faces forward and the tip sweeps upward.
   - Without a custom weapon: ensure `RightHandLocator` (and its parent locator wrapper, if any) stays visible by default (`scale: 1`) so players do not swing invisible swords.
3. **Self-glow and ISS casting**: Use the `ysmGlow` bone prefix for glowing gems/halos. Run `python3 scripts/add_iss_hooks.py` to scaffold and register all 19 Iron's Spells casting poses. Do not add unrequested magic circles or particle effects unless asked.

### Step 4: Validate, Render Standalone 3-View, and Visually Self-Audit

1. Run `python3 scripts/pack_ysm.py <pack_dir> <new_version.zip> --auto-fix`. This enforces `orphans == 0` and strips `"mirror": true` from every Per-Face UV cube before creating a non-overwriting `.zip`.
2. Render a standalone `0/90/180 deg` preview and close-up crops:

```bash
python3 scripts/render_3view.py <pack_dir>/models/main.json <pack_dir>/textures/tex.png <out_3view.png> --title "<Character>" --audit-crops /tmp/audit_crops
```

3. Visually inspect the 3-view and `audit_upper.png` / `audit_lower.png` before delivering. Deliver preview images **individually** at true 1:1 aspect ratio (never stitch tall multi-row strips or squash reference art). If an edit looks worse than the prior version, roll it back immediately.

## Critical Gotchas

Read `references/troubleshooting.md` for full diagnostics. The top four in-game blockers are:

- **Single-side black shadow in Minecraft**: Leaving `"mirror": true` on cubes converted from Box UV to Per-Face UV inverts face lighting normals in GeckoLib/YSM. Always run `scripts/audit_ysm.py --fix` before packing.
- **Invisible held swords**: Removing a base rig's built-in weapon geometry without updating `arm.animation.json` can leave `RightHandLocator` scaled to `0` by default, causing invisible held swords.
- **Wiping active native UV pixels**: Base rigs often keep active native pixels in the lower-left texture quadrant and upper part of the lower-right quadrant. Always scan retained bone UVs before painting.
- **Third-party model asset policy**: When studying external YSM packages, extract mechanisms only (bone naming, Molang formulas, controller patterns) and never reuse any third-party geometry, textures, or animations.
