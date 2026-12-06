# YSM Architecture Reference (YSM 2.3 – 2.6.5 | MC 1.20.1 / 1.21.1 / 26.1.2)

Complete engineering reference for **Yes Steve Model (YSM)** `spec: 2` model packages across **Forge, Fabric, and NeoForge** (Minecraft `1.20.1`, `1.21.1`, and `26.1.2`).

## 1. Version Matrix & New Capabilities

| YSM Version | Key Capabilities Introduced |
| --- | --- |
| **2.2.1** | `ysm.json` manifest (`spec: 2`), unlimited wheel animations (`extra.animation.json`) with custom names |
| **2.3.0** | `animation_controllers`, audio (`sounds/*.ogg`), `all_cutout` property (negative-scale outlines), SlashBlade split locators (`BladeLocator` / `SheathLocator`) |
| **2.4.0** | Up to 64 `v.roaming.*` variables, `RightHandLocator2`–`8`, Touhou Little Maid (`tlm` + `BackpackLocator`), `ysm.particle` / `ysm.abs_particle` |
| **2.5.0** | `files.projectiles` (arbitrary projectile replacement), `files.vehicles` (rideable entity replacement), `functions/` custom `.molang` scripts, `lang/` i18n, per-model persistent roaming variables, Molang event-based animation controllers, `gui_no_lighting` / `gui_foreground` / `gui_background`, `ctrl.playing_extra_animation`, Curios Molang, Create 6.x chain support |
| **2.5.2** | Streaming Opus audio reconstruction + controller sound support & loop playback, entity tag matching for projectiles/vehicles, GUI foreground/background up to `260x450`, WebP client texture pipeline, Linux & Android client support |
| **2.6.0** | Better Combat integration (`ctrl.bcombat_attack_animation`), Immersive Melodies (`im.animation.json` + `ctrl.im_*`), Iron's Spells Molang (`ctrl.iss_animation`), swing/target/camera Molang (`ysm.swinging`, `ysm.swing_time`, `ysm.swinging_arm`, `ysm.attack_time`, `ysm.hit_target_id`, `ysm.hit_target_type`, `query.rotation_to_camera`, `ctrl.tac_fire_mode`) |
| **2.6.4 – 2.6.5** | `merge_multiline_expr` property, `lance` item animation category (`use_mainhand:lance` / `use_offhand:lance`), Minecraft `26.1.2` NeoForge support, opaque model rendering optimization (semi-transparent textures incur higher GPU cost) |

## 2. Modern `spec: 2` Directory Structure

Only `ysm.json` has a fixed filename and root path; all other folders and filenames are configurable inside `ysm.json` (strictly case-sensitive even on Windows):

```text
<model_pack_id>/
├── ysm.json                     # Fixed manifest name & root location (spec: 2)
├── models/
│   ├── main.json                # Third-person player geometry
│   ├── arm.json                 # First-person arm geometry
│   └── custom_projectile.json   # Optional 2.5.0+ projectile / vehicle geometry
├── textures/
│   ├── default.png              # Primary character texture (PNG)
│   └── gui_bg.png               # Optional 2.5.0+ GUI background (max 260x450)
├── animations/
│   ├── main.animation.json      # Locomotion + pre_parallel0..7 / parallel0..7
│   ├── arm.animation.json       # Hand hold / use / swing conditional animations
│   ├── fp.arm.animation.json    # First-person arm parallel animations
│   ├── extra.animation.json     # Wheel / emote animations
│   ├── iss.animation.json       # Iron's Spells 'n Spellbooks casting hooks
│   ├── slashblade.animation.json# SlashBlade / SlashBlade: Resharpened
│   ├── tac.animation.json       # TaCZ firearms (pistol / rifle / rpg)
│   ├── tlm.animation.json       # Touhou Little Maid interactions
│   ├── im.animation.json        # Immersive Melodies (2.6.0+, 11 instruments)
│   ├── parcool.animation.json   # ParCool parkour
│   ├── carryon.animation.json   # Carry On lifting
│   └── swem.animation.json      # SWEM equestrian
├── controller/                  # Custom Bedrock animation controllers (2.3.0+)
│   └── combat_and_idle.json
├── functions/                   # Reusable .molang scripts (2.5.0+)
├── sounds/                      # Streaming OGG/Opus audio (2.3.0+ / 2.5.2+)
└── lang/                        # Multi-language i18n JSON files (2.5.0+)
    ├── zh_cn.json
    └── en_us.json
```

See `assets/ysm_spec2_template.json` for a complete manifest skeleton.

## 3. Standard Locator Bones

YSM binds gameplay attachments and mod integrations to specific bone names. Animating scale, rotation, or translation on these bones transforms the rendered attachment in-game.

| Bone Name | Function | Notes |
| --- | --- | --- |
| `Head` | Head tracking group | Rotates with player pitch/yaw automatically |
| `AllHead` | First-person / camera hide root | Hidden by first-person view mods |
| `ViewLocator` | Camera eye-height anchor | Pivot Y sets first-person eye height |
| `RightHandLocator` | Main-hand held item | Required for main-hand items; 2.4.0+ supports `RightHandLocator2`–`8` |
| `LeftHandLocator` | Off-hand held item | Required for off-hand items |
| `ElytraLocator` | Elytra wing mount | Required to render Elytra |
| `LeftShoulderLocator` / `RightShoulderLocator` | Shoulder parrot mounts | Required for perched parrots |
| `LeftWaistLocator` / `RightWaistLocator` | Legacy SlashBlade holsters | Renders complete blade + scabbard |
| `BladeLocator` / `SheathLocator` | SlashBlade 2.3.0+ split mounts | `BladeLocator` in right hand; `SheathLocator` & `LeftWaistLocator` in left hand; `RightWaistLocator` on `UpperBody` (all 4 required!) |
| `PistolLocator` / `RifleLocator` | TaCZ firearm holsters | Renders holstered sidearm / primary firearm |
| `BackpackLocator` | Touhou Little Maid 2.4.0+ | Centered between shoulders; renders maid backpack, banner, or SlashBlade |

