# ysm-model-craft

**Minecraft Yes Steve Model (YSM 1.20.1)** 角色模型制作、增量精修、自动化校验与打包的 AI Agent Skill 工程仓库。

> 遵循 GNU AGPLv3 开源协议（详见 [LICENSE](./LICENSE)）。

## 目录结构

```text
ysm-model-craft/
├── SKILL.md                              # Agent Skill 入口规范（自动触发与标准工作流）
├── LICENSE                               # GNU Affero General Public License v3.0
├── README.md                             # 仓库说明与 CLI 使用指南
├── scripts/
│   ├── audit_ysm.py                      # 完整性校验与自动修复（孤立骨骼、Per-Face UV mirror 黑影、持剑隐身、UV 象限与密度统计）
│   ├── render_3view.py                   # Bedrock 精确正交三视图（0°/90°/180°）与局部特写自检渲染器
│   ├── pack_ysm.py                       # 强制校验且防覆盖旧版的 YSM 安全打包工具
│   └── add_iss_hooks.py                  # 一键生成并注册 Iron's Spells (ISS) 19 组标准施法动画钩子
├── references/
│   ├── ysm-architecture.md               # YSM 1.20.1 定位组、动画控制器通道、Molang 与 SwordItem 双态规范
│   ├── blockbench-pixel-art.md           # 正视图优先拆图、防负优化锁定、统一像素粒度与重力垂坠裙摆数学
│   └── troubleshooting.md                # 实机高频排错手册（单侧法线黑影、持剑隐身、太刀反向、象限误删等）
└── assets/
    ├── wheel_buttons_template.json       # ysm.json 轮盘多开关（checkbox / radio）配置模板
    └── iss_19_hooks_template.json        # ISS 施法动画 JSON 结构示例
```

## 快速使用（CLI 工具）

环境要求：Python 3.10+、`numpy`、`Pillow`。

### 1. 校验并自动修复 YSM 模型（排查单侧黑影 / 孤立骨骼 / 持剑隐身）

```bash
# 仅审计（支持解包目录或 .zip）
python3 scripts/audit_ysm.py path/to/model.zip

# 对解包目录自动修复（清除 Per-Face UV 残留 mirror: true、重挂孤立膝盖骨骼）
python3 scripts/audit_ysm.py path/to/unpacked_pack --fix
```

### 2. 渲染精确正交三视图 + 上下半身自检裁切

```bash
python3 scripts/render_3view.py \
  path/to/pack/models/main.json \
  path/to/pack/textures/tex.png \
  preview_3view.png \
  --title "Character Name" \
  --audit-crops ./audit_crops
```

### 3. 一键补齐 Iron's Spells (ISS) 19 组施法动画

```bash
python3 scripts/add_iss_hooks.py path/to/unpacked_pack \
  --draw-bone CustomWeapon \
  --hide-bone BackStaff
```

### 4. 校验通过后安全打包（默认拒绝覆盖旧版）

```bash
python3 scripts/pack_ysm.py path/to/unpacked_pack output/Character_YSM_1.20.1.zip --auto-fix
```

## 核心实战铁律速览

- **正视图优先级最高**：严格照原图拆解建模，正/侧/背有冲突时以正视图为准。
- **增量精修防负优化**：先锁死已做好的部位（头发、精绘纹路、剪裁）为只读区，绝不覆盖旧版。
- **Per-Face UV 禁留 `"mirror": true`**：这是导致 Minecraft 实机单脚/单侧发灰发黑的头号根因，`audit_ysm.py --fix` 与 `pack_ysm.py --auto-fix` 均会自动清零。
- **完整 YSM 工程**：统筹服装/背饰分层轮盘开关（内搭不漏空）、`SwordItem` 双态武器显示/替换与 ISS 19 组施法动作。
