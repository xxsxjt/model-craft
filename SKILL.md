---
name: model-craft
description: "Create, refine, audit and package 3D assets for Blender, Godot, Unity, Unreal, Three.js and Minecraft. Use for glTF/GLB/OBJ, Minecraft JSON, rigging, pixel textures, export orientation and SHA-256 receipts. Route Yes Steve Model (YSM) characters, poses, animations and packs to the ysm sub-skill."
license: GNU AGPLv3 (see LICENSE and NOTICE.md)
---
# Model Craft

A universal, script-backed **3D modeling and asset-engineering Agent Skill** covering:

1. **Universal 3D & Cross-Engine Assets** — Blender, Godot 4, Unity, Unreal Engine, Three.js / WebGL (`.gltf`, `.glb`, `.obj`)
2. **Minecraft 3D Blocks, Items, Entities, Bosses & VFX** — Java/Blockbench `.json`, `.bbmodel`, `ModelPart` entity rigs, 16×16 JAPPA pixel discipline, feathered VFX & particles
3. **Minecraft Yes Steve Model (YSM)** — Load the [YSM sub-skill](skills/ysm/SKILL.md) for characters and their runtime packs. Its paths are relative to `skills/ysm/`.

> All script, template, and reference paths below are relative to this skill's directory.
> Updating the toolkit itself? Start with [AGENTS.md](AGENTS.md). Use [the delivery checklist](references/delivery.md) for every export.

## Domain Router

Pick the workflow matching the user's target format or engine:

| Domain / Format | Reference Docs | Entrypoint / Template |
| --- | --- | --- |
| **Universal 3D Principles** (coords, UVs, pivots, cloth physics, texel density, alpha discipline) | `references/universal-3d-principles.md` | — |
| **glTF 2.0 / GLB / OBJ** (Blender → Godot / Unity / Unreal / Three.js) | `references/universal-gltf-and-engines.md` | `python3 scripts/audit_mesh.py <model.obj\|.gltf\|.glb>` |
| **Minecraft 3D Blocks, Items, Entities, Bosses & VFX** | `references/mc-entities-blocks-vfx.md`, [Blockbench pixel art](skills/ysm/references/blockbench-pixel-art.md) | `python3 scripts/audit_mc_json.py <model.json\|dir>` |
| **YSM / Yes Steve Model 角色、选人、动作、穿模、打包与实例更新** | [skills/ysm/SKILL.md](skills/ysm/SKILL.md) | Follow the sub-skill for `ysm.json`, character rigs, mod integrations, poses, rendering, packing and verified updates. |
| **Any format: review and handoff** | `references/delivery.md` | `scripts/delivery.py` (record/verify); never substitute a file check for visual acceptance |

## Universal Core Workflow (All 3D Domains)

1. **Start from Authoritative Proportions & Audit First**:
   - Choose proportions, construction and animation coverage for the brief and runtime, not for a preset. Keep useful existing work. Compare trade-offs before replacing a rig.
   - Before modifying any existing model, run the domain auditor, define a **Protected List** of already-good bones/meshes/UV islands as read-only, and preserve previous source versions (use incremental versions `v2`, `v3`, etc.). For a cast, record the chosen baseline per character; the newest build need not be the approved one.
2. **Coordinate & Handedness Verification**: Verify Y-Up vs Z-Up, forward axis (`-Z` vs `+Z`), and UV origin (Top-Down in glTF/Bedrock vs Bottom-Up in OBJ/OpenGL) before writing geometry or transforms (`references/universal-3d-principles.md`).
3. **Never Leave Negative Scale / Mirrored Normals**:
   - In Blender/glTF: apply scale (`Ctrl+A -> Scale`) so no node exports with negative scale.
   - In Bedrock per-face UV cubes, check mirrored faces for single-sided black shadows.
4. **Pivot-First Rigging & Layered Construction**:
   - Preserve authored pivot hierarchies (`.bbmodel` / armature joints) instead of flattening everything to world origin.
   - Keep inner geometry complete under any toggleable outer layer (hats, coats, skirts, armor).
   - Articulate long garments where motion requires it. Preserve designed openings and keep continuous layers joined across the front, sides and back. Check both seam continuity and leg clearance.
5. **Crisp Alpha vs Feathered VFX**:
   - Solid silhouettes (hair tips, cloth hems, foliage) use strict binary cutout (`alpha = 0` or `255`) to avoid z-sorting/alpha-halos and preserve opaque rendering speed.
   - Energy beams, slash arcs, and spell auras use soft `alpha -> 0` feathered edges so planes never read as hard cardboard quads.
6. **Automated Audit + Visual Self-Inspection**: Always pass the matching CLI auditor with zero errors and visually inspect orthographic views and relevant poses before delivering.
   - For dials or ordered rings, define the viewing side, zero mark and direction. Inspect the exported geometry in a front orthographic view after axis conversion. For a standard clock, place XII at the top, I upper right and XI upper left; check all remaining marks, spacing and glyph orientation. Confirm depth and occlusion from oblique and rear views.
   - For moving rings or gears, check the exported transforms in all quadrants before changing segment lengths. Verify direction, phase, tooth-count ratio and clearance through a common cycle. Distinguish meshing teeth from nearby decorative arcs.
   - Investigate UV stretch warnings on representative faces. Compare face dimensions, UV spans, sampled pixels and the final view before changing intentional solid-color strips or shared texture regions.
7. **Bind evidence to the final export**: Finish fixes before rendering. Record SHA-256 for source references, editable files, exported geometry, textures, animations and each preview. After a change, repeat affected checks and renders, refresh the manifest and rebuild the package. Verify archive paths, required members, CRCs and member hashes against the manifest. Store the final ZIP hash outside the archive.
8. **Finish the requested handoff**: Honor preview-only requests and the project's installation policy. Report exported, installed and client-tested states separately.

## Asset Provenance Policy

Keep private project assets and derived motion data out of public examples. For existing YSM material, use only verified official templates or explicitly MIT-licensed YSM assets under the [source policy](skills/ysm/NOTICE.md#ysm-sources).
