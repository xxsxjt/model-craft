# YSM 1.20.1 Architecture Reference

Complete engineering reference for Yes Steve Model (YSM) 1.20.1 / 2.4+ model packages.

## 1. Standard Locator Bones

YSM binds gameplay attachments and mod integrations to specific bone names. Applying scale, rotation, or translation animations to these bones transforms the rendered attachment in-game.

| Bone Name | Function | Notes |
| --- | --- | --- |
| `Head` | Head tracking group | Rotates with player pitch/yaw automatically |
| `AllHead` | First-person / Better Combat hide root | Hidden in first-person mods |
| `ViewLocator` | Camera eye-height anchor | Pivot Y sets first-person eye height |
| `RightHandLocator` | Main-hand held item | Required to render main-hand items; 2.4.0+ supports `2`-`8` suffixes |
| `LeftHandLocator` | Off-hand held item | Required to render off-hand items |
| `ElytraLocator` | Elytra wing mount | Required to render Elytra |
| `LeftShoulderLocator` / `RightShoulderLocator` | Shoulder parrot mounts | Required for perched parrots |
| `LeftWaistLocator` / `RightWaistLocator` | Legacy SlashBlade holsters | Renders full blade + scabbard |
| `BladeLocator` / `SheathLocator` | SlashBlade 2.3.0+ split mounts | Place `BladeLocator` at right hand, `SheathLocator` at left hand |
| `PistolLocator` / `RifleLocator` | TACZ firearm holsters | Renders off-hand holstered firearms |

## 2. Animation Controller Channels (`ysm.json` -> `animation_controllers`)

Register custom Bedrock animation controller files in `files.player.animation_controllers` (array; YSM merges multiple files automatically). Naming a controller after a built-in channel overrides that channel cleanly:

- **Main locomotion**: `player.pre_main`, `player.main`, `player.post_main` (ideal for `v.next_idle` random idle state machines with `blend_transition: 0.2`)
- **Hands and combat**: `player.hold_mainhand`, `player.hold_offhand`, `player.pre_hold`, `player.post_hold`, `player.use`, `player.pre_use`, `player.post_use`, `player.swing`, `player.pre_swing`, `player.post_swing`
- **8 Parallel layers**: `player.parallel_0` .. `player.parallel_7` and `player.pre_parallel_0` .. `player.pre_parallel_7` (ideal for toggleable clothing, floating ornaments, breathing cloth sway, and armor-linked visibility)
- **Armor and riding**: `player.armor_head`, `player.armor_chest`, `player.armor_legs`, `player.armor_feet`, `player.passenger`, `player.vehicle`
- **Mod & special hooks**: `animations/iss.animation.json` (Iron's Spells 19 hooks), `player.gui_hover`, `player.gui_focus`, `player.carry_on`, `player.parcool`, `projectile.main` (2.5.0+ projectile replacement), `vehicle.main` (2.5.0+ rideable entity replacement)

## 3. Essential Molang Variables and Functions

- **Roaming wheel variables**: `v.roaming.<name>` (up to 64 independent variables in YSM 2.4+, persisted across model switches). Drive bone visibility via `"scale": "1 - v.roaming.B"`.
- **Armor presence**: `ysm.has_helmet`, `ysm.has_chest_plate`, `ysm.has_leggings`, `ysm.has_boots` (for auto-showing hats when wearing a helmet).
- **Held item checks**:
  - Tag check: `query.equipped_item_all_tags('Mainhand', 'minecraft:swords')`
  - Exact item ID check: `q.is_item_name_any('slot.weapon.mainhand', 'minecraft:diamond_sword')`
- **Self-illumination**: Prefix any bone name with `ysmGlow` (for example `ysmGlowRuby`, `ysmGlowHaloShard_01`) to render full-bright ignoring world lighting.
- **Particles & audio** (call only inside animation command keyframes, controller entry/exit, or custom GUI):
  - `ysm.particle('minecraft:enchant', x, y, z, dx, dy, dz, speed, count, life_time)`
  - `ysm.play_sound('id', 'sound_name', flags, volume, pitch)` / `ysm.stop_sound('id')`

## 4. `SwordItem` Dual-State Weapon Pattern

Standard YSM rigs trigger `hold_mainhand:sword` and `swing:sword` automatically whenever the player holds any `SwordItem`:

1. **Independent holstered display**: Place a back-mounted staff (`BackStaff` on `UpperBody`) or waist scabbard + hilt (`WaistKatana` + child `WaistKatanaHilt` on `UpBody`).
2. **Drawn hand-held weapon**: Place the hand-held staff or curved blade inside a dedicated weapon bone (e.g. `CustomWeapon`, parented under `RightHand`).
3. **Mutually exclusive Molang**:
   - In `parallel4`, hide `BackStaff` (or `WaistKatanaHilt`) when `query.equipped_item_all_tags('Mainhand', 'minecraft:swords') && v.roaming.weapon_mode == 0`.
   - In `hold_mainhand:sword`, show `CustomWeapon` when `v.roaming.weapon_mode == 0` and show `RightHandLocator` when `v.roaming.weapon_mode == 1`.
   - If the character has **no custom weapon**, keep `RightHandLocator` visible by default (`v.roaming.weapon_mode == 0`).
