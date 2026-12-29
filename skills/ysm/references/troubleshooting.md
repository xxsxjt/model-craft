# YSM In-Game Troubleshooting Catalog (YSM 2.3 – 2.6.5)

Verified root causes and exact fixes for the most common YSM / GeckoLib / Blockbench bugs across Minecraft `1.20.1`, `1.21.1`, and `26.1.2`.

## 1. Single-Side Black or Dark-Grey Shadow In-Game (Shoe, Leg, or Arm)

- **Symptom**: In offline previews both legs/shoes look bright white, but inside Minecraft one side (typically the right foot/shoe) renders dark grey or black.
- **Root Cause**: Cubes inherited `"mirror": true` from a Box-UV base rig and were later converted to Per-Face UV (`"uv": {"north": ...}`). In Bedrock/GeckoLib/YSM, `"mirror": true` is only valid for Box UV; on Per-Face UV it inverts the face lighting normals so directional sunlight shades the surface as if facing away.
- **Fix**: Strip `"mirror"` from every cube where `isinstance(cube["uv"], dict)`. Run `python3 scripts/audit_ysm.py <pack_dir> --fix`.

## 2. Invisible Held Weapon When Holding Any `SwordItem`

- **Symptom**: Equipping a sword makes the player swing empty air unless manually toggling the wheel to "default sword".
- **Root Cause**: A rig's `hold_mainhand:sword` animation conditionally scales `RightHandLocator` (or its parent wrapper) to `0` by default to swap in a custom weapon bone, but that custom weapon bone has 0 cubes.
- **Fix**: Either populate the character's custom 3D weapon bone, or invert the conditional scale expression in `animations/arm.animation.json` so `RightHandLocator` stays visible by default.

## 3. Curved Blade Held Sideways or Reversed (Reverse-Blade / Sickle)

- **Symptom**: A katana's curve faces sideways in Front view or bends downward like a sickle in Side view.
- **Root Cause**: Hand-mounted weapon bones often carry a non-zero bind rotation around X/Z. Building a curved blade directly in that rotated bone's raw space puts the wide face 90 deg off the vertical swing plane.
- **Fix**: Mount the katana cubes on a child bone (such as `KatanaOrient`) with `pivot = <weapon_bone>.pivot` and `rotation = [0, -90, 0]` (or `[0, 90, 0]` depending on edge sign) and verify in `90 deg True Side` that the convex cutting edge faces forward and the tip curves upward.

## 4. SlashBlade Combos Ignored (Falls Back to Flat Swing)

- **Symptom**: `slashblade.animation.json` is registered, yet SlashBlade still plays only the legacy flat swing.
- **Root Cause**: YSM 2.3.0+ requires **all 4** locators (`BladeLocator` in right hand, `SheathLocator` & `LeftWaistLocator` in left hand, `RightWaistLocator` on `UpperBody`) to exist simultaneously. Missing even one forces fallback.
- **Fix**: Add all 4 locators and verify with `python3 scripts/audit_ysm.py <pack_dir>`. Use `/ysmclient molang watch add post "SB" ctrl.slashblade_animation` + `Alt+B` in-game to confirm active combo names.

## 5. `ysm.particle` / `ysm.play_sound` Stop Firing After Upgrading to YSM 2.5+

- **Symptom**: Particle or audio Molang expressions embedded in continuous bone rotation/position fields worked on older builds or fail silently on YSM 2.5.0+.
- **Root Cause**: YSM 2.5.0 restricted side-effecting Molang calls (`ysm.particle`, `ysm.play_sound`, etc.) to **animation command keyframes**, **animation controller `on_entry`/`on_exit`**, **custom GUI**, or **execute commands**. Unapplied multi-animation states also skip execution.
- **Fix**: Move particle and audio calls into animation timeline command keyframes or controller `on_entry`/`on_exit` blocks.

## 6. FPS Drop on Semi-Transparent Models in YSM 2.6.5+

- **Symptom**: Models with large translucent gradients or feathered alpha edges cause noticeable framerate drops compared to opaque models.
- **Root Cause**: YSM 2.6.5 added opaque-model rendering optimizations; textures containing semi-transparent pixels (`0 < alpha < 255`) bypass the fast path and increase overdraw cost.
- **Fix**: Keep garment and hair cutouts crisp (`alpha = 0` or `255`) and restrict true semi-transparency to small dedicated magic accessories. `audit_ysm.py` reports `semi_alpha%` automatically.

