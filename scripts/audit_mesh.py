#!/usr/bin/env python3
"""Universal 3D Mesh Auditor for Wavefront .obj and glTF 2.0 (.gltf / .glb).

Zero heavy dependencies (Python stdlib only). Checks geometry scale, ground
alignment, degenerate triangles, missing normals/UVs, out-of-bounds UVs,
negative node scales, and glTF buffer/image reference integrity.

Usage:
  python3 scripts/audit_mesh.py path/to/model.obj
  python3 scripts/audit_mesh.py path/to/model.gltf
  python3 scripts/audit_mesh.py path/to/model.glb
"""

import argparse
import json
import math
import os
import struct
import sys


def audit_obj(path):
    issues = []
    warnings = []
    verts = []
    uvs = []
    normals = []
    faces = 0
    tris = 0
    degen = 0
    missing_uv = 0
    missing_norm = 0
    invalid_indices = 0
    oob_uv = 0
    materials = set()

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            line = raw.partition("#")[0].strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            cmd = parts[0]
            if cmd == "v" and len(parts) >= 4:
                verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif cmd == "vt" and len(parts) >= 3:
                u, v = float(parts[1]), float(parts[2])
                uvs.append((u, v))
                if u < -0.05 or u > 1.05 or v < -0.05 or v > 1.05:
                    oob_uv += 1
            elif cmd == "vn" and len(parts) >= 4:
                normals.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif cmd == "usemtl" and len(parts) >= 2:
                materials.add(parts[1])
            elif cmd == "f" and len(parts) >= 4:
                faces += 1
                idx_list = []
                for tok in parts[1:]:
                    segs = tok.split("/")
                    for field, count in zip(segs, (len(verts), len(uvs), len(normals))):
                        if field and (int(field) == 0 or abs(int(field)) > count):
                            invalid_indices += 1
                    vi = int(segs[0])
                    vi = vi - 1 if vi > 0 else len(verts) + vi
                    idx_list.append(vi)
                    if len(segs) < 2 or not segs[1]:
                        missing_uv += 1
                    if len(segs) < 3 or not segs[2]:
                        missing_norm += 1
                for i in range(1, len(idx_list) - 1):
                    tris += 1
                    i0, i1, i2 = idx_list[0], idx_list[i], idx_list[i + 1]
                    if i0 == i1 or i1 == i2 or i0 == i2:
                        degen += 1
                    elif 0 <= i0 < len(verts) and 0 <= i1 < len(verts) and 0 <= i2 < len(verts):
                        a, b, c = verts[i0], verts[i1], verts[i2]
                        ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
                        ac = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
                        cx = ab[1] * ac[2] - ab[2] * ac[1]
                        cy = ab[2] * ac[0] - ab[0] * ac[2]
                        cz = ab[0] * ac[1] - ab[1] * ac[0]
                        if math.sqrt(cx * cx + cy * cy + cz * cz) < 1e-8:
                            degen += 1

    if not verts or faces == 0:
        issues.append("Empty mesh: zero vertices or zero faces.")
    if invalid_indices:
        issues.append(f"Invalid OBJ vertex, UV or normal indices: {invalid_indices}.")
    if degen > 0:
        warnings.append(f"Found {degen} degenerate (zero-area) triangles.")
    if missing_uv > 0 and not uvs:
        warnings.append("Mesh has no UV coordinates (`vt`).")
    if missing_norm > 0 and not normals:
        warnings.append("Mesh has no explicit vertex normals (`vn`).")
    if oob_uv > 0:
        warnings.append(f"Found {oob_uv} UV coordinates outside [0, 1] (verify tiling intent).")

    bbox_str = "N/A"
    if verts:
        xs = [v[0] for v in verts]
        ys = [v[1] for v in verts]
        zs = [v[2] for v in verts]
        sx, sy, sz = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
        bbox_str = f"size=({sx:.3f}, {sy:.3f}, {sz:.3f}) min_y={min(ys):.3f}"
        if abs(min(ys)) > 0.05:
            warnings.append(f"Model base is not resting on y=0 (min_y={min(ys):.3f}).")

    print(f"=== OBJ AUDIT: {path} ===")
    print(f"  Geometry : {len(verts)} verts, {faces} faces ({tris} tris), {len(materials)} materials")
    print(f"  Bounds   : {bbox_str}")
    print(f"  Channels : uvs={len(uvs)}, normals={len(normals)}, degenerate_tris={degen}")
    for w in warnings:
        print(f"  [WARN]  {w}")
    for e in issues:
        print(f"  [ERROR] {e}")
    if not issues:
        print("  [PASS] Zero critical mesh integrity errors.")
    return issues, warnings


