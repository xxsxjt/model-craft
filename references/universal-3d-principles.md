# Universal 3D Modeling, Rigging & Texture Craft Principles

Engine-agnostic engineering and artistic discipline for AI agents and human artists building, refining, and auditing 3D assets across **Blender, Godot, Unity, Unreal, Three.js / glTF 2.0, Blockbench, and Minecraft (Java / Bedrock / YSM)**.

## 1. Visual Hierarchy & Incremental Refinement

1. **Front-View Priority**: When turnaround sheets (Front / Side / Back) conflict on silhouette, sleeve width, collar depth, or hem length, treat **Front View** as authoritative and align Side/Back to match.
2. **3-Band Reference Inspection**: Never eyeball a full character or prop from a thumbnail. Inspect upper (head/hat/collar), middle (torso/arms/waist), and lower (skirt/legs/boots) regions separately before modeling.
3. **Protected-List Incremental Surgery**: When refining an existing model, lock already-good geometry and UV islands as read-only. Never destructively rebuild good handcrafted parts with rough procedural boxes.
4. **Standalone 1:1 Visual Self-Audit**: Render orthographic Front (`0°`), True Side (`90°`), and Back (`180°`) views at true 1:1 aspect ratio after every structural edit. If an edit degrades silhouette or readability, roll it back immediately.

## 2. Coordinate Systems, Handedness & UV Conventions

| Engine / Format | Up Axis | Forward Axis | Handedness | UV Origin (`v=0`) |
| --- | --- | --- | --- | --- |
| **glTF 2.0 / Three.js / Godot / Bedrock / YSM** | `+Y` | `-Z` (or `+Z` in glTF) | Right-handed | Top-Down (Bedrock/glTF) / Bottom-Up (WebGL `1 - v`) |
| **Blender** | `+Z` | `-Y` | Right-handed | Bottom-Up |
| **Unity** | `+Y` | `+Z` | Left-handed | Bottom-Up |
| **Unreal Engine** | `+Z` | `+X` | Left-handed | Top-Down |

- **Never flip a single axis naively in a viewer or exporter** without transforming rotation signs; flipping `Z -> -Z` breaks handedness and inverts skirt/cape angles.
- **UV Vertical Flip**: Always verify `1 - v / texH` when bridging Top-Down JSON formats (Minecraft / Bedrock / glTF) to Bottom-Up WebGL/OpenGL renderers.

## 3. Topology, Rigging & Dynamic Cloth

1. **Preserve Pivot & Parent-Child Hierarchies**: Never flatten bone hierarchies on export. Keep local pivots at natural anatomical joints (shoulders, elbows, hips, waist, knees) so animation interpolation never detaches capes, shoulder pads, or floating rings.
2. **Root Motion on `root`**: Apply whole-body vertical/horizontal displacement (leaps, hovers, ground slams) to the outermost `root` bone—never lift only the torso while leaving legs or props behind.
3. **Soft Multi-Stage Cloth Drape**: Build long capes, coats, and skirts as 2–3 overlapping segments with decreasing outward tilt (e.g., `-18° -> -7°`) and delayed phase sway rather than stiff straight boards.
4. **4-Quadrant Anti-Clipping Skirts**: Split waist-mounted skirts into articulated `Front / Back / Left / Right` child bones under a single parent toggle root so front panels lift forward ahead of swinging thighs, back panels billow backward with speed, and side panels flare outward cleanly.
5. **Preserve Inner Layers Under Toggleable Clothing**: Any removable hat, cape, coat, or outer skirt must sit over complete inner geometry so toggling it off never exposes hollow voids.

## 4. Textures, Texel Density & Lighting Safety

1. **Consistent Texel Density**: Keep pixel/texel density uniform across front, side, and back faces of the same garment or prop. Never pair coarse 16x front panels with 64x back panels on the same outfit.
2. **Prevent UV Aspect Squash (`uv_aspect_squash`)**: Never stretch a full square UV `[0, 0, 16, 16]` onto a thin edge or slender pillar; match UV aspect ratio `(uw / vh)` to geometric face ratio `(fw / fh)`.
3. **Multi-Material Separation (`multi_part_single_texture`)**: Multi-part props and furniture (`>= 4` elements) must separate distinct physical materials (wood, metal, cloth, trim) instead of projecting one front illustration onto every face.
4. **Preserve Luminance Variance (Avoid Flat Bucket-Fill)**: Keep multi-tone hue-shifted shading (`luma_std ~ 25–35`, warm highlights / cool or saturated shadows). Replacing shaded hair or cloth UVs with a single flat RGB turns 3D geometry into blocky plastic chunks.
5. **Binary Cutout vs. Feathered VFX**:
   - Keep character/prop silhouettes crisp (`alpha = 0` or `255`) for fast opaque/cutout GPU rendering and clean depth sorting.
   - Use smooth `alpha -> 0` feathered gradients on crossed translucent planes strictly for magic VFX (slashes, beams, halos, ripples) to avoid harsh 1px wireframe edges.
6. **Normal & Mirror Integrity**: Never leave negative-scale mirroring or Box-UV `"mirror": true` flags on Per-Face UV meshes without recalculating face normals, or directional lighting will shade the surface black.