## 4. `ysm.json` Key Properties (`properties`)

| Field | Min Version | Purpose |
| --- | --- | --- |
| `height_scale` / `width_scale` | 2.2.1 | Player hitbox / visual scale multipliers |
| `extra_animation_names` | 2.2.1 | Display labels for wheel animations |
| `extra_animation_buttons` | 2.3.0+ | Wheel toggle/radio switches bound to `v.roaming.*` (up to 64 vars in 2.4.0+) |
| `all_cutout` | 2.3.0 | Forces backface culling across all textures (enables negative-scale outline shells) |
| `disable_preview_rotation` | 2.3.0 | Locks model rotation in GUI selection screen for custom GUI staging |
| `gui_no_lighting` | 2.5.0 | Disables ambient shadow lighting in the model selection GUI |
| `gui_foreground` / `gui_background` | 2.5.0 (2.5.2: `260x450`) | Custom foreground/background textures in the model selection GUI |
| `merge_multiline_expr` | 2.6.4 | Merges multiline Molang expressions inside animation command keyframes |

## 5. Multi-Language Support (`lang/`, YSM 2.5.0+)

Place `<lang_code>.json` (e.g., `zh_cn.json`, `en_us.json`) in `lang/` (or custom folder via `files.language_path`). Official translation keys:

- `metadata.name`, `metadata.tips`
- `metadata.authors.<index>.name`, `metadata.authors.<index>.role`, `metadata.authors.<index>.comment` (0-indexed)
- Wheel animation names and wheel button config labels

See `assets/i18n_zh_cn_template.json` and `assets/i18n_en_us_template.json`.

## 6. Essential Molang Variables & Functions

- **Roaming wheel variables**: `v.roaming.<name>` (up to 64 independent variables in 2.4+, persisted per model across switches in 2.5.0+, copied to thrown projectiles and ridden vehicles in 2.5.0+).
- **Armor presence**: `ysm.has_helmet`, `ysm.has_chest_plate`, `ysm.has_leggings`, `ysm.has_boots`.
- **Held item checks**:
  - Tag check: `query.equipped_item_all_tags('Mainhand', 'minecraft:swords')`
  - Exact item ID: `q.is_item_name_any('slot.weapon.mainhand', 'minecraft:diamond_sword')`
- **Combat, swing, camera & target (2.6.0+)**:
  - `ysm.swinging` (bool), `ysm.swing_time` (int), `ysm.swinging_arm` (`0`=main, `1`=off), `ysm.attack_time` (`0..1` float)
  - `query.rotation_to_camera` (Bedrock-compatible camera yaw/pitch)
  - `ysm.hit_target_id`, `ysm.hit_target_type` (`block` or `entity`)
- **Mod state queries (2.5.0 – 2.6.0+)**:
  - `ctrl.playing_extra_animation` (bool: wheel animation active)
  - `ctrl.iss_animation` (Iron's Spells active cast name)
  - `ctrl.bcombat_attack_animation` (Better Combat attack animation name)
  - `ctrl.slashblade_animation` (SlashBlade active combo/SA name)
  - `ctrl.tac_fire_mode` (TaCZ firearm fire mode string)
  - `ctrl.im_pitch`, `ctrl.im_volume`, `ctrl.im_current`, `ctrl.im_delta`, `ctrl.im_time` (Immersive Melodies)
- **Self-illumination**: Prefix any bone name with `ysmGlow` (e.g., `ysmGlowCrystal`, `ysmGlowHalo_01`) to render full-bright ignoring world lighting.
- **Particles & audio** (**2.5.0+ strict rule**: only execute inside animation command keyframes, animation controller `on_entry`/`on_exit`, custom GUI, or `/ysmclient` execute commands; unapplied multi-animation states do not execute them):
  - `ysm.particle('minecraft:enchant', x, y, z, dx, dy, dz, speed, count, life_time)`
  - `ysm.abs_particle(...)`
  - `ysm.play_sound('id', 'sound_name', flags, volume, pitch)` / `ysm.stop_sound('id')`

## 7. Packaging & Performance Guidelines (2.5.2 – 2.6.5)

- **Minimize semi-transparent pixels**: YSM 2.6.5 optimizes opaque geometry rendering; textures with semi-transparent (`0 < alpha < 255`) pixels drop rendering efficiency significantly. Prefer crisp `alpha = 0` or `255` cutouts except on small dedicated translucent magic accessories.
- **7z archive limit**: If distributing `.7z` packs larger than `64 MB`, disable Solid Compression or cap Solid Data Size at `<= 64 MB` to prevent slow client loading.
- **Android / Linux compatibility**: YSM uses a native memory pool separate from the JVM heap; avoid oversized textures (`> 1024x1024`) when unnecessary so mobile/Linux clients do not hit native OOM.