def load_gltf_json(path):
    if os.fspath(path).lower().endswith(".glb"):
        with open(path, "rb") as f:
            header = f.read(12)
            if len(header) < 12:
                raise ValueError("Truncated GLB header")
            magic, version, _ = struct.unpack("<4sII", header)
            if magic != b"glTF":
                raise ValueError("Invalid GLB magic header")
            chunk_len, chunk_type = struct.unpack("<II", f.read(8))
            if chunk_type != 0x4E4F534A:
                raise ValueError("First GLB chunk is not JSON")
            return json.loads(f.read(chunk_len).decode("utf-8"))
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def audit_gltf(path):
    issues = []
    warnings = []
    data = load_gltf_json(path)
    base_dir = os.path.dirname(os.path.abspath(path))

    asset = data.get("asset", {})
    ver = asset.get("version", "unknown")
    meshes = data.get("meshes", [])
    nodes = data.get("nodes", [])
    materials = data.get("materials", [])
    skins = data.get("skins", [])
    anims = data.get("animations", [])
    buffers = data.get("buffers", [])
    images = data.get("images", [])

    if not str(ver).startswith("2."):
        warnings.append(f"Non-glTF-2.0 version declared: {ver}")
    if not meshes:
        issues.append("glTF contains zero meshes.")

    # Check external URIs
    for kind, items in (("buffer", buffers), ("image", images)):
        for idx, it in enumerate(items):
            uri = it.get("uri")
            if uri and not uri.startswith("data:"):
                fp = os.path.join(base_dir, uri)
                if not os.path.exists(fp):
                    issues.append(f"Missing external {kind}[{idx}] URI: {uri}")

    # Check negative scale on nodes (causes inverted face normals!)
    neg_scale_nodes = []
    for idx, n in enumerate(nodes):
        sc = n.get("scale")
        if sc and any(v < 0 for v in sc):
            neg_scale_nodes.append(n.get("name", f"node_{idx}"))
    if neg_scale_nodes:
        issues.append(
            f"Negative node scale detected on {neg_scale_nodes[:8]} "
            "(flips face winding & normals in WebGL/Godot/Unity; apply scale in Blender before export)."
        )

    # Check mesh primitive attributes
    prim_cnt = 0
    no_uv = 0
    no_norm = 0
    for m in meshes:
        for pr in m.get("primitives", []):
            prim_cnt += 1
            attrs = pr.get("attributes", {})
            if "POSITION" not in attrs:
                issues.append(f"Primitive in mesh `{m.get('name', '?')}` missing POSITION attribute.")
            if "NORMAL" not in attrs:
                no_norm += 1
            if "TEXCOORD_0" not in attrs:
                no_uv += 1
    if meshes and not prim_cnt:
        issues.append("glTF contains no mesh primitives.")
    if no_norm > 0:
        warnings.append(f"{no_norm}/{prim_cnt} primitives missing NORMAL attribute.")
    if no_uv > 0:
        warnings.append(f"{no_uv}/{prim_cnt} primitives missing TEXCOORD_0 UV attribute.")

    print(f"=== GLTF AUDIT: {path} ===")
    print(f"  Version  : glTF {ver} | generator={asset.get('generator', 'unknown')}")
    print(f"  Scene    : {len(nodes)} nodes, {len(meshes)} meshes ({prim_cnt} primitives), {len(materials)} materials")
    print(f"  Rigging  : {len(skins)} skins, {len(anims)} animations, {len(images)} images")
    for w in warnings:
        print(f"  [WARN]  {w}")
    for e in issues:
        print(f"  [ERROR] {e}")
    if not issues:
        print("  [PASS] Zero critical glTF integrity errors.")
    return issues, warnings


def main():
    ap = argparse.ArgumentParser(description="Universal 3D mesh auditor for .obj, .gltf, and .glb files.")
    ap.add_argument("path", help="Path to .obj, .gltf, or .glb file")
    args = ap.parse_args()
    ext = os.path.splitext(args.path)[1].lower()
    try:
        if ext == ".obj":
            issues, _ = audit_obj(args.path)
        elif ext in (".gltf", ".glb"):
            issues, _ = audit_gltf(args.path)
        else:
            sys.exit(f"[ERROR] Unsupported mesh extension `{ext}`. Expected .obj, .gltf, or .glb.")
    except (OSError, ValueError, TypeError, AttributeError, struct.error) as exc:
        sys.exit(f"[ERROR] Invalid mesh: {exc}")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
