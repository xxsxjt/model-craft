# Changelog

All notable changes to `ysm-model-craft` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.0] - 2026-12-06

### Added
- Bilingual documentation: English primary `README.md` and Simplified Chinese `README.zh-CN.md` with top language switcher.
- Repository governance & quality infrastructure: `NOTICE.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `.gitattributes`, `.github/workflows/ci.yml`, and synthetic unit test suite (`tests/test_ysm_toolkit.py`).

## [0.2.0] - 2026-12-06

### Added
- Support for **YSM 2.3 – 2.6.5** across **Minecraft 1.20.1, 1.21.1, and 26.1.2** (Forge / Fabric / NeoForge).
- `references/animations-and-mods.md` covering vanilla conditional hand animations (including YSM 2.6.5 `lance`), `pre_parallel0..7` / `parallel0..7`, `fp_arm`, Iron's Spells, Better Combat, SlashBlade 2.3+, TaCZ, Touhou Little Maid, Immersive Melodies, ParCool, Carry On, SWEM, Create 6.x, and 2.5.0+ projectile/vehicle replacements.
- `scripts/scaffold_animations.py` non-destructive CLI scaffolder (`--iss`, `--tlm`, `--fp-arm`, `--lance`, `--combat-controller`, `--i18n`, `--all`).
- Templates: `assets/ysm_spec2_template.json`, `assets/controller_combat_template.json`, `assets/i18n_zh_cn_template.json`, and `assets/i18n_en_us_template.json`.

### Changed
- Upgraded `scripts/audit_ysm.py` with `spec: 2` reference validation, SlashBlade 4-locator completeness checks, TLM `BackpackLocator` checks, and YSM 2.6.5 semi-transparent pixel ratio warnings.
- Expanded `references/ysm-architecture.md` and `references/troubleshooting.md` for YSM 2.5/2.6 features and diagnostics.

## [0.1.0] - 2026-12-06

### Added
- Initial clean-room release of `ysm-model-craft` under GNU AGPLv3.
- Core CLI tools: `scripts/audit_ysm.py`, `scripts/render_3view.py`, `scripts/pack_ysm.py`, and `scripts/add_iss_hooks.py`.
- Core references: `SKILL.md`, `references/ysm-architecture.md`, `references/blockbench-pixel-art.md`, and `references/troubleshooting.md`.
