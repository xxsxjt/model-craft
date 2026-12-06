# ysm-model-craft

[English](README.md) | [简体中文](README.zh-CN.md)

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](./LICENSE)
[![YSM](https://img.shields.io/badge/YSM-2.3%20--%202.6.5-brightgreen.svg)](https://ysm.cfpa.team/wiki/)
[![Minecraft](https://img.shields.io/badge/Minecraft-1.20.1%20%7C%201.21.1%20%7C%2026.1.2-orange.svg)](https://modrinth.com/mod/yes-steve-model)

**Minecraft Yes Steve Model (YSM 2.3 – 2.6.5 | MC 1.20.1 / 1.21.1 / 26.1.2)** 角色模型制作、增量精修、多模组动作脚手架、自动化校验与打包的 AI Agent Skill 工程仓库。

> 遵循 **GNU AGPLv3** 开源协议（详见 [LICENSE](./LICENSE)）。支持 **Forge / Fabric / NeoForge** 多平台与 **YSM `spec: 2`** 现代模型包规范。原创声明、公开规范来源与第三方资产合规边界请参阅 [NOTICE.md](./NOTICE.md)。

## 版本与动作支持矩阵

| 类别 | 覆盖范围 |
| --- | --- |
| **Minecraft / YSM 版本** | MC `1.20.1` / `1.21.1` / `26.1.2`；YSM `2.3.x` / `2.4.x` / `2.5.x` / `2.6.5`（含 Android / Linux 客户端与性能规范） |
| **核心与高版本特性** | `spec: 2` 清单、第一人称手臂动画 (`fp_arm`)、多语言 (`lang/` i18n)、自定义函数 (`functions/*.molang`)、弹射物/载具替换 (`projectiles`/`vehicles`)、Opus 流式音效、动画控制器、`gui_no_lighting`、`all_cutout`、`merge_multiline_expr` |
| **原版与条件动作** | `main` / `pre_parallel0..7` / `parallel0..7` / `arm` (`eat`/`drink`/`shield`/`block`/`bow`/`spear`/`lance` [2.6.5+]) / `SwordItem` 双态替换 / 无限轮盘动画 (`extra`) |
| **模组动作联动** | Iron's Spells (`iss` 19 组施法 + `ctrl.iss_animation`)、Better Combat (`ctrl.bcombat_attack_animation`)、拔刀剑/重锋 (`slashblade` + 4 定位组校验)、TaCZ (`tac` + `ctrl.tac_fire_mode`)、车万女仆 (`tlm` 12 组动作 + `chair$<id>` + `BackpackLocator`)、Immersive Melodies (`im` 11 乐器 + `ctrl.im_*`)、ParCool、Carry On、SWEM、Create 6.x |

## 目录结构

```text
ysm-model-craft/
├── SKILL.md                                # Agent Skill 入口规范（触发条件与端到端工作流）
├── README.md                               # 英文主说明文档
├── README.zh-CN.md                         # 简体中文说明文档
├── LICENSE                                 # GNU Affero General Public License v3.0
├── NOTICE.md                               # 原创声明、公开规范来源与第三方资产合规边界
├── CHANGELOG.md                            # 版本变更日志
├── CONTRIBUTING.md                         # 贡献规范与洁净室约束
├── SECURITY.md                             # 安全政策与 CLI 非破坏性保障
├── .github/workflows/ci.yml                # GitHub Actions 持续集成（语法检查 + 合成单元测试）
├── scripts/
│   ├── generate_base_rig.py                # 100% 原创开源（AGPLv3）参数化二次元素体生成器（43 骨骼 / 77 方块 / 全定位组 / 256x256 贴图）
│   ├── audit_ysm.py                        # 完整性校验与自动修复（孤立骨骼、Per-Face UV mirror 黑影、持剑隐身、半透明性能警告、拔刀剑/女仆定位组与 2.5+ 资源引用校验）
│   ├── scaffold_animations.py              # 一键生成并注册多模组动作、动画控制器与多语言（--iss / --tlm / --fp-arm / --lance / --combat-controller / --i18n / --all）
│   ├── add_iss_hooks.py                    # 专项生成 Iron's Spells (ISS) 19 组标准施法动画钩子
│   ├── render_3view.py                     # Bedrock 精确正交三视图（0°/90°/180°）与局部特写自检渲染器
│   └── pack_ysm.py                         # 强制校验且防覆盖旧版的 YSM 安全打包工具
├── references/
│   ├── ysm-architecture.md                 # YSM 2.3–2.6.5 版本矩阵、spec: 2 结构、定位组、properties、i18n 与 Molang 速查
│   ├── animations-and-mods.md              # 动画控制器通道、原版条件动作、第一人称、弹射物/载具与全生态模组联动详解
│   ├── blockbench-pixel-art.md             # 正视图优先拆图、防负优化锁定、统一像素粒度与重力垂坠裙摆数学
│   └── troubleshooting.md                  # 实机高频排错手册（单侧法线黑影、持剑隐身、太刀反向、拔刀剑 4 定位组、2.5+ 粒子音效限制、2.6.5 半透明掉帧等）
├── assets/
│   ├── ysm_spec2_template.json             # YSM 2.5/2.6 完整 spec: 2 清单模板
│   ├── wheel_buttons_template.json         # 轮盘多开关（checkbox / radio）配置模板
│   ├── controller_combat_template.json     # 随机待机 + Better Combat 条件切换动画控制器模板
│   ├── iss_19_hooks_template.json          # ISS 施法动画 JSON 结构示例
│   ├── i18n_zh_cn_template.json            # YSM 2.5+ 中文多语言模板
│   └── i18n_en_us_template.json            # YSM 2.5+ 英文多语言模板
└── tests/
    └── test_ysm_toolkit.py                 # 合成单元测试集
```

## 快速使用（CLI 工具）

环境要求：Python 3.10+、`numpy`、`Pillow`。

```bash
# 0. 一键生成二次元素体并自动补齐全部 12 类官方动作模块
python3 scripts/generate_base_rig.py my_character --name "My Character" --hair-color "#eef2f9" --outfit-primary "#b81d38" --with-all-animations

# 1. 校验并自动修复 YSM 模型（覆盖 2.3 – 2.6.5 规范）
python3 scripts/audit_ysm.py path/to/model.zip
python3 scripts/audit_ysm.py path/to/unpacked_pack --fix

# 2. 一键非破坏式补齐多模组动作、控制器与多语言
python3 scripts/scaffold_animations.py path/to/unpacked_pack \
  --iss --tlm --fp-arm --lance --combat-controller --i18n \
  --draw-bone CustomWeapon --hide-bone BackStaff

# 3. 渲染精确正交三视图 + 上下半身自检裁切
python3 scripts/render_3view.py \
  path/to/pack/models/main.json \
  path/to/pack/textures/default.png \
  preview_3view.png \
  --title "Character Name" \
  --audit-crops ./audit_crops

# 4. 校验通过后安全打包（默认拒绝覆盖旧版）
python3 scripts/pack_ysm.py path/to/unpacked_pack output/Character_YSM.zip --auto-fix
```

## 运行测试

```bash
python3 -m py_compile scripts/*.py tests/*.py
python3 -m unittest discover -s tests -v
```

## 治理与合规入口

- [NOTICE.md](./NOTICE.md) — 原创声明、YSM/Bedrock/Blockbench 公开规范来源与第三方资产合规边界
- [CONTRIBUTING.md](./CONTRIBUTING.md) — 贡献规范、合成测试要求与洁净室约束
- [SECURITY.md](./SECURITY.md) — 安全政策与非破坏性 CLI 保障
- [CHANGELOG.md](./CHANGELOG.md) — 版本变更记录
