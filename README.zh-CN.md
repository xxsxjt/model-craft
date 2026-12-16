# Model Craft（通用 3D 建模与资产工程技能仓）

[English](./README.md) | [简体中文](./README.zh-CN.md)

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![glTF 2.0 / OBJ](https://img.shields.io/badge/3D-glTF_2.0_%7C_GLB_%7C_OBJ-orange.svg)](#通用-3d-与跨引擎工具)
[![Minecraft + YSM 2.3–2.6.5](https://img.shields.io/badge/Minecraft-3D_JSON_%7C_YSM_2.3--2.6.5-2ea44f.svg)](#minecraft-与-ysm-工具)

一个面向 AI Agent 与技术美术的**跨引擎通用 3D 建模技能仓与工程工具集**——覆盖 **通用 3D 管线（Blender / Godot 4 / Unity / Unreal / Three.js 的 glTF 2.0、GLB、OBJ）**、**Minecraft 3D 方块/物品/实体/Boss/VFX 建模**，以及 **Minecraft Yes Steve Model（YSM 2.3 – 2.6.5）** 完整工作流。

> 原仓库名 `xxsxjt/ysm-model-craft`；所有既有 YSM 脚本、模板、文档与 WebGL 预览器路径均保持 100% 向后兼容。

---

## 为什么做这个仓库

无论在哪个 3D 引擎里，AI 和手工建模最常踩的坑都高度一致：负缩放或 Per-Face `mirror: true` 导致法线翻转黑影、细长面直接套 `[0,0,16,16]` 导致 UV 拉伸（`uv_aspect_squash`）、拍平骨骼枢轴树导致动画散架、模型悬空（`min_y != 0`）、复杂摆件全用同一张贴图糊成一团、动画控制器悬空引用、以及特效面片边缘硬如纸片。

`model-craft` 将**跨引擎 3D 工程铁律**、**零依赖 CLI 审计器**、**净室原创骨架与动画生成器**以及 **WebGL 实时预览器**统一封装为标准 Agent Skill（`SKILL.md`），开箱即用。

---

## 仓库目录结构

```text
model-craft/
├── SKILL.md                             # 跨引擎通用 Agent Skill 路由入口
├── README.md / README.zh-CN.md          # 中英双语说明文档
├── LICENSE / NOTICE.md / CHANGELOG.md   # GNU AGPLv3 协议与净室原创声明
├── CONTRIBUTING.md / SECURITY.md        # 贡献指南与安全策略
├── references/
│   ├── universal-3d-principles.md       # 跨引擎坐标/手性、UV、枢轴、布料物理与 Alpha 规范
│   ├── universal-gltf-and-engines.md    # glTF 2.0 / GLB / OBJ 与 Blender/Godot/Unity/Three.js 指南
│   ├── mc-entities-blocks-vfx.md        # MC 3D 方块/物品、Boss 骨骼、ModelPart 站姿、VFX 与 GUI
│   ├── blockbench-pixel-art.md          # 像素明暗梯度、正视图优先与发丝绘制规范
│   ├── ysm-architecture.md              # YSM spec:2 清单、定位骨骼与 2.3–2.6.5 特性
│   ├── animations-and-mods.md           # YSM 12 大联动动画模块与四象限动态裙摆 Molang
│   └── troubleshooting.md               # 渲染黑影、穿模、武器隐身等常见故障根因修复
├── scripts/
│   ├── audit_mesh.py                    # [通用 3D] .obj / .gltf / .glb 零依赖审计器
│   ├── audit_mc_json.py                 # [Minecraft] 3D 方块/物品 JSON 零依赖审计器
│   ├── generate_base_rig.py             # [YSM] 100% 原创 AGPLv3 二次元角色骨架生成器
│   ├── scaffold_animations.py           # [YSM] 12 大 YSM 2.6.5 动画模块与控制器脚手架
│   ├── add_iss_hooks.py                 # [YSM] 铁魔法 (ISS) 施法动画挂钩注入器
│   ├── audit_ysm.py                     # [YSM] YSM 工程审计与自动修复工具
│   ├── render_3view.py                  # [YSM] 严格 Bedrock 0°/90°/180° 正交三视图渲染器
│   └── pack_ysm.py                      # [YSM] 校验与防覆盖打包脚本
├── templates/
│   ├── ysm-cc0-default/                 # 官方 CC0 YSM 2.6.5 女版默认样板（172 块体 + 全套 14 份官方手K动画）
│   └── ysm-cc0-default-boy/             # 官方 CC0 YSM 男版默认样板
├── assets/                              # 净室原创 YSM spec:2、控制器与多语言 JSON 模板
├── viewer/
│   └── index.html                       # 独立 WebGL YSM 3D 与 MC 光影预览器
└── tests/
    ├── test_universal_auditors.py       # audit_mesh.py 与 audit_mc_json.py 单元测试
    └── test_ysm_toolkit.py              # YSM 生成/脚手架/审计/打包端到端测试
```

---

## 通用 3D 与跨引擎工具

### 1. `.obj` / `.gltf` / `.glb` 网格审计器（仅 Python 标准库）

```bash
python3 scripts/audit_mesh.py path/to/character.glb
python3 scripts/audit_mesh.py path/to/scene.gltf
python3 scripts/audit_mesh.py path/to/prop.obj
```

自动检查：
- 顶点 / 面 / 三角面统计与退化（零面积）三角面检测
- 包围盒尺寸与落地对齐检查（`min_y ≈ 0`）
- 缺失法线（`NORMAL`/`vn`）、缺失 UV（`TEXCOORD_0`/`vt`）及越界 UV 告警
- **节点负缩放检测**（防止导出到 WebGL / Godot / Unity 后法线与面绕序翻转）
- `.gltf` 外部 buffer / image 引用完整性检查

---

## Minecraft 与 YSM 工具

### 2. Minecraft 3D 方块与物品 JSON 审计器（仅 Python 标准库）

```bash
python3 scripts/audit_mc_json.py path/to/assets/<modid>/models/block/
python3 scripts/audit_mc_json.py path/to/furnace.json
```

自动拦截：
- `uv_aspect_squash`：细长面误套 `[0, 0, 16, 16]` 造成的 >2.2× UV 拉伸变形
- `multi_part_single_texture`：4 个以上组件构成的多部件模型全部复用同一张贴图
- 未解析的 `#texture` 别名
- 超出 Java 合法角度（`±45 / ±22.5 / 0`）的旋转或超出 `[-16, 32]` 边界的坐标

### 3. YSM 2.3 – 2.6.5 角色生成、审计、渲染与打包

原生兼容 **Minecraft 1.20.1 / 1.21.1 / 26.1.2（Forge / Fabric / NeoForge）**：

```bash
# 仅 YSM 三视图渲染与程序化贴图绘制需要 pillow 与 numpy
pip install pillow numpy

# 生成净室原创 AGPLv3 二次元 YSM 2.6.5 基础骨架 + 全部 12 大动画模块（共 135 条动画）
python3 scripts/generate_base_rig.py ./my_pack --name "Aria" --hair-color "#d8a86a" --outfit-primary "#2a3550" --with-all-animations

# 审计并自动修复（孤立骨骼、Per-Face mirror:true 黑影、动画骨骼/控制器引用、2.6.5 规范槽位键）
python3 scripts/audit_ysm.py ./my_pack --fix

# 渲染严格 Bedrock 0°/90°/180° 正交三视图与局部放大审计图
python3 scripts/render_3view.py ./my_pack/models/main.json ./my_pack/textures/default.png ./aria_3view.png --audit-crops ./crops

# 修改既有角色时，按指南对照正/侧/背并抽查动作与第一人称姿势（冲突时正面优先）
# 见 references/ysm-three-view-review.md

# 全量校验并防覆盖打包
python3 scripts/pack_ysm.py ./my_pack ./Aria_v1.zip --auto-fix
```

### 4. 独立 WebGL 3D 与 MC 光影预览器（`viewer/index.html`）

直接在浏览器打开 `viewer/index.html`，拖入 YSM `.zip` 或 `main.json` + `.png` 即可在原生 Bedrock 坐标系下以 1:1 自动构图预览模型，支持 6 套 MC 光影预设（原版、BSL、Complementary、Sildur's、SEUS、深夜）、Per-Face `mirror: true` 黑影模拟、`ysmGlow` 自发光辉光及骨骼分组开关。

---

## 作为 Agent Skill 使用

将本仓库克隆或配置到你的 AI Agent（Claude Code、Codex、Gemini CLI、Cursor 等）的技能目录中，Agent 读取根目录 [`SKILL.md`](./SKILL.md) 后会自动按目标格式路由到对应的通用 3D、Minecraft 3D JSON/实体/VFX 或 YSM 规范与审计脚本。

---

## 运行测试

```bash
python3 -m py_compile scripts/*.py tests/*.py
python3 -m unittest discover -s tests -v
```

---

## 开源协议与原创声明

本仓库采用 **GNU Affero General Public License v3.0（GNU AGPLv3）** 开源，详见 [LICENSE](./LICENSE) 与 [NOTICE.md](./NOTICE.md)。所有脚本、文档与模板均为 100% 净室原创，不包含任何第三方模型、贴图或闭源资产。
