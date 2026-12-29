# YSM Animations & Mod Integrations Reference (YSM 2.3 – 2.6.5)

Comprehensive guide to vanilla conditional animations, parallel layers, first-person arms, custom controllers, projectile/vehicle replacements, and ecosystem mod integrations.

## 1. Animation Controller Channels (`files.player.animation_controllers`)

Register one or more Bedrock animation controller JSON files in `ysm.json -> files.player.animation_controllers`. Naming a controller after a built-in YSM channel cleanly overrides that channel:

| Category | Built-in Channel Names | Best Use Case |
| --- | --- | --- |
| **Main Locomotion** | `player.pre_main`, `player.main`, `player.post_main` | Random idle cycling (`v.next_idle` + `blend_transition: 0.2`), custom locomotion overrides |
| **Hands & Combat** | `player.hold_mainhand`, `player.hold_offhand`, `player.pre_hold`, `player.post_hold`, `player.use`, `player.pre_use`, `player.post_use`, `player.swing`, `player.pre_swing`, `player.post_swing` | Custom weapon combos, Better Combat branching (`ctrl.bcombat_attack_animation`), dual-wield |
| **Parallel Layers** | `player.pre_parallel_0`..`7`, `player.parallel_0`..`7` | Low-priority background vs high-priority additive layers (cloth sway, wheel toggles, blinking) |
| **Armor & Riding** | `player.armor_head`, `player.armor_chest`, `player.armor_legs`, `player.armor_feet`, `player.passenger`, `player.vehicle` | Helmet/armor-reactive props, mount poses |
| **GUI & Mod Channels** | `player.gui_hover`, `player.gui_focus`, `player.carry_on`, `player.parcool` | Interactive model-selection preview, mod overrides |
| **Entities (2.5.0+)** | `projectile.main`, `vehicle.main` | Custom animations on replaced projectiles & rideable entities |

> **2.5.0+ Transition Improvement**: YSM 2.5.0 rewrote animation ending transitions so bone parameters smoothly blend across different animation controllers, and added Molang event-based animation controllers.

## 2. Core Hand Conditional Animations (`animations/arm.animation.json`)

Hand animations have higher priority than `main.animation.json` and should only animate arm/hand/weapon/upper-body bones.

### Built-in `use_mainhand:*` / `use_offhand:*` Categories
| Animation Name | Trigger | Loop Recommendation |
| --- | --- | --- |
| `use_mainhand:eat` / `use_offhand:eat` | Eating food (~1.5s) | Loop |
| `use_mainhand:drink` / `use_offhand:drink` | Drinking potion / milk (~1.5s) | Loop |
| `use_mainhand:shield` / `use_offhand:shield` | Raising shield | `hold_on_last_frame` |
| `use_mainhand:block` / `use_offhand:block` | Blocking state | `hold_on_last_frame` |
| `use_mainhand:bow` / `use_offhand:bow` | Drawing bow | `hold_on_last_frame` |
| `use_mainhand:spear` / `use_offhand:spear` | Charging trident | `hold_on_last_frame` |
| `use_mainhand:lance` / `use_offhand:lance` | **YSM 2.6.5+**: Using lance | `hold_on_last_frame` |

You can also target any item tag (`hold_mainhand:#minecraft:swords`, `use_mainhand:#c:tools/bows`) or exact item ID (`hold_mainhand:minecraft:diamond_sword`, press `F3+H` in-game to inspect IDs).

### `SwordItem` Dual-State Weapon Replacement Pattern
1. **Holstered/Idle display**: Mount a back staff (`BackStaff` on `UpperBody`) or waist scabbard + hilt (`WaistScabbard` + child `WaistHilt` on `UpBody`).
2. **Drawn hand weapon**: Mount the hand-held staff or katana on a dedicated bone (e.g., `CustomWeapon`) under `RightHand`.
3. **Mutually exclusive Molang**:
   - In `parallel4`: hide `BackStaff` (or `WaistHilt`) when `query.equipped_item_all_tags('Mainhand', 'minecraft:swords') && v.roaming.weapon_mode == 0`.
   - In `hold_mainhand:sword`: show `CustomWeapon` when `v.roaming.weapon_mode == 0` and `RightHandLocator` when `v.roaming.weapon_mode == 1`.
   - If the character has **no custom weapon**, keep `RightHandLocator` visible by default (`scale: 1`).

## 3. Parallel, Wheel & First-Person Animations

- **Parallel layers (`main.animation.json`)**:
  - `pre_parallel0`..`pre_parallel7`: lower priority than main locomotion (overridden by main animations).
  - `parallel0`..`parallel7`: higher priority additive blend (ideal for blinking, ear/tail/skirt sway, floating crystals, and `1 - v.roaming.<var>` toggle switches).
- **Wheel / Extra animations (`extra.animation.json`)**:
  - Unlimited count and custom names in `spec: 2`; the first 8 entries can be bound to vanilla keybinds.
  - Use `ctrl.playing_extra_animation` (2.5.0+) to pause conflicting idle overlays while an emote is active.
- **First-Person Arm Animations (`fp_arm` -> `animations/fp.arm.animation.json`)**:
  - Register `"fp_arm": "animations/fp.arm.animation.json"` under `files.player.animation` alongside `models/arm.json`.
  - Supports `parallel0`, `parallel1`, `parallel2`, etc. to animate cuffs, rings, sleeves, or glowing gauntlets in first-person view.

