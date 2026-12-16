# Model Craft

[English](./README.md) | [简体中文](./README.zh-CN.md)

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![glTF 2.0 / OBJ](https://img.shields.io/badge/3D-glTF_2.0_%7C_GLB_%7C_OBJ-orange.svg)](#universal-3d--cross-engine-tools)
[![Minecraft + YSM 2.3–2.6.5](https://img.shields.io/badge/Minecraft-3D_JSON_%7C_YSM_2.3--2.6.5-2ea44f.svg)](#minecraft--ysm-tools)

A universal, open-source **3D Modeling & Asset-Craft Agent Skill** and CLI engineering toolkit — covering **general 3D pipelines (Blender, Godot 4, Unity, Unreal Engine, Three.js / glTF 2.0 / GLB / OBJ)**, **Minecraft 3D Blocks / Items / Entities / Bosses / VFX**, and **Minecraft Yes Steve Model (YSM 2.3 – 2.6.5)**.

> Formerly `xxsxjt/ysm-model-craft`. All original YSM scripts, templates, references, and the WebGL previewer remain 100% backward-compatible in place.

---

## Why This Repo Exists

AI coding agents and technical artists hit the exact same failure modes across every 3D engine: inverted normals from negative node scales or Per-Face `mirror: true`, stretched UVs on thin faces (`uv_aspect_squash`), flattened pivot hierarchies that break animations, floating bases (`min_y != 0`), single-texture prop blobs, dangling animation controller references, and hard cardboard-edge VFX.

`model-craft` packages **cross-engine 3D engineering rules**, **zero-dependency CLI auditors**, **clean-room procedural rig/animation generators**, and an **interactive WebGL previewer** into a single reusable Agent Skill (`SKILL.md`).

---

## Repository Layout

```text
model-craft/
├── SKILL.md                             # Universal Agent Skill router
├── README.md / README.zh-CN.md          # Bilingual documentation
├── LICENSE / NOTICE.md / CHANGELOG.md   # GNU AGPLv3 + clean-room provenance
├── CONTRIBUTING.md / SECURITY.md        # Contribution & security policies
├── references/
│   ├── universal-3d-principles.md       # Engine-agnostic coords, UVs, pivots, cloth, alpha
│   ├── universal-gltf-and-engines.md    # glTF 2.0 / GLB / OBJ + Blender/Godot/Unity/Three.js
│   ├── mc-entities-blocks-vfx.md        # MC 3D JSON blocks/items, Bosses, ModelPart, VFX, GUI
│   ├── blockbench-pixel-art.md          # Pixel shading, luminance variance, Front-View priority
│   ├── ysm-architecture.md              # YSM spec:2 manifest, locators, 2.3–2.6.5 features
│   ├── animations-and-mods.md           # 12 YSM mod animation modules & Molang physics
│   └── troubleshooting.md               # Root-cause fixes for rendering & rigging bugs
├── scripts/
│   ├── audit_mesh.py                    # [Universal] .obj / .gltf / .glb auditor (stdlib only)
│   ├── audit_mc_json.py                 # [Minecraft] 3D block/item JSON auditor (stdlib only)
│   ├── generate_base_rig.py             # [YSM] Clean-room AGPLv3 anime base-rig generator
│   ├── scaffold_animations.py           # [YSM] 12-module YSM 2.6.5 animation & controller scaffolder
│   ├── add_iss_hooks.py                 # [YSM] Iron's Spells 'n Spellbooks hook injector
│   ├── audit_ysm.py                     # [YSM] YSM pack auditor & auto-fixer
│   ├── render_3view.py                  # [YSM] Exact Bedrock 0°/90°/180° orthographic renderer
│   └── pack_ysm.py                      # [YSM] Non-overwriting validator & packager
├── templates/
│   ├── ysm-cc0-default/                 # Official CC0 YSM 2.6.5 female base (172 cubes, 14 official anim modules)
│   └── ysm-cc0-default-boy/             # Official CC0 YSM male base
├── assets/                              # Clean-room YSM spec:2, controller & i18n JSON templates
├── viewer/
│   └── index.html                       # Standalone WebGL YSM 3D & Minecraft shader previewer
└── tests/
    ├── test_universal_auditors.py       # Unit tests for audit_mesh.py & audit_mc_json.py
    └── test_ysm_toolkit.py              # End-to-end tests for YSM rig/scaffold/audit/pack
```

---

## Universal 3D & Cross-Engine Tools

### 1. Audit `.obj`, `.gltf`, and `.glb` Meshes (Zero Dependencies)

```bash
python3 scripts/audit_mesh.py path/to/character.glb
python3 scripts/audit_mesh.py path/to/scene.gltf
python3 scripts/audit_mesh.py path/to/prop.obj
```

Checks:
- Vertex / face / triangle counts & degenerate (zero-area) triangles
- Bounding box dimensions & ground alignment (`min_y ≈ 0`)
- Missing `NORMAL` / `TEXCOORD_0` (or `vn` / `vt`) channels & out-of-bounds UVs
- **Negative node scales** (which invert face winding & normals in WebGL / Godot / Unity)
- Missing external buffer / image URIs in `.gltf`

---

## Minecraft & YSM Tools

### 2. Audit Minecraft 3D Block & Item JSON Models (Zero Dependencies)

```bash
python3 scripts/audit_mc_json.py path/to/assets/<modid>/models/block/
python3 scripts/audit_mc_json.py path/to/furnace.json
```

Detects:
- `uv_aspect_squash` (>2.2× UV distortion from slapping `[0, 0, 16, 16]` onto thin faces)
- `multi_part_single_texture` (complex 4+ element props sharing a single texture)
- Unresolved `#texture` aliases
- Invalid Java rotation angles (outside `{-45, -22.5, 0, 22.5, 45}`) and out-of-bounds coordinates (`[-16, 32]`)

### 3. Build, Audit, Render & Pack YSM 2.3 – 2.6.5 Character Models

Supports **Minecraft 1.20.1, 1.21.1, and 26.1.2 (Forge / Fabric / NeoForge)**:

```bash
# Optional deps for YSM 3-view rendering & procedural texture painting
pip install pillow numpy

# Generate a clean-room AGPLv3 anime YSM starter pack + all 12 animation modules (135 animations)
python3 scripts/generate_base_rig.py ./my_pack --name "Aria" --hair-color "#d8a86a" --outfit-primary "#2a3550" --with-all-animations

# Audit & auto-fix (orphans, Per-Face mirror:true black shadows, animation bone/controller refs, 2.6.5 slot keys)
python3 scripts/audit_ysm.py ./my_pack --fix

# Render exact Bedrock 0°/90°/180° orthographic 3-view + audit crops
python3 scripts/render_3view.py ./my_pack/models/main.json ./my_pack/textures/default.png ./aria_3view.png --audit-crops ./crops

# For existing designs, compare all reference views and sample action / first-person poses
# See references/ysm-three-view-review.md (front view has priority when views conflict)

# Validate and pack safely without overwriting existing zips
python3 scripts/pack_ysm.py ./my_pack ./Aria_v1.zip --auto-fix
```

### 4. Interactive WebGL Shader Previewer (`viewer/index.html`)

Open `viewer/index.html` locally in any modern browser to load a YSM `.zip` or `main.json` + `.png` with native Bedrock coordinates, 1:1 auto-fit framing, 6 Minecraft shader presets (Vanilla, BSL, Complementary, Sildur's, SEUS, Midnight), Per-Face `mirror: true` black-shadow simulation, `ysmGlow` emissive bloom, and bone toggles.

---

## Using as an Agent Skill

Point your AI coding agent (Claude Code, Codex, Gemini CLI, Cursor, etc.) at this repository or install it into your agent's skills directory. The root [`SKILL.md`](./SKILL.md) routes the agent automatically to the right reference doc and CLI auditor for `.gltf`/`.glb`/`.obj`, Minecraft 3D JSON/Entity/VFX, or YSM workflows.

---

## Running Tests

```bash
python3 -m py_compile scripts/*.py tests/*.py
python3 -m unittest discover -s tests -v
```

---

## License & Provenance

Released under the **GNU Affero General Public License v3.0 (GNU AGPLv3)** — see [LICENSE](./LICENSE) and [NOTICE.md](./NOTICE.md). Every script, reference guide, and template in this repository is 100% original clean-room work with zero third-party model or texture assets bundled.
