---
name: model-craft
description: "Universal cross-engine 3D modeling, rigging, texturing, animation, auditing, and packaging Agent Skill covering Blender / Godot / Unity / Unreal / Three.js (glTF 2.0, GLB, OBJ), Minecraft 3D Blocks / Items / Entities / Bosses / VFX, and Minecraft Yes Steve Model (YSM 2.3 - 2.6.5 | MC 1.20.1 / 1.21.1 / 26.1.2). Includes stdlib-only glTF/GLB/OBJ and Minecraft 3D JSON auditors, a clean-room AGPLv3 YSM anime base-rig generator, 12-module animation scaffolder, orthographic 3-view renderer, and WebGL shader previewer."
license: GNU AGPLv3 (see LICENSE)
---
# Model Craft

A universal, script-backed **3D modeling and asset-engineering Agent Skill** covering:

1. **Universal 3D & Cross-Engine Assets** — Blender, Godot 4, Unity, Unreal Engine, Three.js / WebGL (`.gltf`, `.glb`, `.obj`)
2. **Minecraft 3D Blocks, Items, Entities, Bosses & VFX** — Java/Blockbench `.json`, `.bbmodel`, `ModelPart` entity rigs, 16×16 JAPPA pixel discipline, feathered VFX & particles
3. **Minecraft Yes Steve Model (YSM 2.3 – 2.6.5)** — Anime character rigging, 12-module animation scaffolding, dangling-controller & mirror-shadow auditing, 3-view rendering, and WebGL shader previewing across **MC 1.20.1, 1.21.1, and 26.1.2**

> All script, template, and reference paths below are relative to this skill's directory.

## Domain Router

Pick the workflow matching the user's target format or engine:

| Domain / Format | Reference Docs | CLI Entrypoint |
| --- | --- | --- |
| **Universal 3D Principles** (coords, UVs, pivots, cloth physics, texel density, alpha discipline) | `references/universal-3d-principles.md` | — |
| **glTF 2.0 / GLB / OBJ** (Blender → Godot / Unity / Unreal / Three.js) | `references/universal-gltf-and-engines.md` | `python3 scripts/audit_mesh.py <model.obj\|.gltf\|.glb>` |
| **Minecraft 3D Blocks, Items, Entities, Bosses & VFX** | `references/mc-entities-blocks-vfx.md`, `references/blockbench-pixel-art.md` | `python3 scripts/audit_mc_json.py <model.json\|dir>` |
| **YSM New Anime Character** (clean-room AGPLv3 rig + 12 anim modules + 256×256 texture) | `references/ysm-architecture.md`, `references/animations-and-mods.md` | `python3 scripts/generate_base_rig.py <out_dir> --name "<Name>" --with-all-animations` |
| **YSM Audit / Fix / Scaffold / Render / Pack** | `references/troubleshooting.md` | `scripts/audit_ysm.py`, `scripts/scaffold_animations.py`, `scripts/render_3view.py`, `scripts/pack_ysm.py` |

## Universal Core Workflow (All 3D Domains)

1. **Audit First & Lock Protected Parts**: Before modifying any existing model, run the domain auditor (`audit_mesh.py`, `audit_mc_json.py`, or `audit_ysm.py`), define a **Protected List** of already-good bones/meshes/UV islands as read-only, and never overwrite previous versions (use incremental versions `v2`, `v3`, etc.).
2. **Coordinate & Handedness Verification**: Verify Y-Up vs Z-Up, forward axis (`-Z` vs `+Z`), and UV origin (Top-Down in glTF/Bedrock vs Bottom-Up in OBJ/OpenGL) before writing geometry or transforms (`references/universal-3d-principles.md`).
3. **Never Leave Negative Scale / Mirrored Normals**:
   - In Blender/glTF: apply scale (`Ctrl+A -> Scale`) so no node exports with negative scale.
   - In Bedrock/YSM Per-Face UV cubes: strip `"mirror": true` (`audit_ysm.py --fix`) to prevent single-side black shadows.
4. **Pivot-First Rigging & Layered Construction**:
   - Preserve authored pivot hierarchies (`.bbmodel` / armature joints) instead of flattening everything to world origin.
   - Keep inner geometry complete under any toggleable outer layer (hats, coats, skirts, armor).
   - Split long skirts/coats into 4-quadrant dynamic panels (front/back/left/right) for anti-clipping physics.
5. **Crisp Alpha vs Feathered VFX**:
   - Solid silhouettes (hair tips, cloth hems, foliage) use strict binary cutout (`alpha = 0` or `255`) to avoid z-sorting/alpha-halos and preserve opaque rendering speed.
   - Energy beams, slash arcs, and spell auras use soft `alpha -> 0` feathered edges so planes never read as hard cardboard quads.
6. **Automated Audit + Visual Self-Inspection**: Always pass the matching CLI auditor with zero errors and visually inspect standalone orthographic views (or `viewer/index.html` for YSM) before delivering.

## YSM Quick Command Reference

```bash
# 1. Generate a clean-room AGPLv3 anime YSM 2.6.5 base rig + all 12 animation modules
python3 scripts/generate_base_rig.py out_pack --name "MyCharacter" --hair-color "#d8a86a" --outfit-primary "#2a3550" --with-all-animations

# 2. Scaffold all 12 official YSM 2.6.5 animation modules, controllers & i18n
python3 scripts/scaffold_animations.py out_pack --all

# 3. Audit & auto-fix (orphans, mirror:true black shadows, dangling controller refs, 2.6.5 slot keys)
python3 scripts/audit_ysm.py out_pack --fix

# 4. Render exact Bedrock 0/90/180 deg 3-view + audit crops
python3 scripts/render_3view.py out_pack/models/main.json out_pack/textures/default.png out_3view.png --audit-crops crops/

# 5. Validate and pack without overwriting prior versions
python3 scripts/pack_ysm.py out_pack MyCharacter_v1.zip --auto-fix
```

## Asset Provenance Policy

Never copy, bundle, or reuse third-party commercial or closed-source geometry, textures, or animations. See `NOTICE.md`.
