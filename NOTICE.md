# NOTICE & Attribution

This file documents the provenance of all files in `xxsxjt/ysm-model-craft`, distinguishes original implementations from public technical specifications, and clarifies third-party asset compliance.

## 1. Original Implementation

All source code, documentation, and scaffold templates in this repository are **originally authored** for this project and released under the **GNU Affero General Public License v3.0 (GNU AGPLv3)** (see [LICENSE](./LICENSE)):

- **CLI Scripts (`scripts/`)**: `audit_ysm.py`, `scaffold_animations.py`, `add_iss_hooks.py`, `render_3view.py`, and `pack_ysm.py` are original Python implementations built solely on the Python standard library, `numpy`, and `Pillow`.
- **Workflow & Engineering Docs (`SKILL.md`, `README.md`, `references/`)**: Original workflow guides, architectural summaries, and troubleshooting notes written from hands-on modeling and debugging experience.
- **Minimal JSON Scaffolds (`assets/`)**: Original clean-room JSON skeletons and placeholder pose keyframes created solely to demonstrate valid schema structure.

**No third-party source code, commercial model templates, character geometry, textures, audio files, or third-party animation files are copied, bundled, or derived in this repository.**

## 2. Public Specifications & Official References

This toolkit implements compatibility with public file formats and officially documented interoperability interfaces:

- **Yes Steve Model (YSM) Official Documentation**: [`ysm.cfpa.team/wiki`](https://ysm.cfpa.team/wiki/) and official release changelogs on [Modrinth (`yes-steve-model`)](https://modrinth.com/mod/yes-steve-model) — referenced for public `ysm.json` (`spec: 2`) schema fields, standard locator bone names (`Head`, `RightHandLocator`, `BladeLocator`, `SheathLocator`, `BackpackLocator`, etc.), animation controller channel names, and Molang variable/function names.
- **Minecraft Bedrock Edition Format**: Public `minecraft:geometry` (`1.12.0`), `animations` (`1.8.0`), and `animation_controllers` (`1.10.0`) JSON structures.
- **Blockbench Official Style Guide**: [`blockbench.net/wiki/guides/minecraft-style-guide`](https://blockbench.net/wiki/guides/minecraft-style-guide/) — referenced for general Minecraft voxel/pixel-art proportions and color-ramp conventions.
- **Ecosystem Mod Interoperability Identifiers**: Animation file slot names and hook identifiers for third-party Minecraft mods (Iron's Spells 'n Spellbooks, Better Combat, SlashBlade, TaCZ, Touhou Little Maid, Immersive Melodies, ParCool, Carry On, SWEM, Create) are referenced strictly as public interface names required for runtime compatibility. All generated pose values in `scripts/scaffold_animations.py` and `scripts/add_iss_hooks.py` are minimal original placeholder rotations, not copied from external mods or model packs.

## 3. Third-Party Model & Texture Assets (User Responsibility)

This repository distributes **tools and workflows only**—it does not distribute any character models or textures.

When you use these scripts to audit, modify, or package a YSM model:
- Ensure you own or have explicit permission/license to modify and redistribute all input geometry, textures, sounds, and animations.
- Do not copy or redistribute proprietary/closed-source third-party model assets without authorization from their respective creators.

## 4. Non-Affiliation Disclaimer

`ysm-model-craft` is an independent open-source project. It is not affiliated with, endorsed by, or sponsored by Mojang AB, Microsoft, Yes Steve Model / CFPA, Blockbench, or the authors of any referenced Minecraft mods. All product names and trademarks belong to their respective owners.
