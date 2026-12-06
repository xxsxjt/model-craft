# Changelog

All notable changes to `ysm-model-craft` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
