# Model Craft（通用 3D 建模与资产工程技能仓）

[English](./README.md) | [简体中文](./README.zh-CN.md)

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![glTF 2.0 / OBJ](https://img.shields.io/badge/3D-glTF_2.0_%7C_GLB_%7C_OBJ-orange.svg)](#通用-3d-与跨引擎工具)
[![Minecraft + YSM 2.3–2.6.5](https://img.shields.io/badge/Minecraft-3D_JSON_%7C_YSM_2.3--2.6.5-2ea44f.svg)](#minecraft-与-ysm-工具)

一个面向 AI Agent 与技术美术的**跨引擎通用 3D 建模技能仓与工程工具集**——覆盖 **通用 3D 管线（Blender / Godot 4 / Unity / Unreal / Three.js 的 glTF 2.0、GLB、OBJ）**、**Minecraft 3D 方块/物品/实体/Boss/VFX 建模**，以及 **Minecraft Yes Steve Model（YSM 2.3 – 2.6.5）** 完整工作流。

**制作资产：** [SKILL.md](SKILL.md) · **维护仓库：** [AGENTS.md](AGENTS.md) · **校验交付：** [导出与交付清单](references/delivery.md)

---

## 为什么做这个仓库

无论在哪个 3D 引擎里，AI 和手工建模最常踩的坑都高度一致：负缩放或 Per-Face `mirror: true` 导致法线翻转黑影、细长面直接套 `[0,0,16,16]` 导致 UV 拉伸（`uv_aspect_squash`）、拍平骨骼枢轴树导致动画散架、模型悬空（`min_y != 0`）、复杂摆件全用同一张贴图糊成一团、动画控制器悬空引用、以及特效面片边缘硬如纸片。

网格审计、Minecraft JSON 检查和交付校验只需 Python 标准库。YSM 工具使用 Pillow 和 NumPy；WebGL 预览器可选。

---

## 仓库目录结构

```text
model-craft/
├── AGENTS.md / SKILL.md                # 维护仓库 / 制作资产
├── README.md / README.zh-CN.md          # 中英双语说明文档
├── LICENSE / NOTICE.md / CHANGELOG.md   # GNU AGPLv3 协议与净室原创声明
├── CONTRIBUTING.md / SECURITY.md        # 贡献指南与安全策略
├── references/
│   ├── delivery.md                     # 导出、实例覆盖与验收范围
│   ├── ysm-three-view-review.md        # 三视图精修、选人姿势与惯性动作检查
│   ├── universal-3d-principles.md       # 跨引擎坐标/手性、UV、枢轴、布料物理与 Alpha 规范
│   ├── universal-gltf-and-engines.md    # glTF 2.0 / GLB / OBJ 与 Blender/Godot/Unity/Three.js 指南
│   ├── mc-entities-blocks-vfx.md        # MC 3D 方块/物品、Boss 骨骼、ModelPart 站姿、VFX 与 GUI
│   ├── blockbench-pixel-art.md          # 像素明暗梯度、正视图优先与发丝绘制规范
│   ├── ysm-architecture.md              # YSM spec:2 清单、定位骨骼与 2.3–2.6.5 特性
│   ├── animations-and-mods.md           # YSM 12 大联动动画模块与四象限动态裙摆 Molang
│   └── troubleshooting.md               # 渲染黑影、穿模、武器隐身等常见故障根因修复
├── scripts/
│   ├── delivery.py                      # [通用] 记录与复核 SHA-256
│   ├── update_ysm.py                    # [YSM] 预检、替换和回读实例角色包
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
    ├── test_repository.py               # 路由、链接与命令一致性检查
    ├── test_delivery.py                 # 清单、ZIP 与失败路径回归
    ├── test_update_ysm.py               # 实例回读与批量回滚测试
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
python3 scripts/audit_mc_json.py path/to/assets/example/models/block/
python3 scripts/audit_mc_json.py path/to/furnace.json
```

错误会导致检查失败。UV 拉伸、复用贴图和非常规旋转会给出复核提示，不能仅凭提示判定外观不合格：
- `uv_aspect_squash`：细长面误套 `[0, 0, 16, 16]` 造成的 >2.2× UV 拉伸变形
- `multi_part_single_texture`：4 个以上组件构成的多部件模型全部复用同一张贴图
- 未解析的 `#texture` 别名
- 偏离经典角度集合的旋转，以及超出 `[-16, 32]` 的组件坐标

### 3. YSM 2.3 – 2.6.5 角色生成、审计、渲染与打包

按需求选择起点：在现有授权骨架的版本副本上精修、独立建模，或在**未占用的路径**中生成示例。以下命令在仓库根目录的虚拟环境运行，`python` 和 `python3` 需指向同一解释器。

内置女版样板有当前审计器无法匹配的动画骨骼；男版是没有 `ysm.json` 的旧式结构。两者均为可选参考，并非可直接通过验收的工程，来源见 [NOTICE.md](NOTICE.md)。

```bash
python3 -m pip install -r requirements.txt
python3 scripts/generate_base_rig.py ./my_pack --name "Aria" --hair-color "#d8a86a" --outfit-primary "#2a3550" --with-all-animations
# 如需修复，只改工作副本，渲染前重新审计。
python3 scripts/audit_ysm.py ./my_pack
python3 scripts/render_3view.py ./my_pack/models/main.json ./my_pack/textures/default.png ./aria_3view.png --audit-crops ./crops
# 复核三视图和动作样本；打包时不再自动修改已验收的输入。
python3 scripts/pack_ysm.py ./my_pack ./Aria_v1.zip
python3 scripts/delivery.py record ./my_pack ./review.json --ysm --zip ./Aria_v1.zip --evidence ./aria_3view.png ./crops
python3 scripts/delivery.py verify ./my_pack ./review.json --ysm --zip ./Aria_v1.zip --evidence ./aria_3view.png ./crops
```

按[选人姿势与动态检查](references/ysm-three-view-review.md#selection-and-motion)对照日常眼型和展示循环，检查侧发是否挡住虹膜，从侧面核实持物接触。导出的 ZIP 和清单放在模型源目录外；修改素材后重做受影响的预览并生成新清单。

按[系列精度与穿模复核](references/ysm-three-view-review.md#cast-and-clipping)同尺度比较可见细节，写明每项测了哪些部位和帧。帽饰提示会列出静态盒体相交数，檐边外观和运动仍需另查。公开示例遵循[官方模板与 MIT 素材来源规则](NOTICE.md#ysm-sources)。

**要更新已有实例？** 见 [YSM 覆盖安装流程](references/delivery.md#ysm-updates)。`scripts/update_ysm.py` 默认只预检。已获授权时用 `--apply` 备份并替换，再用 `--check` 回读实例、确认旧包名已退出。项目已约定自动覆盖时，在同一轮交付中完成这一步。安装完成不代表已通过游戏实测。

### 4. 独立 WebGL 3D 与 MC 光影预览器（`viewer/index.html`）

可选的[浏览器预览器](viewer/index.html) 会从 CDN 加载脚本，可预览 YSM ZIP 或模型与贴图。它用于辅助目检，不能代替目标引擎或客户端验收。

---

## 作为 Agent Skill 使用

将本仓库克隆或配置到你的 AI Agent（Claude Code、Codex、Gemini CLI、Cursor 等）的技能目录中，Agent 读取根目录 [`SKILL.md`](./SKILL.md) 后会自动按目标格式路由到对应的通用 3D、Minecraft 3D JSON/实体/VFX 或 YSM 规范与审计脚本。

---

## 运行测试

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

---

## 开源协议与原创声明

项目代码和文档采用 [GNU AGPLv3](LICENSE)。随仓库提供的参考样板单独标明来源和署名，见 [NOTICE.md](NOTICE.md)。
