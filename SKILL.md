---
name: model-craft
description: "Create, refine, audit and package 3D assets for Blender, Godot, Unity, Unreal, Three.js, Minecraft and Yes Steve Model (YSM). Use for glTF/GLB/OBJ, Minecraft JSON, rigging, pixel textures, export orientation, animation review, orthographic views, YSM selection poses, hair and prop motion, SHA-256 receipts and verified instance updates."
license: GNU AGPLv3 (see LICENSE; bundled templates/ are CC0 Public Domain — see NOTICE.md)
---
# Model Craft

A universal, script-backed **3D modeling and asset-engineering Agent Skill** covering:

1. **Universal 3D & Cross-Engine Assets** — Blender, Godot 4, Unity, Unreal Engine, Three.js / WebGL (`.gltf`, `.glb`, `.obj`)
2. **Minecraft 3D Blocks, Items, Entities, Bosses & VFX** — Java/Blockbench `.json`, `.bbmodel`, `ModelPart` entity rigs, 16×16 JAPPA pixel discipline, feathered VFX & particles
3. **Minecraft Yes Steve Model (YSM)** — Optional reference rigs, animation/controller audits, orthographic rendering and a WebGL preview. Verify the actual target version in the client before claiming compatibility.

> All script, template, and reference paths below are relative to this skill's directory.
> Updating the toolkit itself? Start with [AGENTS.md](AGENTS.md). Use [the delivery checklist](references/delivery.md) for every export.
> Public YSM examples / 公开示例：only reuse material from verified official YSM templates or explicitly MIT-licensed YSM assets. Follow the [source policy](NOTICE.md#ysm-sources). Keep private motion data local; share the review method.

## Domain Router

Pick the workflow matching the user's target format or engine:

| Domain / Format | Reference Docs | Entrypoint / Template |
| --- | --- | --- |
| **Universal 3D Principles** (coords, UVs, pivots, cloth physics, texel density, alpha discipline) | `references/universal-3d-principles.md` | — |
| **glTF 2.0 / GLB / OBJ** (Blender → Godot / Unity / Unreal / Three.js) | `references/universal-gltf-and-engines.md` | `python3 scripts/audit_mesh.py <model.obj\|.gltf\|.glb>` |
| **Minecraft 3D Blocks, Items, Entities, Bosses & VFX** | `references/mc-entities-blocks-vfx.md`, `references/blockbench-pixel-art.md` | `python3 scripts/audit_mc_json.py <model.json\|dir>` |
| **New YSM character** | `references/ysm-architecture.md`, `references/animations-and-mods.md` | Choose a suitable authorized rig, build an original one, or try `scripts/generate_base_rig.py`. Bundled examples are optional references, not acceptance baselines. |
| **YSM Existing Character / Three-View Refinement** | `references/ysm-three-view-review.md`, `references/troubleshooting.md` | Freeze a versioned copy, inspect front/side/back with front priority, preserve a protected list, rank likeness using one view-weighted rubric, then sample animation and first-person channels |
| **YSM selection poses / 选人动作、眉眼、发束与持物** | [Pose and motion checks](references/ysm-three-view-review.md#selection-and-motion) | Compare the actual selection loop with idle. Check eye layers, screen occlusion, hair continuity, deliberate contacts and clipping separately. |
| **YSM cast consistency & clipping / 系列精度、穿模与漏检** | [Compare and record coverage](references/ysm-three-view-review.md#cast-and-clipping) | Compare the actual packs at the same scale. Review seams, body clearance and visibility by part and motion, including transitions. Separate inherited issues from new ones. |
| **YSM Audit / Fix / Scaffold / Render / Pack** | `references/ysm-architecture.md`, `references/animations-and-mods.md`, `references/ysm-three-view-review.md` | `scripts/audit_ysm.py`, `scripts/scaffold_animations.py`, `scripts/render_3view.py`, `scripts/pack_ysm.py` |
| **YSM spell animation hooks** | `references/animations-and-mods.md` | `scripts/add_iss_hooks.py` on a working copy only |
| **Any format: review and handoff** | `references/delivery.md` | `scripts/delivery.py` (record/verify); never substitute a file check for visual acceptance |
| **YSM instance updates / 实例覆盖更新** | [Install and check](references/delivery.md#ysm-updates) | `scripts/update_ysm.py` plans or applies explicit old-to-new ZIP mappings and checks the active copies. Use the project's authorized target and update policy. |

## Universal Core Workflow (All 3D Domains)

1. **Start from Authoritative Proportions & Audit First**:
   - Choose proportions, construction and animation coverage for the brief and runtime, not for a preset. Keep useful existing work. Compare trade-offs before replacing a rig. The optional `templates/ysm-cc0-default/` example has unresolved animation tracks under the current auditor; `templates/ysm-cc0-default-boy/` is a legacy layout without a spec:2 manifest. See [NOTICE.md](NOTICE.md) for provenance.
   - Before modifying any existing model, run the domain auditor (`audit_mesh.py`, `audit_mc_json.py`, or `audit_ysm.py`), define a **Protected List** of already-good bones/meshes/UV islands as read-only, and preserve previous source versions (use incremental versions `v2`, `v3`, etc.). For a cast, record the chosen baseline per character; the newest build need not be the approved one.
2. **Coordinate & Handedness Verification**: Verify Y-Up vs Z-Up, forward axis (`-Z` vs `+Z`), and UV origin (Top-Down in glTF/Bedrock vs Bottom-Up in OBJ/OpenGL) before writing geometry or transforms (`references/universal-3d-principles.md`).
3. **Never Leave Negative Scale / Mirrored Normals**:
   - In Blender/glTF: apply scale (`Ctrl+A -> Scale`) so no node exports with negative scale.
   - In Bedrock/YSM Per-Face UV cubes: strip `"mirror": true` (`audit_ysm.py --fix`) to prevent single-side black shadows.
4. **Pivot-First Rigging & Layered Construction**:
   - Preserve authored pivot hierarchies (`.bbmodel` / armature joints) instead of flattening everything to world origin.
   - Keep inner geometry complete under any toggleable outer layer (hats, coats, skirts, armor).
   - Articulate long garments where motion requires it. Preserve designed openings and keep continuous layers joined across the front, sides and back. Check both seam continuity and leg clearance.
5. **Crisp Alpha vs Feathered VFX**:
   - Solid silhouettes (hair tips, cloth hems, foliage) use strict binary cutout (`alpha = 0` or `255`) to avoid z-sorting/alpha-halos and preserve opaque rendering speed.
   - Energy beams, slash arcs, and spell auras use soft `alpha -> 0` feathered edges so planes never read as hard cardboard quads.
6. **Automated Audit + Visual Self-Inspection**: Always pass the matching CLI auditor with zero errors and visually inspect standalone orthographic views (or `viewer/index.html` for YSM) before delivering. For existing YSM characters, compare all three reference views and sampled action/first-person poses using `references/ysm-three-view-review.md`.
   - For dials or ordered rings, define the viewing side, zero mark and direction. Inspect the exported geometry in a front orthographic view after axis conversion. For a standard clock, place XII at the top, I upper right and XI upper left; check all remaining marks, spacing and glyph orientation. Confirm depth and occlusion from oblique and rear views.
   - For moving rings or gears, check the exported transforms in all quadrants before changing segment lengths. Verify direction, phase, tooth-count ratio and clearance through a common cycle. Distinguish meshing teeth from nearby decorative arcs.
   - Investigate UV stretch warnings on representative faces. Compare face dimensions, UV spans, sampled pixels and the final view before changing intentional solid-color strips or shared texture regions.
7. **Bind evidence to the final export**: Finish fixes before rendering. Record SHA-256 for source references, editable files, exported geometry, textures, animations and each preview. After a change, repeat affected checks and renders, refresh the manifest and rebuild the package. Verify archive paths, required members, CRCs and member hashes against the manifest. Store the final ZIP hash outside the archive.
8. **Finish the requested handoff**: When the user or project already specifies automatic YSM replacement, apply it in the same delivery after verification. Back up the installed versions outside the active directory, replace the named packs even when filenames change, and read them back. Honor preview-only requests. Report exported, installed and client-tested states separately.

## YSM Quick Command Reference

```bash
# 1. New example only: choose an unused directory. Skip generation for existing work.
python3 scripts/generate_base_rig.py ./my_character_v1 --with-all-animations

# 2. For an existing character, work on a versioned copy. Record protected parts before edits.
#    Compare all reference views (see references/ysm-three-view-review.md).
python3 scripts/audit_ysm.py ./my_character_v1

# 3. Review any fixes on the copy, then re-audit before rendering.
#    If using audit_ysm.py --fix, run it before the final read-only audit and previews.

# 4. Render exact Bedrock 0/90/180 deg 3-view + audit crops
python3 scripts/render_3view.py ./my_character_v1/models/main.json ./my_character_v1/textures/default.png ./my_char_3view.png --audit-crops ./crops

# 5. Check sampled action and first-person poses. Pack without mutating the reviewed input.
python3 scripts/pack_ysm.py ./my_character_v1 ./MyCharacter_v1.zip
#    Verify the ZIP against the manifest; keep previews and receipts outside the runtime pack.
python3 scripts/delivery.py record ./my_character_v1 ./review.json --ysm --zip ./MyCharacter_v1.zip --evidence ./my_char_3view.png ./crops
python3 scripts/delivery.py verify ./my_character_v1 ./review.json --ysm --zip ./MyCharacter_v1.zip --evidence ./my_char_3view.png ./crops
```

## Asset Provenance Policy

Never copy, bundle, or reuse proprietary, commercial, or closed-source third-party geometry, textures, or animations. Bundled templates in `templates/` are strictly verified **CC0 Public Domain**; see `NOTICE.md`.
