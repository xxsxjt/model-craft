---
name: ysm
description: "Create, refine, audit, render, package or update Minecraft Yes Steve Model (YSM) characters. Use for ysm.json, Bedrock rigs, Blockbench three-view work, first-person arms, Molang controllers, mod hooks, selection poses, hair and cloth motion, clipping and verified ZIP installs. 适用于 YSM 角色建模、三视图、选人动作、物理与穿模排查、打包及实例更新。"
license: GNU AGPLv3 (see LICENSE; official templates are CC0, see NOTICE.md)
---
# YSM · Yes Steve Model

Use this directory as the skill root, either inside Model Craft or on its own. Resolve all paths below from here. Use Python 3.9+ in a virtual environment. For ordinary Minecraft block/item JSON, use Model Craft's Minecraft workflow instead.

## Choose a workflow / 按任务查阅

| Task | Reference | Action |
| --- | --- | --- |
| New character / 新角色 | [Pack architecture](references/ysm-architecture.md) · [Blockbench pixel art](references/blockbench-pixel-art.md) | Confirm runtime, scale, proportions, asymmetries, texture density and required locators. Build an original rig, work from an authorized one, or try `scripts/generate_base_rig.py` in a new directory. |
| Existing rig / 三视图精修 | [Three-view review](references/ysm-three-view-review.md) · [Troubleshooting](references/troubleshooting.md) | Audit first. Preserve a versioned original and list protected parts. Resolve conflicting views from the front, use side/back for depth, then compare at matched scale with one rubric. |
| Animations / 控制器与模组联动 | [Channels and integrations](references/animations-and-mods.md) | Inspect the manifest, active controllers and separate main/arm bone sets. Use `scripts/scaffold_animations.py` for selected modules or `scripts/add_iss_hooks.py` for spell hooks on a working copy. Check existing bindings after merging. |
| Poses / 选人、眉眼、发束与持物 | [Selection and motion](references/ysm-three-view-review.md#selection-and-motion) | Compare the actual selection loop with idle. Check blink layers, hair continuity, props, hand contact, first-person poses and screen occlusion. |
| Cast / 系列精度与穿模 | [Coverage and clipping](references/ysm-three-view-review.md#cast-and-clipping) | Compare the approved packs at the same viewing distance. Test seams, clearance and visibility separately through motions and transitions. Distinguish inherited issues from new ones. |
| Delivery / 验收、打包与实例更新 | [Receipts and updates](references/delivery.md#ysm-updates) | Verify the final ZIP and external evidence. For an authorized instance update use `scripts/update_ysm.py` with exact old-to-new mappings and external backups. |

## Example / 从合成示例到交付

Run from this directory with **unused** output paths. For existing work skip generation, substitute the versioned working copy and read its actual model and texture paths from `ysm.json`. Adapt output paths to a separate project directory for real work.

```bash
python3 -m pip install -r requirements.txt
python3 scripts/generate_base_rig.py ./my_pack --name "Aria" --hair-color "#d8a86a" --outfit-primary "#2a3550" --with-all-animations
python3 scripts/audit_ysm.py ./my_pack
# Finish repairs on the copy and repeat the read-only audit before rendering.
python3 scripts/render_3view.py ./my_pack/models/main.json ./my_pack/textures/default.png ./aria_3view.png --audit-crops ./crops
# Review the views and sampled motion before packing the exact reviewed files.
python3 scripts/pack_ysm.py ./my_pack ./Aria_v1.zip
python3 scripts/delivery.py record ./my_pack ./review.json --ysm --zip ./Aria_v1.zip --evidence ./aria_3view.png ./crops
python3 scripts/delivery.py verify ./my_pack ./review.json --ysm --zip ./Aria_v1.zip --evidence ./aria_3view.png ./crops
```

- Require zero audit errors and inspect warnings. For per-face UV mirroring or other repairs use `audit_ysm.py --fix` only on an unpacked working copy. Repeat affected checks, renders and receipts after changes. Never auto-fix while packing reviewed inputs.
- Inspect front, side and back, then sample actions, first-person arms and transitions. A static box overlap alone does not prove visible clipping. The optional [WebGL viewer](viewer/index.html) loads scripts from CDNs. Report file checks, offline views, installation and actual client testing separately.
- Honor preview-only requests. If the project already specifies automatic replacement and an exact target, complete backup, replacement and readback in the same delivery after verification. Confirm retired filenames, including when the new ZIP name differs.

## Sources / 素材边界

The JSON scaffolds in [assets/](assets/) are original starter data. The optional [female reference](templates/ysm-cc0-default/) has unresolved animation tracks under the current auditor; the [male reference](templates/ysm-cc0-default-boy/) uses a legacy layout without `ysm.json`. Neither is an acceptance fixture.

For existing material in public examples, use only verified official YSM templates or YSM assets explicitly covered by MIT. Follow the [source policy and credits](NOTICE.md#ysm-sources). Keep private rigs, motion data, expressions and derivatives local. Use synthetic regression fixtures.

中文：进入本目录即可独立使用。已有角色先留存版本、只读审计，改后复核三视图与动作，再打包并核对清单。公开示例只引用许可已核实的官方模板或明确授权相应素材的 MIT 模型；私有项目只总结检查方法。
