# Universal Mesh Export & Engine Pipeline (glTF 2.0 / OBJ / Blender / Godot / Unity / Three.js)

Practical checklist and CLI verification workflow for general 3D assets outside Minecraft.

## 1. Automated Mesh Audit (`scripts/audit_mesh.py`)

Run before exporting or importing any `.obj`, `.gltf`, or `.glb` asset:

```bash
python3 scripts/audit_mesh.py path/to/model.glb
python3 scripts/audit_mesh.py path/to/model.gltf
python3 scripts/audit_mesh.py path/to/model.obj
```

Checks performed:
- Vertex, triangle/face, mesh, node, and material counts
- Axis-aligned bounding box (`min`, `max`, `size`), ground alignment (`min_y` offset from `0.0`), and real-world scale sanity (`1 unit = 1m` for glTF/Godot/Unity)
- Missing normals or UV channels
- Degenerate zero-area triangles (`.obj`) and out-of-bounds UV checks
- glTF 2.0 structural references (external buffers/images existence, non-empty primitives, skin/joint counts)

## 2. Blender -> glTF 2.0 Export Checklist

- **Apply Scale (`Ctrl+A -> Scale`)** before export so no node carries non-uniform or negative scale (negative scale flips winding order and normals in WebGL/Godot/Unity).
- **Origin at Ground Center**: Place character/prop pivot at `(0, 0, 0)` on the floor plane (`min_y = 0`) facing forward (`+Y` in Blender -> `+Z`/`-Z` on glTF export depending on `+Y Up` setting).
- **PBR Channel Packing**: glTF 2.0 packs `Occlusion (R)`, `Roughness (G)`, and `Metallic (B)` into one `metallicRoughnessTexture` (`ORM`). Keep albedo textures in `sRGB` and normal/ORM maps in `Linear` color space.
- **Alpha Modes**: Prefer `OPAQUE` or `MASK` (`alphaCutoff = 0.5`) for foliage, hair cards, and clothing lace; reserve `BLEND` only for glass and magic VFX to prevent transparent sorting glitches.

## 3. Target Engine Notes

- **Godot 4 (`Compatibility` / `Forward+`)**: Imports `.glb` natively with full skeleton, blend shapes, and `AnimationPlayer`; keep bone names clean ASCII without duplicate names.
- **Unity**: Standard `1 unit = 1m`, left-handed `+Y` up; import `.glb` (via glTFast) or `.fbx` with `Read/Write` disabled unless runtime mesh editing is needed.
- **Three.js / WebGL**: Use `THREE.ACESFilmicToneMapping` + `PMREMGenerator` or balanced Hemisphere + Directional + Rim lighting; set `NearestFilter` for crisp pixel-art textures and `SRGBColorSpace` for albedo maps.
