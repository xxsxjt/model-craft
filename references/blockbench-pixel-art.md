# Blockbench Pixel Art and Modeling Discipline

Battle-tested rules for translating anime character turnarounds into cohesive Minecraft YSM models.

## 1. Reference Breakdown Protocol (Front View Priority)

1. Crop and inspect the reference art in three horizontal bands (Head/Shoulders, Torso/Sleeves/Waist, Skirt/Legs/Boots) before editing any geometry.
2. List asymmetrical details explicitly (left vs. right thigh straps, earrings, hairpins, waist scabbard side, shoulder emblems).
3. **Front View is authoritative**: When Front, Side, and Back turnaround views disagree on hem height, proportion, or trim placement, follow the Front View and reconcile Side/Back to match it.

## 2. Anti-Regression Lock Protocol

Before modifying any existing model:

1. Write down a **Protected List** (components that already look good, such as face, hair flow, hat embroidery, boots) and treat them as read-only.
2. Never delete well-crafted geometry or hand-painted textures to replace them with procedural box stacks.
3. Make surgical, targeted edits only on verified defects, and inspect 2x close-up crops against the prior version before keeping any change.

## 3. Unified Pixel Grain and Color Ramps

- **Overall shape via geometry, surface detail via texture**: Avoid stacking dozens of tiny thick blocks for delicate trim or lace; use clean alpha-cutout planes instead.
- **No resolution split on the same garment**: Keep front, side, and back panels of a coat or dress at the same texel density (for example, `256x256` throughout if the base rig's front coat is `256x256`, or `512x512` throughout if the base is `512x512`).
- **Exception for floating translucent magic accessories**: Independent floating accessories (such as shattered crystal halos) may use a lossless `NEAREST`-upscaled `1024x1024` canvas (`64x` on the accessory while the character body remains crisp `32x`).
- **Restrained color ramps**: Start from midtone, add one shadow and one highlight with subtle hue shifting, and avoid noisy 1px speckle clutter on narrow limbs.

## 4. Cloth Drape and Thin-Plane UV Math

- **Multi-stage gravity drape**: Long capes, coats, and butterfly skirts look stiff if upper and lower panels share the same high flare angle (for example `-28` deg -> `-17` deg). Soften the lower segment toward vertical under gravity (`-20` deg -> `-6` deg), recomputing the lower segment's hinge pivot from the rotated bottom center of the upper segment with `0.2u` overlap to prevent seam gaps.
- **Sideways A-line vs. side-view depth**: To achieve a graceful wide A-line silhouette in Front/Back without looking stiff in True Side `90 deg`, keep `rot_x` soft under gravity and add subtle outward `rot_z` fan (`6-10` deg) on left/right outer wing panels.
- **Asymmetric thin panes**: On thin planes visible from both front and back, mirror `north` UV horizontally against `south`:
  - `south`: `{"uv": [u0, v0], "uv_size": [uw, vh]}`
  - `north`: `{"uv": [u0 + uw, v0], "uv_size": [-uw, vh]}`
- **Curved katana/tachi proportions**: Keep blades flat and wide (`~0.24u` thick x `1.4u` wide, never square needle shapes), curve smoothly across 3-4 segments (`-2 -> -8 -> -14.5 -> -18.5` deg), and use an alpha-cutout curved kissaki tip.
