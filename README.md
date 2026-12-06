# ysm-model-craft

[English](README.md) | [简体中文](README.zh-CN.md)

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](./LICENSE)
[![YSM](https://img.shields.io/badge/YSM-2.3%20--%202.6.5-brightgreen.svg)](https://ysm.cfpa.team/wiki/)
[![Minecraft](https://img.shields.io/badge/Minecraft-1.20.1%20%7C%201.21.1%20%7C%2026.1.2-orange.svg)](https://modrinth.com/mod/yes-steve-model)

An AI Agent Skill and CLI engineering toolkit for creating, refining, auditing, animating, and packaging **Minecraft Yes Steve Model (YSM 2.3 – 2.6.5)** character models across **Minecraft 1.20.1, 1.21.1, and 26.1.2** (**Forge / Fabric / NeoForge**).

Licensed under **GNU AGPLv3** (see [LICENSE](./LICENSE)). For originality, public specification references, and third-party asset boundaries, see [NOTICE.md](./NOTICE.md).

## Version & Animation Support Matrix

| Category | Coverage |
| --- | --- |
| **Minecraft / YSM** | MC `1.20.1` / `1.21.1` / `26.1.2`; YSM `2.3.x` / `2.4.x` / `2.5.x` / `2.6.5` (incl. Android / Linux client & rendering guidelines) |
| **Modern `spec: 2` Features** | `fp_arm` first-person animations, `lang/` i18n (2.5.0+), `functions/*.molang` custom scripts, `projectiles` / `vehicles` entity replacements, Opus streaming audio, animation controllers, `gui_no_lighting`, `all_cutout`, `merge_multiline_expr` (2.6.4+) |
| **Vanilla & Conditional Actions** | `main`, `pre_parallel0..7` / `parallel0..7`, `arm` (`eat` / `drink` / `shield` / `block` / `bow` / `spear` / `lance` [2.6.5+]), `SwordItem` dual-state weapon replacement, unlimited wheel animations (`extra`) |
| **Ecosystem Mod Integrations** | Iron's Spells (`iss` 19 hooks + `ctrl.iss_animation`), Better Combat (`ctrl.bcombat_attack_animation`), SlashBlade / Resharpened (`slashblade` + 4-locator check), TaCZ (`tac` + `ctrl.tac_fire_mode`), Touhou Little Maid (`tlm` 12 actions + `chair$<id>` + `BackpackLocator`), Immersive Melodies (`im` 11 instruments + `ctrl.im_*`), ParCool, Carry On, SWEM, Create 6.x |

## Repository Layout

```text
ysm-model-craft/
├── SKILL.md                                # Agent Skill entrypoint (trigger & workflow spec)
├── README.md                               # English documentation
├── README.zh-CN.md                         # Simplified Chinese documentation
├── LICENSE                                 # GNU Affero General Public License v3.0
├── NOTICE.md                               # Original authorship, public spec attribution & asset policy
├── CHANGELOG.md                            # Release history
├── CONTRIBUTING.md                         # Contribution & clean-room guidelines
├── SECURITY.md                             # Security & CLI safety guarantees
├── .github/workflows/ci.yml                # GitHub Actions CI (syntax + synthetic unit tests)
├── scripts/
│   ├── generate_base_rig.py                # 100% original AGPLv3 parametric anime base-rig generator (43 bones, 77 sculpted cubes, all locators, 256x256 texture)
│   ├── audit_ysm.py                        # Integrity auditor & auto-fixer (orphans, Per-Face UV mirror shadows, invisible swords, semi-alpha FPS warning, SlashBlade/TLM locators, spec: 2 ref checks)
│   ├── scaffold_animations.py              # Non-destructive CLI scaffolder (--iss / --tlm / --fp-arm / --lance / --combat-controller / --i18n / --all)
│   ├── add_iss_hooks.py                    # Dedicated Iron's Spells 19-hook generator
│   ├── render_3view.py                     # Exact Bedrock 0°/90°/180° orthographic 3-view + audit crop renderer
│   └── pack_ysm.py                         # Validated, non-overwriting YSM .zip packager
├── references/
│   ├── ysm-architecture.md                 # YSM 2.3–2.6.5 version matrix, spec: 2 schema, locators, properties, i18n & Molang
│   ├── animations-and-mods.md              # Controllers, vanilla actions, first-person arms, projectiles/vehicles & mod integrations
│   ├── blockbench-pixel-art.md             # Front-view priority, incremental locking, unified texel density & drape math
│   └── troubleshooting.md                  # In-game diagnostics (single-side black shadow, invisible sword, SlashBlade fallback, 2.5+ keyframe rules, 2.6.5 semi-alpha FPS)
├── assets/
│   ├── ysm_spec2_template.json             # Modern YSM 2.5/2.6 spec: 2 manifest template
│   ├── wheel_buttons_template.json         # Modular wheel switches (checkbox / radio) template
│   ├── controller_combat_template.json     # Random idle + Better Combat animation controller template
│   ├── iss_19_hooks_template.json          # ISS casting animation JSON skeleton
│   ├── i18n_zh_cn_template.json            # YSM 2.5+ zh_cn i18n template
│   └── i18n_en_us_template.json            # YSM 2.5+ en_us i18n template
└── tests/
    └── test_ysm_toolkit.py                 # Synthetic unit test suite
```

## Quick Start (CLI)

Requirements: Python 3.10+, `numpy`, `Pillow`.

```bash
# 0. Start a brand-new anime YSM character with all 12 official animation modules
python3 scripts/generate_base_rig.py my_character --name "My Character" --hair-color "#eef2f9" --outfit-primary "#b81d38" --with-all-animations

# 1. Audit a YSM .zip or unpacked directory (and auto-fix Per-Face UV mirror shadows)
python3 scripts/audit_ysm.py path/to/model.zip
python3 scripts/audit_ysm.py path/to/unpacked_pack --fix

# 2. Non-destructively scaffold animations, controllers & i18n
python3 scripts/scaffold_animations.py path/to/unpacked_pack \
  --iss --tlm --fp-arm --lance --combat-controller --i18n \
  --draw-bone CustomWeapon --hide-bone BackStaff

# 3. Render exact 0°/90°/180° orthographic 3-view + upper/lower audit crops
python3 scripts/render_3view.py \
  path/to/pack/models/main.json \
  path/to/pack/textures/default.png \
  preview_3view.png \
  --title "Character Name" \
  --audit-crops ./audit_crops

# 4. Validate and safely pack without overwriting previous releases
python3 scripts/pack_ysm.py path/to/unpacked_pack output/Character_YSM.zip --auto-fix
```

## Running Tests

```bash
python3 -m py_compile scripts/*.py tests/*.py
python3 -m unittest discover -s tests -v
```

## Governance & Attribution

- [NOTICE.md](./NOTICE.md) — Clean-room authorship statement, official YSM/Bedrock/Blockbench references, and third-party asset compliance
- [CONTRIBUTING.md](./CONTRIBUTING.md) — Synthetic-fixture testing & contribution workflow
- [SECURITY.md](./SECURITY.md) — Scope & safe non-destructive CLI guarantees
- [CHANGELOG.md](./CHANGELOG.md) — Version history
