---
name: model-craft
description: "Universal cross-engine 3D modeling, rigging, texturing, animation, auditing, and packaging Agent Skill covering Blender / Godot / Unity / Unreal / Three.js (glTF 2.0, GLB, OBJ), Minecraft 3D Blocks / Items / Entities / Bosses / VFX, and Minecraft Yes Steve Model (YSM 2.3 - 2.6.5 | MC 1.20.1 / 1.21.1 / 26.1.2). Includes official CC0 YSM 2.6.5 female & male base templates (full 14-module animations), stdlib-only glTF/GLB/OBJ and Minecraft 3D JSON auditors, YSM auditor/scaffolder, orthographic 3-view renderer, and WebGL shader previewer."
license: GNU AGPLv3 (see LICENSE; bundled templates/ are CC0 Public Domain — see NOTICE.md)
---
# Model Craft

A universal, script-backed **3D modeling and asset-engineering Agent Skill** covering:

1. **Universal 3D & Cross-Engine Assets** — Blender, Godot 4, Unity, Unreal Engine, Three.js / WebGL (`.gltf`, `.glb`, `.obj`)
2. **Minecraft 3D Blocks, Items, Entities, Bosses & VFX** — Java/Blockbench `.json`, `.bbmodel`, `ModelPart` entity rigs, 16×16 JAPPA pixel discipline, feathered VFX & particles
3. **Minecraft Yes Steve Model (YSM 2.3 – 2.6.5)** — Official **CC0 Public Domain** female & male YSM base templates (with full 14-module official animations), dangling-controller & mirror-shadow auditing, 3-view rendering, and WebGL shader previewing across **MC 1.20.1, 1.21.1, and 26.1.2**

> All script, template, and reference paths below are relative to this skill's directory.

## Domain Router

Pick the workflow matching the user's target format or engine:

| Domain / Format | Reference Docs | Entrypoint / Template |
| --- | --- | --- |
| **Universal 3D Principles** (coords, UVs, pivots, cloth physics, texel density, alpha discipline) | `references/universal-3d-principles.md` | — |
| **glTF 2.0 / GLB / OBJ** (Blender → Godot / Unity / Unreal / Three.js) | `references/universal-gltf-and-engines.md` | `python3 scripts/audit_mesh.py <model.obj\|.gltf\|.glb>` |
| **Minecraft 3D Blocks, Items, Entities, Bosses & VFX** | `references/mc-entities-blocks-vfx.md`, `references/blockbench-pixel-art.md` | `python3 scripts/audit_mc_json.py <model.json\|dir>` |
| **YSM New Anime Character (Recommended)** | `references/ysm-architecture.md`, `references/animations-and-mods.md` | Copy **`templates/ysm-cc0-default/`** (female, YSM 2.6.5 `spec: 2`, CC0, 14 official anim modules) or **`templates/ysm-cc0-default-boy/`** (male, CC0) and customize geometry & textures |
| **YSM Existing Character / Three-View Refinement** | `references/ysm-three-view-review.md`, `references/troubleshooting.md` | Freeze a versioned copy, inspect front/side/back with front priority, preserve a protected list, rank likeness using one view-weighted rubric, then sample animation and first-person channels |
| **YSM Audit / Fix / Scaffold / Render / Pack** | `references/ysm-architecture.md`, `references/animations-and-mods.md`, `references/ysm-three-view-review.md` | `scripts/audit_ysm.py`, `scripts/scaffold_animations.py`, `scripts/render_3view.py`, `scripts/pack_ysm.py` |

## Universal Core Workflow (All 3D Domains)

1. **Start from Authoritative Proportions & Audit First**:
   - For new YSM anime characters, **always start from `templates/ysm-cc0-default/` (female) or `templates/ysm-cc0-default-boy/` (male)** (~42-unit anime scale + real hand-crafted official animations) rather than hand-coding a boxy 32-unit Steve rig from scratch.
   - Before modifying any existing model, run the domain auditor (`audit_mesh.py`, `audit_mc_json.py`, or `audit_ysm.py`), define a **Protected List** of already-good bones/meshes/UV islands as read-only, and never overwrite previous versions (use incremental versions `v2`, `v3`, etc.).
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
6. **Automated Audit + Visual Self-Inspection**: Always pass the matching CLI auditor with zero errors and visually inspect standalone orthographic views (or `viewer/index.html` for YSM) before delivering. For existing YSM characters, compare all three reference views and sampled action/first-person poses using `references/ysm-three-view-review.md`.

## YSM Quick Command Reference

```bash
# 1. Start a new YSM character from the official CC0 female or male template
cp -r templates/ysm-cc0-default ./my_character_v1
# (or cp -r templates/ysm-cc0-default-boy ./my_character_v1)

# 2. Audit & auto-fix (orphans, mirror:true black shadows, animation bone/controller refs, 2.6.5 slot keys)
python3 scripts/audit_ysm.py ./my_character_v1 --fix

# 3. For an existing character, freeze a new version, compare all reference views, and record a protected list.
#    See references/ysm-three-view-review.md; front view resolves conflicting design details.

# 4. Render exact Bedrock 0/90/180 deg 3-view + audit crops
python3 scripts/render_3view.py ./my_character_v1/models/main.json ./my_character_v1/textures/default.png ./my_char_3view.png --audit-crops ./crops

# 5. Validate sampled animation/first-person poses and pack without overwriting prior versions
python3 scripts/pack_ysm.py ./my_character_v1 ./MyCharacter_v1.zip --auto-fix
```

## Asset Provenance Policy

Never copy, bundle, or reuse proprietary, commercial, or closed-source third-party geometry, textures, or animations. Bundled templates in `templates/` are strictly verified **CC0 Public Domain**; see `NOTICE.md`.