## 4. Combat & Magic Mod Integrations

### Iron's Spells 'n Spellbooks (ISS)
- Register `"iss": "animations/iss.animation.json"` in `files.player.animation`.
- Standard 19 casting hooks (`cast_instant`, `cast_continuous`, `cast_long`, `cast_charging`, `cast_finish`, `cast_two_handed_*`, `cast_overhead_*`, `cast_channel_*`, `cast_summon`, `cast_beam`, `cast_teleport`, `cast_shield`, etc.).
- **YSM 2.6.0+**: Use `ctrl.iss_animation` in animation controllers to trigger spell-specific particles, weapon glow, or cape billow.
- Scaffold automatically with `python3 scripts/scaffold_animations.py <pack_dir> --iss`.

### Better Combat (YSM 2.6.0+)
- Better Combat does not require a separate animation file; it reuses `arm.animation.json`'s `swing` animations by default.
- For weapon-specific multi-hit combos, create a controller on `player.swing` (or `player.post_swing`) branching on `ctrl.bcombat_attack_animation` combined with `ysm.swinging_arm` (`0`=main, `1`=off) because `ctrl.bcombat_attack_animation` does not distinguish main/off hand on its own.
- See `assets/controller_combat_template.json`.

### SlashBlade & SlashBlade: Resharpened (YSM 2.3.0+)
- **Mandatory 4 locators** (all 4 must exist in `models/main.json`, otherwise YSM falls back to legacy flat swing):
  - `BladeLocator`: inside right hand, same position & pivot as `RightHandLocator`
  - `SheathLocator`: inside left hand, same position & pivot as `LeftHandLocator`
  - `LeftWaistLocator`: inside left hand, same position & pivot as `LeftHandLocator`
  - `RightWaistLocator`: under `UpperBody`
- Register `"slashblade": "animations/slashblade.animation.json"`.
- **In-game debug workflow**: run `/ysmclient molang watch add post "SlashBlade" ctrl.slashblade_animation`, press `Alt+B`, and execute combos to inspect exact animation names.

### TaCZ / Firearms (`animations/tac.animation.json`)
- Supports three firearm classes: `pistol`, `rifle`, and `rpg` using an upper-body + lower-body split design.
- Add `PistolLocator` and `RifleLocator` for holstered weapon rendering.
- **YSM 2.6.0+**: Query `ctrl.tac_fire_mode` to distinguish semi/burst/auto posture or recoil.

## 5. Roleplay, Movement & Ecosystem Mod Integrations

### Touhou Little Maid (`animations/tlm.animation.json`, YSM 2.4.0+)
- Add `BackpackLocator` centered between the shoulders in `models/main.json`.
- Register `"tlm": "animations/tlm.animation.json"`.
- Standard looping animations: `gomoku`, `bookshelf`, `computer`, `keyboard`, `chair`, `picnic`, `beg` (near player holding cake), `game_lost`, `game_win`, `broom`, `statue`, `garage_kit`.
- **Per-cushion conditional animation**: append `$<cushion_model_id>` after `chair`, e.g., `chair$touhou_little_maid:moto` or `chair$touhou_little_maid:class_chair`.
- Scaffold automatically with `python3 scripts/scaffold_animations.py <pack_dir> --tlm`.

### Immersive Melodies (`animations/im.animation.json`, YSM 2.6.0+)
- Dedicated file `"im": "animations/im.animation.json"` covering 11 instruments.
- Reactive Molang variables for animating hands/bellows/strings in sync with music:
  - `ctrl.im_pitch` (`0..2`), `ctrl.im_volume` (`0..2`), `ctrl.im_current` (`0..1`), `ctrl.im_delta` (ms since last note), `ctrl.im_time` (ms since playback start).

### Movement & Utility Mods
- **ParCool**: `"parcool": "animations/parcool.animation.json"` (parkour vaults, wall-run, cat-leap, roll).
- **Carry On**: `"carryon": "animations/carryon.animation.json"` (carrying blocks/entities).
- **SWEM Equestrian**: `"swem": "animations/swem.animation.json"` (equestrian riding poses).
- **Create 6.x**: Chain-conveyor / chain-hanging animation support added in YSM 2.5.0.

## 6. Projectile & Vehicle Model Replacement (YSM 2.5.0+)

In `ysm.json`, add `files.projectiles` and/or `files.vehicles` arrays. Each entry matches one or more entity IDs (or entity tags in 2.5.2+) and supplies its own Bedrock model, texture, animation, and optional `projectile.main` / `vehicle.main` controller:

```json
"projectiles": [
  {
    "match": ["minecraft:arrow", "minecraft:spectral_arrow"],
    "model": "models/custom_arrow.json",
    "texture": "textures/custom_arrow.png",
    "animation": "animations/arrow.animation.json"
  }
],
"vehicles": [
  {
    "match": ["minecraft:boat"],
    "model": "models/custom_boat.json",
    "texture": "textures/custom_boat.png",
    "animation": "animations/boat.animation.json",
    "animation_controllers": ["controller/vehicle_controller.json"]
  }
]
```

> When a player fires a projectile or mounts a vehicle, the player's `v.roaming.*` variables are automatically copied to that entity so projectile/mount appearances can stay synchronized with the player's wheel toggles.
