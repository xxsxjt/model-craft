# Minecraft 3D Blocks, Items, Entities, Bosses & VFX Reference

Engineering and art standards for non-YSM Minecraft 3D assets (Java Edition / NeoForge / Forge / Fabric / Blockbench `.bbmodel`).

## 1. 3D Block & Item JSON Models (`scripts/audit_mc_json.py`)

Audit any `models/block/*.json` or `models/item/*.json` automatically:

```bash
python3 scripts/audit_mc_json.py path/to/models/block/
python3 scripts/audit_mc_json.py path/to/alchemy_furnace.json
```

### Core Rules
1. **No `uv_aspect_squash`**: Never write full-canvas `"uv": [0, 0, 16, 16]` on thin edges, trim strips, or narrow pillars. Each face's UV span `(abs(u2-u1), abs(v2-v1))` must match its geometric face dimensions `(fw, fh)` within reasonable tolerance (or omit `uv` so Minecraft auto-maps world pixels 1:1).
2. **No `multi_part_single_texture`**: Any 3D prop/block with `elements >= 4` must split physical materials into dedicated texture channels (`#top`, `#front`, `#side`, `#leg`, `#metal`), never mapping one flat front illustration across every part.
3. **16×16 JAPPA World-Block Discipline**: Keep world block face textures at crisp `16×16` pixel density (6–12 restrained palette tones) so custom blocks blend naturally beside vanilla stone, wood, and furnaces. Reserve `32×32` for complex inventory item icons (and up to `128×128` only for flagship boss weapons).
4. **Java Rotation Constraints**: Standard Minecraft block/item JSON elements only allow single-axis rotation angles in `{-45, -22.5, 0, 22.5, 45}` (unless using newer custom loaders).

## 2. Boss & Multi-Tier Entity Rigging (`.bbmodel` -> Java `LayerDefinition`)

- **Preserve Parent-Child Pivot Trees**: Export `.bbmodel` into nested `PartDefinition` hierarchies without flattening rotations so multi-segment capes, pauldrons, and orbiting weapon rings animate cleanly.
- **3-Stage Delayed-Phase Cape + Leg-Compensated Skirt Armor**: Split long cloaks into upper/mid/lower bones with phase lag; drive front/side skirt armor from thigh pitch with clamped limits so sprinting or leaping never clips legs.
- **Anti-Inward-Knee (`ModelPart`) Stance Formula**: In Minecraft's entity coordinate frame (facing `-Z`, `+Y` down, right leg at `-X`), negative `yRot`/`zRot` on the right leg twists knees inward. Use slight positive `yRot (+0.12F)` + `zRot (+0.07F)` on the right thigh and counter-rotate the shin (`zRot = -0.07F`), mirrored for the left leg.
- **Two-Phase Boss Visual Restraint**: Keep Phase 1 silhouettes clean and readable (low glow, restrained aura); reserve multi-ring halos, orbiting sword gates, and high-contrast emissive textures for Phase 2 (`<= 50% HP`). Cut cheap opaque cocoons that obscure the core silhouette.
- **Static Part Integrity Gate**: Keep a script/test verifying every `ModelPart.getChild(...)` path exists in `LayerDefinition` so resource reloads never crash.

## 3. Feathered VFX, Particles & Vanilla+ GUI Craft

- **Feathered Cross-Plane VFX**: Replace solid cubes and 1px wireframes with **edge-feathered translucent textures (`alpha -> 0`) on crossed curved/planar quads** for sword arcs, beams, and ground sigils.
- **Anti-First-Person-Spam Particles**: Keep persistent trail particles low near ankle height (`y + 0.15..0.45`), throttled (`>= 24 ticks`), with smooth alpha fade within `1.5` blocks of the camera. Give each particle type a distinct `32×32` silhouette (dark core + bright edge) instead of reusing generic white dots.
- **Vanilla+ Machine GUI**: Match vanilla 3D beveled borders (`176×166` container with light readable frame + recessed dark reaction niche), place control buttons in a clean `24px` right-side beveled tab (`x=174..199`) with pixel icons, and draw subtle `12×12` ghost icons in empty input slots.
