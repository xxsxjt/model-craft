# Model Craft（通用 3D 建模与资产工程技能仓）

[English](./README.md) | [简体中文](./README.zh-CN.md)

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![glTF 2.0 / OBJ](https://img.shields.io/badge/3D-glTF_2.0_%7C_GLB_%7C_OBJ-orange.svg)](#通用-3d-与跨引擎工具)
[![Minecraft + YSM 2.3–2.6.5](https://img.shields.io/badge/Minecraft-3D_JSON_%7C_YSM_2.3--2.6.5-2ea44f.svg)](#minecraft-与-ysm-工具)

一个面向 AI Agent 与技术美术的**跨引擎通用 3D 建模技能仓与工程工具集**——覆盖 **通用 3D 管线（Blender / Godot 4 / Unity / Unreal / Three.js 的 glTF 2.0、GLB、OBJ）**、**Minecraft 3D 方块/物品/实体/Boss/VFX 建模**，以及 **Minecraft Yes Steve Model（YSM 2.3 – 2.6.5）** 完整工作流。

**主技能：** [Model Craft](SKILL.md) · **子技能：** [YSM](skills/ysm/SKILL.md) · **维护仓库：** [AGENTS.md](AGENTS.md) · **校验交付：** [导出与交付清单](references/delivery.md)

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
├── references/                          # 通用 3D、跨引擎、Minecraft JSON 与交付规范
├── scripts/                             # 网格和 Minecraft 审计、交付清单、旧版 YSM 命令入口
├── skills/ysm/                          # 可独立安装的 Yes Steve Model 子技能
│   ├── SKILL.md / requirements.txt      # 子技能入口与 Python 依赖
│   ├── LICENSE / NOTICE.md              # 代码许可、模板来源与原作者署名
│   ├── references/                      # 骨架、像素、动作、排错与交付指南
│   ├── scripts/                         # 生成、联动、审计、渲染、打包、校验与实例更新
│   ├── assets/                          # 原创清单、控制器与多语言 JSON 脚手架
│   ├── templates/                       # 两套可选的官方 CC0 参考模型
│   └── viewer/index.html                # WebGL YSM 预览器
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

内置女版样板有当前审计器无法匹配的动画骨骼；男版是没有 `ysm.json` 的旧式结构。两者均为可选参考，并非可直接通过验收的工程，来源见 [YSM 许可与署名](skills/ysm/NOTICE.md)。

```bash
python3 -m pip install -r requirements.txt
python3 skills/ysm/scripts/generate_base_rig.py ./my_pack --name "Aria" --hair-color "#d8a86a" --outfit-primary "#2a3550" --with-all-animations
# 如需修复，只改工作副本，渲染前重新审计。
python3 skills/ysm/scripts/audit_ysm.py ./my_pack
python3 skills/ysm/scripts/render_3view.py ./my_pack/models/main.json ./my_pack/textures/default.png ./aria_3view.png --audit-crops ./crops
# 复核三视图和动作样本；打包时不再自动修改已验收的输入。
python3 skills/ysm/scripts/pack_ysm.py ./my_pack ./Aria_v1.zip
python3 scripts/delivery.py record ./my_pack ./review.json --ysm --zip ./Aria_v1.zip --evidence ./aria_3view.png ./crops
python3 scripts/delivery.py verify ./my_pack ./review.json --ysm --zip ./Aria_v1.zip --evidence ./aria_3view.png ./crops
```

按[选人姿势与动态检查](skills/ysm/references/ysm-three-view-review.md#selection-and-motion)对照日常眼型和展示循环，检查侧发是否挡住虹膜，从侧面核实持物接触。导出的 ZIP 和清单放在模型源目录外；修改素材后重做受影响的预览并生成新清单。

按[系列精度与穿模复核](skills/ysm/references/ysm-three-view-review.md#cast-and-clipping)同尺度比较可见细节，写明每项测了哪些部位和帧。帽饰提示会列出静态盒体相交数，檐边外观和运动仍需另查。公开示例遵循[官方模板与 MIT 素材来源规则](skills/ysm/NOTICE.md#ysm-sources)。

**要更新已有实例？** 见 [YSM 覆盖安装流程](skills/ysm/references/delivery.md#ysm-updates)。`skills/ysm/scripts/update_ysm.py` 默认只预检。已获授权时用 `--apply` 备份并替换，再用 `--check` 回读实例、确认旧包名已退出。项目已约定自动覆盖时，在同一轮交付中完成这一步。安装完成不代表已通过游戏实测。

### 4. 独立 WebGL 3D 与 MC 光影预览器

可选的[浏览器预览器](skills/ysm/viewer/index.html) 会从 CDN 加载脚本，可预览 YSM ZIP 或模型与贴图。它用于辅助目检，不能代替目标引擎或客户端验收。

---

## 作为 Agent Skill 使用

- **安装整套工具：** 将完整仓库作为 `model-craft` 安装。[主技能](SKILL.md)负责通用 3D 和 Minecraft，需要制作 YSM 角色时再读取 [YSM 子技能](skills/ysm/SKILL.md)。只识别根入口的宿主也可通过该链接进入。
- **只安装 YSM：** 把 [skills/ysm/](skills/ysm/) 整个目录作为 `ysm` 放入 Agent 的技能目录。进入该目录，使用它自己的 `requirements.txt`，按[子技能命令](skills/ysm/SKILL.md)运行即可，无需父仓库。
- **已有工程：** 完整仓库保留根目录 `scripts/` 的命令与 Python 导入方式。新工程的 YSM 脚本、参考文档、素材、模板和预览器统一从 `skills/ysm/` 读取。通用清单工具共用子技能中的一份实现。

---

## 运行测试

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

---

## 开源协议与原创声明

项目代码和文档采用 [GNU AGPLv3](LICENSE)。随仓库提供的参考样板单独标明来源和署名，见 [NOTICE.md](NOTICE.md)。
