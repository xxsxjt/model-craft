# Changelog

All notable changes to `model-craft` (formerly `ysm-model-craft`) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-07

### Changed
- **Major Upgrade to `scripts/generate_base_rig.py`**: Rebuilt the clean-room AGPLv3 anime YSM starter rig from 78 boxy cubes to **144 sculpted cubes (97 angled, 52 bones, 512×512 crisp pixel texture)** featuring:
  - 3D layered blinkable facial rig (`RightEyeGroup`, `LeftEyeGroup`, `RightEyelid`, `LeftEyelid`, `Mouth`) with double specular highlights, curved upper eyelashes, and brows.
  - Rounded multi-facet hair crown dome, 16-strand layered bangs, 3-segment curved side-locks, 23-strand cascading S-curve back hair, and optional `--hair-tip-color` ombre/peekaboo tips.
  - Parametric style presets: `--hair-style` (`long_wavy` | `long_straight` | `shoulder_bob`), `--skirt-style` (`victorian_long` | `pleated_short` | `coat_tails`), and `--sleeve-style` (`bishop` | `fitted` | `short`).
  - Slim hourglass torso (split chest/waist UV), natural 7° A-pose arms, 16-panel curved 4-quadrant dynamic anti-clipping skirt, tapered anime legs/ankles, and 7-cube sculpted heeled shoes with instep bows.

## [1.0.0] - 2026-12-07

### Changed
- **Repository Repositioning & Rename**: Evolved `xxsxjt/ysm-model-craft` into `xxsxjt/model-craft` — a universal, cross-engine 3D modeling & asset-craft Agent Skill covering Blender / Godot 4 / Unity / Unreal / Three.js (glTF 2.0, GLB, OBJ), Minecraft 3D Blocks / Items / Entities / Bosses / VFX, and Minecraft YSM 2.3–2.6.5 while preserving 100% backward-compatible YSM script and reference paths.
- Rebuilt `SKILL.md`, `README.md`, `README.zh-CN.md`, and `NOTICE.md` around a multi-domain 3D router.

### Added
- `references/universal-3d-principles.md`: Engine-agnostic 3D engineering guide (coordinate systems & handedness, UV origins, pivot-first rigging, 4-quadrant cloth physics, texel density, luminance variance, binary cutout vs feathered VFX).
- `references/universal-gltf-and-engines.md`: `.obj` / `.gltf` / `.glb` audit guide and Blender → glTF 2.0 / Godot 4 / Unity / Three.js export checklists.
- `references/mc-entities-blocks-vfx.md`: Minecraft 3D block/item JSON discipline, 16×16 JAPPA pixel standards, Boss/entity pivot trees, `ModelPart` anti-inward-knee stance, feathered VFX, anti-spam particles, and Vanilla+ GUI design.
- `scripts/audit_mesh.py`: Zero-dependency (Python stdlib) `.obj` / `.gltf` / `.glb` mesh auditor checking triangle counts, degenerate triangles, bounding box & ground alignment (`min_y`), missing UVs/normals, negative node scales, and external buffer/image URIs.
- `scripts/audit_mc_json.py`: Zero-dependency (Python stdlib) Minecraft 3D block/item JSON auditor catching `uv_aspect_squash`, `multi_part_single_texture`, unresolved `#texture` aliases, invalid Java rotation angles, and out-of-bounds coordinates.
- `tests/test_universal_auditors.py`: Unit test suite covering `audit_mesh.py` and `audit_mc_json.py`.

## [0.5.0] - 2026-12-06

### Added
- Standalone WebGL YSM 3D & in-game Minecraft shader previewer (`viewer/index.html`) with native Bedrock coordinates, 1:1 auto-fit bounding-box framing, 6 Minecraft shader presets, Per-Face `mirror: true` black-shadow simulation, `ysmGlow` emissive bloom, and bone toggles.
- Dynamic 4-quadrant anti-clipping skirt physics (`OuterSkirt_Front` / `OuterSkirt_Back` / `OuterSkirt_Left` / `OuterSkirt_Right`) driven by `query.ground_speed`, `query.modified_distance_moved`, `query.is_riding`, and `query.is_sneaking` in `generate_base_rig.py` and `scaffold_animations.py`.

### Changed
- Eliminated mid-back hair gaps and softened hair texture shading into silky broad volume gradients in `scripts/generate_base_rig.py`.

## [0.4.0] - 2026-12-06

### Added
- `scripts/generate_base_rig.py`: 100% original AGPLv3 parametric anime YSM `spec: 2` starter rig generator (43 bones, 77 sculpted cubes with 2-stage angled A-line skirt, layered bangs/side-locks/cascading back hair, inner safety shorts, all standard YSM 2.3–2.6.5 locators including SlashBlade 4-locator set, TaCZ, and TLM `BackpackLocator`, plus customizable 256×256 crisp pixel texture).
- Full 12-module coverage in `scripts/scaffold_animations.py --all`: added `--vanilla`, `--tac`, `--parcool`, `--carryon`, `--swem`, `--im` (`immersive_melodies`), and `--slashblade` alongside `--iss`, `--tlm`, `--fp-arm`, `--lance`, `--combat-controller`, and `--i18n` (135 animations total).
- Dangling animation-controller reference check and geometry complexity warnings in `scripts/audit_ysm.py`.

### Fixed
- Aligned `assets/ysm_spec2_template.json`, `scripts/scaffold_animations.py`, and `scripts/audit_ysm.py` to canonical YSM 2.6.5 manifest slot keys (`irons_spell_books` and `immersive_melodies`).
- Fixed dangling controller references by automatically scaffolding `idle_alt_1`, `idle_alt_2`, `swing_hand`, and `swing_offhand` whenever `--combat-controller` is enabled.

## [0.3.0] - 2026-12-06

### Added
- Bilingual documentation: English primary `README.md` and Simplified Chinese `README.zh-CN.md` with top language switcher.
- Repository governance & quality infrastructure: `NOTICE.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `.gitattributes`, `.github/workflows/ci.yml`, and synthetic unit test suite (`tests/test_ysm_toolkit.py`).

## [0.2.0] - 2026-12-06

### Added
- Support for **YSM 2.3 – 2.6.5** across **Minecraft 1.20.1, 1.21.1, and 26.1.2** (Forge / Fabric / NeoForge).
- `references/animations-and-mods.md`, `scripts/scaffold_animations.py`, and `spec: 2` / controller / i18n templates.

## [0.1.0] - 2026-12-06

### Added
- Initial clean-room release of `ysm-model-craft` under GNU AGPLv3.
