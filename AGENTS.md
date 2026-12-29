# Model Craft · maintainer guide / 维护入口

Use this file when **changing the repository**. To **make an asset**, follow [SKILL.md](SKILL.md) or the [YSM sub-skill](skills/ysm/SKILL.md). These instructions work with any coding agent; no preferred model, editor, or private configuration is required.

## Start with the change

1. Read the request, `git status --short --branch` and the relevant row below. Keep existing edits intact. Reproduce a bug with a synthetic example before changing behavior.
2. Use the smallest applicable rule. Preserve user constraints, formats and existing CLI names. Sample rigs are choices, not requirements. Never suppress an audit finding to make a sample pass.
3. Match the repository's bilingual public documentation. Keep detailed procedures in one reference and link to it rather than copying it into every entry point.
4. Before transferring a YSM example or motion into the Skill, check the [source policy](skills/ysm/NOTICE.md#ysm-sources). Keep private assets and their derived tracks out of examples, fixtures and generators. Document the general check instead.
5. Keep `skills/ysm/` usable without a parent checkout. Edit the implementations there; root YSM scripts are compatibility entry points. Keep the shared receipt implementation standard-library only. Preserve the root CLI, import paths and exit codes.

| Change | Primary files | Check |
| --- | --- | --- |
| Routing, quick start or CLI flags | `SKILL.md`, `skills/ysm/SKILL.md`, both READMEs, affected parser | `tests/test_repository.py`; run the documented commands on a fresh fixture |
| OBJ / glTF / GLB | `scripts/audit_mesh.py`, `references/universal-gltf-and-engines.md` | `tests/test_universal_auditors.py` |
| Minecraft JSON / UV | `scripts/audit_mc_json.py`, `references/mc-entities-blocks-vfx.md` | Include a legitimate face and a defective face |
| YSM rigs, animation, controllers and poses | `skills/ysm/scripts/audit_ysm.py`, generator/scaffold scripts, `skills/ysm/references/ysm-three-view-review.md` | `tests/test_ysm_toolkit.py`; distinguish main and arm tracks |
| Receipts and packaging | `skills/ysm/scripts/delivery.py`, `skills/ysm/scripts/pack_ysm.py`, `references/delivery.md` | `tests/test_delivery.py`; test stale input, failed writes and prior-file preservation |
| Installed YSM packs | `skills/ysm/scripts/update_ysm.py`, `skills/ysm/references/delivery.md` | `tests/test_update_ysm.py`; use synthetic instances for replacement, rollback and readback |
| Browser preview | `skills/ysm/viewer/index.html` | Describe actual manual coverage separately; CLI tests do not exercise WebGL |

## Before handing off

- From the repository root install `python -m pip install -r requirements.txt` in a virtual environment. Run **`python -m unittest discover -s tests -v`**. CI uses the same command. Also run `git diff --check`, review the staged diff and verify no local artifacts are included.
- Keep core mesh, Minecraft JSON and delivery utilities standard-library only. Tests use temporary synthetic files. Do not change or package private assets, render outputs, credentials, local paths or personal logs. Preserve attribution under [NOTICE.md](NOTICE.md).
- For behavior changes, add a regression test, update [CHANGELOG.md](CHANGELOG.md) under **Unreleased**, and follow [CONTRIBUTING.md](CONTRIBUTING.md). No automatic version bump, tag or release.
- Report **what changed / commands and results / untested scenarios / next step**. State whether an asset was checked structurally, rendered offline, or tested in its target engine. Record warnings and exceptions, not just a pass count.

中文速记：做资产读 `SKILL.md`，改仓库按上表找到入口。示例不是硬性选型；以用户约束和运行时实测为准。先保留基线，再用合成数据验证；同步中英文说明和变更日志。交接注明已验证、未验证与回滚点。
