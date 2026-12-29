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
   - **Verified upstream**: [YesSteveModel/YesSteveModel](https://github.com/YesSteveModel/YesSteveModel), revision `9f11443f7262`, path `src/main/resources/assets/ysm/builtin/default/`. All 36 bundled files, including 14 animation files, match the corresponding upstream Git blobs. This is a subset of the upstream directory.
   - **License**: **CC0 (Creative Commons Zero)** — `metadata.license` in the [model manifest](templates/ysm-cc0-default/ysm.json) is `{"type": "CC 0"}`. The upstream `NOTICE.md` at that revision designates each model's manifest as authoritative.
   - **Upstream Authors (Preserved Attribution)**: 哥斯拉 (Model), 端木一动不动 (Animation), 甜粽子 (Animation), 星屑海螺 (Animation), 蓝玫瑰 (Texture/Model), 艾雷克亚 (Iron's Spells Animation).
2. **`templates/ysm-cc0-default-boy/`** — Official YSM Male Default Model (`default_boy`).
   - **Verified upstream**: [YesSteveModel/LgeacyYSM](https://github.com/YesSteveModel/LgeacyYSM), revision `c2578f265ee6`, path `src/main/resources/assets/yes_steve_model/custom/default_boy/`. All six bundled files, including two animation files, match the corresponding upstream Git blobs.
   - **License**: **CC0 (Creative Commons Zero)** — the upstream `README.md` at that revision explicitly covers default models ("默认模型: 采用 CC0 (Creative Commons Zero) 协议，完全开放，无任何使用限制").

**No proprietary, commercial, closed-source, or CC-BY-NC-SA third-party model assets are bundled in this repository.**

<a id="ysm-sources"></a>
### YSM source policy / YSM 示例来源

Only use existing model or animation material in public Skill examples from **official YSM templates with verified reuse terms** or **YSM models explicitly licensed under MIT for the assets in question**. Check the scope of the asset license separately from that of the mod, exporter or surrounding code. Preserve attribution and any required copyright and license notices. This policy does not authorize adding new model bundles.

For each source, record the repository, immutable revision, asset path and license evidence. Compare relative paths and Git blob IDs at that revision; describe any edits separately. If provenance is unclear, publish only the general review method and use synthetic tests. Permission to work on a model locally does not grant permission to publish its motion data, controller expressions, textures, renders or derivatives.

公开 Skill 引用现成模型或动画，只限许可已核实的 YSM 官方模板，或明确以 MIT 授权相关素材的 YSM 模型。需核对具体文件、固定版本、署名及许可范围；工具代码的 MIT 许可不自动覆盖模型和动作。项目私有动作、关键帧、控制器表达式、贴图及其改写版本留在本地。测试用独立构造的合成数据。

## 3. Public Specifications & Official References

- **Khronos glTF 2.0 & Wavefront OBJ Specifications**: Referenced by `scripts/audit_mesh.py` and `references/universal-gltf-and-engines.md`.
- **Minecraft Java & Bedrock Edition Formats**: Public block/item JSON and `minecraft:geometry` (`1.12.0`), `animations` (`1.8.0`), `animation_controllers` (`1.10.0`).
- **Yes Steve Model (YSM) Official Documentation**: [`ysm.cfpa.team/wiki`](https://ysm.cfpa.team/wiki/) and [Modrinth (`yes-steve-model`)](https://modrinth.com/mod/yes-steve-model).
- **Blockbench Official Style Guide**: [`blockbench.net/wiki/guides/minecraft-style-guide`](https://blockbench.net/wiki/guides/minecraft-style-guide/).

## 4. Non-Affiliation Disclaimer

`model-craft` is an independent open-source project. It is not affiliated with, endorsed by, or sponsored by The Khronos Group, Blender Foundation, Godot Engine, Unity Technologies, Epic Games, Mojang AB, Microsoft, Yes Steve Model / CFPA, Blockbench, or the authors of any referenced mods. All product names and trademarks belong to their respective owners.