## 7. Better Combat Off-Hand Attack Triggers Main-Hand Pose

- **Symptom**: Custom Better Combat controller plays the right-hand swing even during an off-hand strike.
- **Root Cause**: `ctrl.bcombat_attack_animation` returns the attack animation name without distinguishing main hand vs off hand.
- **Fix**: Always combine `ctrl.bcombat_attack_animation` with `ysm.swinging_arm == 0` (main hand) or `ysm.swinging_arm == 1` (off hand).

## 8. Orphan Parent Bones / Detached Knees or Boots

- **Symptom**: Lower legs or boots detach, freeze at world origin, or fail to animate when walking.
- **Root Cause**: Deleting intermediate stocking or leg-overlay bones without reparenting child lower-leg bones back to their parent leg bone.
- **Fix**: Always run `python3 scripts/audit_ysm.py <pack_dir> --fix` and require `orphans == 0` before packing.

## 9. Missing Native Face/Body Pixels After Repainting Texture

- **Symptom**: Random body parts, eyebrows, or boots turn transparent or pick up wrong colors.
- **Root Cause**: Wiping an entire lower texture quadrant without checking where retained bones map their UVs. Many base rigs still store active native pixels in the lower-left quadrant (`x < W/2, y >= H/2`) and upper part of the lower-right quadrant.
- **Fix**: Run `audit_ysm.py` and scan all retained bones' UV bounds first; paint new textures strictly in verified unused space.

## 10. Mirrored Left/Right Handedness in Preview Renders

- **Symptom**: A right-hand weapon appears on the viewer's right in Front `0 deg` preview (looking left-handed).
- **Root Cause**: Negating `X` during orthographic Front projection horizontally flips the character. In Bedrock coordinates facing `-Z`, `-X` is the character's right side (viewer's left in Front view) and `+X` is the character's left side (viewer's right in Front view).
- **Fix**: Use `scripts/render_3view.py` with default true handedness (`+X` on viewer's right) and always verify asymmetrical props against `RightHand` (`X < 0`) and `LeftHand` (`X > 0`).


## 8. High-Craftsmanship Silhouette & Anti-Regression Rules (v1.3.0)

1. **Never Build Long Skirts as Single Rigid Straight-Cut Planks**: Any dress/skirt longer than ~11.5 units must be split into **2 articulated vertical tiers** (`Upper` at waist + `_Lower` child bone hinged at knee height with delayed-phase `parallel4` Molang), AND the bottom hem texture must use **binary `alpha = 0` scalloped/ruffled lace cutouts** rather than a flat straight rectangular edge.
2. **Back Hair (`HairBack` → `LongBackHair`) Continuity**:
   - Never replace cascading back hair with 12 separated dark-bordered vertical cylinders ("fence-post/bamboo pipes"). Use overlapping thin curved hair sheets (`thickness ~0.34`, fanned around the head) with fine multi-strand vertical shading.
   - Compensate directional-lighting brightness on downward/backward-tilted `LongBackHair` sheets so they blend seamlessly into `HairBack` with zero horizontal "mushroom-cap" luminance drop, and maintain full 18-tone shadow-to-highlight contrast (never wash hair out into flat pastel).
3. **Sculpted Footwear (Never Wrap Feet in a Giant Brick)**: When converting boots to low-cut loafers, keep the sculpted curved toe box, instep slope, arch, and slender heel (`LeftXiezi` + `LeftXieziDown`), paint inner `LeftFoot`/`RightFoot` to match the stocking color (zero bare ankle gap), and never hide clipping by wrapping the foot in a giant `4×2×6.8` rectangular box.
4. **Clean Stepped Hats (No `0° + 45°` Intersecting Squares)**: Never fake round berets or top hats by overlapping identical `0°` and `45°` cubes (which creates jagged star-gear edges and Z-fighting). Use clean stepped voxel tiers with dedicated `up`/`down` brim UVs, and always verify Back & Side views at 300% zoom for zero hair-crown poke-through.
5. **1-to-1 Part-by-Part Zoom Audit Before Delivery**: Always inspect 300% zoomed crops of **(a) Hat/Headband/Back-Hair**, **(b) Chest/Collar/Sleeves**, **(c) Skirt Front/Side/Back**, and **(d) Shoes Front/Side/Back** before delivering — never judge solely from a tiny full-body thumbnail.
