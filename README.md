# Model Craft

[English](./README.md) | [简体中文](./README.zh-CN.md)

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![glTF 2.0 / OBJ](https://img.shields.io/badge/3D-glTF_2.0_%7C_GLB_%7C_OBJ-orange.svg)](#universal-3d--cross-engine-tools)
[![Minecraft + YSM 2.3–2.6.5](https://img.shields.io/badge/Minecraft-3D_JSON_%7C_YSM_2.3--2.6.5-2ea44f.svg)](#minecraft--ysm-tools)

A universal, open-source **3D Modeling & Asset-Craft Agent Skill** and CLI engineering toolkit — covering **general 3D pipelines (Blender, Godot 4, Unity, Unreal Engine, Three.js / glTF 2.0 / GLB / OBJ)**, **Minecraft 3D Blocks / Items / Entities / Bosses / VFX**, and **Minecraft Yes Steve Model (YSM 2.3 – 2.6.5)**.

**Make an asset:** [SKILL.md](SKILL.md) · **Update this repo:** [AGENTS.md](AGENTS.md) · **Verify an export:** [delivery checklist](references/delivery.md)

---

## Why This Repo Exists

AI coding agents and technical artists hit the exact same failure modes across every 3D engine: inverted normals from negative node scales or Per-Face `mirror: true`, stretched UVs on thin faces (`uv_aspect_squash`), flattened pivot hierarchies that break animations, floating bases (`min_y != 0`), single-texture prop blobs, dangling animation controller references, and hard cardboard-edge VFX.

Use the standard-library mesh, Minecraft JSON and delivery tools independently. YSM tools require Pillow and NumPy. The WebGL preview is optional.

---

## Repository Layout

```text
model-craft/
├── AGENTS.md / SKILL.md                # Maintaining the repo / producing assets
├── README.md / README.zh-CN.md          # Bilingual documentation
├── LICENSE / NOTICE.md / CHANGELOG.md   # GNU AGPLv3 + clean-room provenance
├── CONTRIBUTING.md / SECURITY.md        # Contribution & security policies
├── references/
│   ├── delivery.md                     # Export, installation and evidence levels
│   ├── ysm-three-view-review.md        # Refinement, selection poses and secondary motion
│   ├── universal-3d-principles.md       # Engine-agnostic coords, UVs, pivots, cloth, alpha
│   ├── universal-gltf-and-engines.md    # glTF 2.0 / GLB / OBJ + Blender/Godot/Unity/Three.js
│   ├── mc-entities-blocks-vfx.md        # MC 3D JSON blocks/items, Bosses, ModelPart, VFX, GUI
│   ├── blockbench-pixel-art.md          # Pixel shading, luminance variance, Front-View priority
│   ├── ysm-architecture.md              # YSM spec:2 manifest, locators, 2.3–2.6.5 features
│   ├── animations-and-mods.md           # 12 YSM mod animation modules & Molang physics
│   └── troubleshooting.md               # Root-cause fixes for rendering & rigging bugs
├── scripts/
│   ├── delivery.py                      # [All formats] SHA-256 record and verify
│   ├── update_ysm.py                    # [YSM] Plan, replace and verify installed ZIPs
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
    ├── test_repository.py               # Routing, local links and CLI parity
    ├── test_delivery.py                 # Receipt, ZIP and failure-path checks
    ├── test_update_ysm.py               # Instance readback and batch rollback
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
python3 scripts/audit_mc_json.py path/to/assets/example/models/block/
python3 scripts/audit_mc_json.py path/to/furnace.json
```

Errors block the check. UV distortion, single-texture use and non-standard rotations are warnings for review, not proof of a visual defect:
- `uv_aspect_squash` (>2.2× UV distortion from slapping `[0, 0, 16, 16]` onto thin faces)
- `multi_part_single_texture` (complex 4+ element props sharing a single texture)
- Unresolved `#texture` aliases
- Rotations outside the classic angle set and element coordinates outside `[-16, 32]`

### 3. Build, Audit, Render & Pack YSM 2.3 – 2.6.5 Character Models

Choose the base to suit the brief. Work on a versioned copy of an existing rig, build an original rig, or use this generated example in **unused paths**. Run from the repo root in a virtual environment. Use `python` or `python3` consistently for the same interpreter.

The bundled female example has animation tracks not resolved by the current auditor. The male example is a legacy layout without `ysm.json`. Neither is a drop-in acceptance fixture; see [NOTICE.md](NOTICE.md).

```bash
python3 -m pip install -r requirements.txt
python3 scripts/generate_base_rig.py ./my_pack --name "Aria" --hair-color "#d8a86a" --outfit-primary "#2a3550" --with-all-animations
# Fix only the working copy if needed, then repeat the audit before rendering.
python3 scripts/audit_ysm.py ./my_pack
python3 scripts/render_3view.py ./my_pack/models/main.json ./my_pack/textures/default.png ./aria_3view.png --audit-crops ./crops
# Review the views and sampled motion. Do not auto-fix the reviewed inputs while packing.
python3 scripts/pack_ysm.py ./my_pack ./Aria_v1.zip
python3 scripts/delivery.py record ./my_pack ./review.json --ysm --zip ./Aria_v1.zip --evidence ./aria_3view.png ./crops
python3 scripts/delivery.py verify ./my_pack ./review.json --ysm --zip ./Aria_v1.zip --evidence ./aria_3view.png ./crops
```

For [selection poses and motion](references/ysm-three-view-review.md#selection-and-motion), compare the everyday eyes with the preview loop, check hair against the visible iris and verify prop contacts in depth. Keep export ZIPs and receipts outside the source tree. Re-render and create a new receipt after changes.

For [cast consistency and clipping](references/ysm-three-view-review.md#cast-and-clipping), compare visible detail at the same scale and record exactly which parts and frames were checked. The hat warning reports static box overlaps; inspect the rim and motion separately. Public examples follow the [official-template / MIT asset policy](NOTICE.md#ysm-sources).

**Updating an existing instance?** Follow the [YSM replacement workflow](references/delivery.md#ysm-updates). `scripts/update_ysm.py` plans by default. Use `--apply` for authorized updates with verified backups, then `--check` to confirm the installed bytes and retired names. A project with automatic replacement enabled should complete this step as part of delivery. Installation does not establish in-game compatibility.

### 4. Interactive WebGL Shader Previewer (`viewer/index.html`)

The optional [browser viewer](viewer/index.html) loads JavaScript from CDNs. Preview a YSM ZIP or a model and texture locally. This is a visual aid, not an engine or client test.

---

## Using as an Agent Skill

Point your AI coding agent (Claude Code, Codex, Gemini CLI, Cursor, etc.) at this repository or install it into your agent's skills directory. The root [`SKILL.md`](./SKILL.md) routes the agent automatically to the right reference doc and CLI auditor for `.gltf`/`.glb`/`.obj`, Minecraft 3D JSON/Entity/VFX, or YSM workflows.

---

## Running Tests

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

---

## License & Provenance

Project code and documentation: [GNU AGPLv3](LICENSE). The bundled reference templates have separate provenance and attribution in [NOTICE.md](NOTICE.md).
