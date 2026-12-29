# Changelog

All notable changes to `model-craft` (formerly `ysm-model-craft`) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- [YSM sub-skill](skills/ysm/SKILL.md) with a standalone entry point, Python requirements, license and source notice.
- [Cast and clipping review](skills/ysm/references/ysm-three-view-review.md#cast-and-clipping): compare pixel scale, verify garment seams and moving attachments, and record visibility and contact coverage per motion.
- [YSM example sourcing rules and pinned official template references](skills/ysm/NOTICE.md#ysm-sources), with asset-level licensing and attribution checks.
- [YSM selection and motion review](skills/ysm/references/ysm-three-view-review.md#selection-and-motion) for per-character baselines, eye layers, blinks, projected hair occlusion, attachments and held props.
- [Verified YSM instance updates](skills/ysm/references/delivery.md#ysm-updates) with `skills/ysm/scripts/update_ysm.py`: plan exact ZIP replacements, back up the batch, handle renamed packs, roll back failed switches and check the installed copies.
- A model-neutral maintainer guide, bilingual quick starts, pull request checklist and cross-platform CI for the synthetic tests and documentation contracts.
- Standard-library `delivery.py record|verify` for external SHA-256 receipts covering runtime files, review evidence and optional ZIPs. See [the delivery checklist](references/delivery.md).

### Changed
- YSM guides, assets, official templates, viewer and tools now live under `skills/ysm/`. Use that prefix for new paths from the repository root. Existing `scripts/` commands and imports remain available in a full checkout; both entry points share the same receipt implementation.
- Bundled rigs are optional references. The example uses a generated candidate, checks exported dial orientation, and separates repairs from final rendering and packing.
- YSM packaging now requires a directory and an external `.zip` destination. It verifies the staged archive and re-audits its contents before publishing. Existing `--auto-fix` and `--force` flags remain opt-in.

### Fixed
- The YSM hat warning now prints static same-bone overlap counts and example cube pairs instead of inferring a jagged rim from two angles alone. The Python warning strings used by existing receipts are preserved.
- Missing secondary YSM textures, empty skeletons, invalid OBJ indices and glTF meshes without primitives no longer pass silently. Minecraft JSON UV warnings account for face rotation and identify sample faces.

## [1.4.0] - 2026-12-15

### Added
- **YSM Three-View Refinement & Animation Review**: Added a repeatable existing-character workflow for front-priority reference reconciliation, protected lists, comparable orthographic renders, version-likeness scoring, animation/first-person sampling, and honest offline-vs-game verification records.
- **Animation Bone-Track Audit**: `scripts/audit_ysm.py` now flags animation tracks targeting bones absent from the applicable main or first-person arm model.
- Added a synthetic regression test for a dangling animation bone track.

## [1.3.0] - 2026-12-07

### Added
- **Hard Craftsmanship Quality Gates in `scripts/audit_ysm.py`**: Automatically detects rigid single-slab long skirts (`>11.5u` without a hinged `_Lower` child bone), blocky rectangular shoe bricks, and `0°+45°` jagged intersecting hat cubes.
- **Anti-Regression Playbook in `references/troubleshooting.md`**: Codified 2-tier articulated lace-cutout skirts, `HairBack`→`LongBackHair` directional-lighting luminance compensation, sculpted low-cut loafer rules, clean stepped hats, and mandatory 300% 4-part zoom self-audits.

## [1.2.0] - 2026-12-07

### Added
- **Official CC0 Public Domain YSM Base Templates (`templates/`)**:
  - `templates/ysm-cc0-default/`: Official YSM 2.6.5 `spec: 2` Female Default Model (`CC 0` from `YesSteveModel/YesSteveModel`, 64 bones, 172 cubes, ~42-unit anime proportions, 128×128 crisp pixel texture, all 14 hand-crafted official YSM 2.6.5 animation modules including `main`, `arm`, `iss`, `slashblade`, `tac`, `parcool`, `tlm`, `swem`, `im`, `carryon`, `extra`, `fp.arm`, `arrow`, `boat`, plus projectile & vehicle models).
  - `templates/ysm-cc0-default-boy/`: Official YSM Male Default Model (`CC 0` from `YesSteveModel/LgeacyYSM`).
- Updated `SKILL.md`, `NOTICE.md`, `README.md`, and `README.zh-CN.md` to document the CC0 templates as the primary starting point for new YSM characters with full upstream author attribution.

## [1.1.0] - 2026-12-07

### Changed
- Upgraded `scripts/generate_base_rig.py` to a 144-cube / 52-bone procedural starter rig with 3D layered blinkable face, rounded hair crown, parametric `--hair-style`/`--skirt-style`/`--sleeve-style` presets, and 16-panel dynamic skirt (kept as a lightweight parametric test/scaffolding tool alongside the new official CC0 templates).

## [1.0.0] - 2026-12-07

### Changed
- **Repository Repositioning & Rename**: Evolved `xxsxjt/ysm-model-craft` into `xxsxjt/model-craft` — a universal, cross-engine 3D modeling & asset-craft Agent Skill covering Blender / Godot 4 / Unity / Unreal / Three.js (glTF 2.0, GLB, OBJ), Minecraft 3D Blocks / Items / Entities / Bosses / VFX, and Minecraft YSM 2.3–2.6.5.
- Added `references/universal-3d-principles.md`, `references/universal-gltf-and-engines.md`, `references/mc-entities-blocks-vfx.md`, `scripts/audit_mesh.py`, `scripts/audit_mc_json.py`, and `tests/test_universal_auditors.py`.

## [0.5.0] - 2026-12-06
- Added standalone WebGL YSM 3D & in-game Minecraft shader previewer (`viewer/index.html`) and dynamic 4-quadrant anti-clipping skirt physics.

## [0.1.0 – 0.4.0] - 2026-12-06
- Initial GNU AGPLv3 release, YSM 2.3–2.6.5 support, 12-module animation scaffolder, bilingual docs, and unit test suite.
