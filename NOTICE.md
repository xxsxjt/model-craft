# NOTICE & Attribution

This file documents the provenance of `xxsxjt/model-craft` (formerly `xxsxjt/ysm-model-craft`).

## 1. Original implementation (GNU AGPLv3)

The project's original scripts, documentation, WebGL viewer and JSON scaffolds are released under the [GNU Affero General Public License v3.0](LICENSE). This includes the universal and Minecraft tools, the root CLI compatibility entry points and the [YSM sub-skill](skills/ysm/SKILL.md).

<a id="ysm-sources"></a>
## 2. YSM source policy / YSM 示例来源

The two bundled [official YSM templates](skills/ysm/templates/) are CC0. See the [YSM notice](skills/ysm/NOTICE.md) for the pinned revisions, per-model license evidence and original authors. Keep that notice with the sub-skill.

Existing material in public examples must come from verified official YSM templates or YSM models explicitly licensed under MIT for the relevant assets. See the [complete source policy](skills/ysm/NOTICE.md#ysm-sources). This does not authorize adding new model bundles.

现成示例仅限许可已核实的 YSM 官方模板，或明确以 MIT 授权相应模型与动作素材的 YSM 模型。私有素材及其派生内容不得公开。

## 3. Public specifications and official references

- **Khronos glTF 2.0 & Wavefront OBJ Specifications**: Referenced by `scripts/audit_mesh.py` and `references/universal-gltf-and-engines.md`.
- **Minecraft Java & Bedrock Edition Formats**: Public block/item JSON and `minecraft:geometry` (`1.12.0`), `animations` (`1.8.0`), `animation_controllers` (`1.10.0`).
- **Yes Steve Model (YSM) Official Documentation**: [`ysm.cfpa.team/wiki`](https://ysm.cfpa.team/wiki/) and [Modrinth (`yes-steve-model`)](https://modrinth.com/mod/yes-steve-model).
- **Blockbench Official Style Guide**: [`blockbench.net/wiki/guides/minecraft-style-guide`](https://blockbench.net/wiki/guides/minecraft-style-guide/).

## 4. Non-Affiliation Disclaimer

`model-craft` is an independent open-source project. It is not affiliated with, endorsed by, or sponsored by The Khronos Group, Blender Foundation, Godot Engine, Unity Technologies, Epic Games, Mojang AB, Microsoft, Yes Steve Model / CFPA, Blockbench, or the authors of any referenced mods. All product names and trademarks belong to their respective owners.
