# NOTICE & Attribution

This file documents the provenance of all files in `xxsxjt/model-craft` (formerly `xxsxjt/ysm-model-craft`), distinguishes original implementations from bundled CC0 official templates, and clarifies third-party asset compliance.

## 1. Original Implementation (GNU AGPLv3)

All scripts, documentation, viewer assets, and minimal JSON scaffolds authored for this project are released under the **GNU Affero General Public License v3.0 (GNU AGPLv3)** (see [LICENSE](./LICENSE)):

- **Universal & Minecraft CLI Scripts (`scripts/`)**: `audit_mesh.py`, `audit_mc_json.py`, `generate_base_rig.py`, `audit_ysm.py`, `scaffold_animations.py`, `add_iss_hooks.py`, `render_3view.py`, `pack_ysm.py`, `delivery.py`, and `update_ysm.py`.
- **Workflow & Engineering Docs (`SKILL.md`, `README.md`, `README.zh-CN.md`, `references/`)**.
- **Minimal JSON Scaffolds (`assets/`) & WebGL Previewer (`viewer/index.html`)**.

## 2. Bundled Official CC0 Public Domain YSM Templates (`templates/`)

To provide authoritative, production-grade anime proportions (~42-unit scale) and full hand-crafted YSM 2.6.5 animations out of the box without any closed-source or restrictive third-party dependencies, this repository bundles two **official Creative Commons Zero (`CC0 1.0`) Public Domain** default models from the Yes Steve Model official repositories:

1. **`templates/ysm-cc0-default/`** — Official YSM 2.6.5 `spec: 2` Female Default Model (`Default`, 64 bones, 172 cubes, 14 official animation modules including `main`, `arm`, `iss`, `slashblade`, `tac`, `parcool`, `tlm`, `swem`, `im`, `carryon`, `extra`, `fp.arm`, `arrow`, `boat`, plus projectile/vehicle models).
   - **Upstream Source**: [`YesSteveModel/YesSteveModel`](https://github.com/YesSteveModel/YesSteveModel) (`dev/1.20` branch, `src/main/resources/assets/ysm/builtin/default/`)
   - **License**: **CC0 (Creative Commons Zero)** — as explicitly declared in `ysm.json -> metadata.license` (`{"type": "CC 0"}`) and upstream `NOTICE.md`.
   - **Upstream Authors (Preserved Attribution)**: 哥斯拉 (Model), 端木一动不动 (Animation), 甜粽子 (Animation), 星屑海螺 (Animation), 蓝玫瑰 (Texture/Model), 艾雷克亚 (Iron's Spells Animation).
2. **`templates/ysm-cc0-default-boy/`** — Official YSM Male Default Model (`default_boy`).
   - **Upstream Source**: [`YesSteveModel/LgeacyYSM`](https://github.com/YesSteveModel/LgeacyYSM) (`1.20.1-forge` branch, `src/main/resources/assets/yes_steve_model/custom/default_boy/`)
   - **License**: **CC0 (Creative Commons Zero)** — as explicitly declared in upstream `README.md` ("默认模型: 采用 CC0 (Creative Commons Zero) 协议，完全开放，无任何使用限制").

**No proprietary, commercial, closed-source, or CC-BY-NC-SA third-party model assets are bundled in this repository.**

## 3. Public Specifications & Official References

- **Khronos glTF 2.0 & Wavefront OBJ Specifications**: Referenced by `scripts/audit_mesh.py` and `references/universal-gltf-and-engines.md`.
- **Minecraft Java & Bedrock Edition Formats**: Public block/item JSON and `minecraft:geometry` (`1.12.0`), `animations` (`1.8.0`), `animation_controllers` (`1.10.0`).
- **Yes Steve Model (YSM) Official Documentation**: [`ysm.cfpa.team/wiki`](https://ysm.cfpa.team/wiki/) and [Modrinth (`yes-steve-model`)](https://modrinth.com/mod/yes-steve-model).
- **Blockbench Official Style Guide**: [`blockbench.net/wiki/guides/minecraft-style-guide`](https://blockbench.net/wiki/guides/minecraft-style-guide/).

## 4. Non-Affiliation Disclaimer

`model-craft` is an independent open-source project. It is not affiliated with, endorsed by, or sponsored by The Khronos Group, Blender Foundation, Godot Engine, Unity Technologies, Epic Games, Mojang AB, Microsoft, Yes Steve Model / CFPA, Blockbench, or the authors of any referenced mods. All product names and trademarks belong to their respective owners.
