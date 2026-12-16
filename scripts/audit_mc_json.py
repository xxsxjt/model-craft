#!/usr/bin/env python3
"""Minecraft 3D Block & Item JSON Model Auditor.

Audits single or directory trees of Minecraft Java block/item JSON models for:
  1. `uv_aspect_squash`: stretched UVs (e.g. [0,0,16,16] on thin edges/pillars)
  2. `multi_part_single_texture`: complex props (elements >= 4) reusing 1 single texture
  3. Unresolved `#texture` aliases
  4. Out-of-range Java rotation angles (outside -45, -22.5, 0, 22.5, 45)
  5. Out-of-bounds element coordinates (outside [-16, 32])

Usage:
  python3 scripts/audit_mc_json.py path/to/models/block/
  python3 scripts/audit_mc_json.py path/to/furnace.json
"""

import argparse
import json
import os
import sys

VALID_ANGLES = {-45.0, -22.5, 0.0, 22.5, 45.0}


def face_dims(face_name, size):
    dx, dy, dz = size
    if face_name in ("north", "south"):
        return dx, dy
    if face_name in ("east", "west"):
        return dz, dy
    return dx, dz


def audit_model_file(path):
    issues = []
    warnings = []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    textures = data.get("textures", {})
    elements = data.get("elements", [])
    if not elements:
        return issues, warnings

    used_tex = set()
    squash_hits = []
    bad_angles = 0
    oob_coords = 0
    missing_aliases = set()

    for idx, el in enumerate(elements):
        fr = el.get("from", [0, 0, 0])
        to = el.get("to", [0, 0, 0])
        size = [abs(to[i] - fr[i]) for i in range(3)]
        if any(v < -16.0 or v > 32.0 for v in fr + to):
            oob_coords += 1

        rot = el.get("rotation")
        if isinstance(rot, dict) and "angle" in rot:
            ang = float(rot["angle"])
            if ang not in VALID_ANGLES:
                bad_angles += 1

        for fname, fdata in el.get("faces", {}).items():
            tex_ref = fdata.get("texture", "")
            if tex_ref.startswith("#"):
                alias = tex_ref[1:]
                used_tex.add(alias)
                if alias not in textures and alias != "particle":
                    missing_aliases.add(alias)
            uv = fdata.get("uv")
            if isinstance(uv, list) and len(uv) == 4:
                uw = abs(uv[2] - uv[0])
                vh = abs(uv[3] - uv[1])
                fw, fh = face_dims(fname, size)
                if fdata.get("rotation", 0) in (90, 270):
                    uw, vh = vh, uw
                if fw > 0.25 and fh > 0.25 and uw > 0.1 and vh > 0.1:
                    geo_ratio = fw / fh
                    uv_ratio = uw / vh
                    distortion = max(geo_ratio / uv_ratio, uv_ratio / geo_ratio)
                    if distortion > 2.2:
                        squash_hits.append(f"elements[{idx}].{fname} face={fw:g}x{fh:g} uv={uw:g}x{vh:g}")

    if missing_aliases:
        issues.append(f"Unresolved #texture aliases: {sorted(missing_aliases)}")
    if oob_coords > 0:
        issues.append(f"{oob_coords} element(s) exceed Minecraft [-16, 32] coordinate bounds.")
    if bad_angles > 0:
        warnings.append(f"{bad_angles} element(s) use non-standard Java rotation angles (not in +/-45, +/-22.5, 0).")
    if squash_hits:
        warnings.append(f"[uv_aspect_squash] {len(squash_hits)} face(s) have >2.2x UV aspect distortion. "
                        f"Review sampled pixels before editing: {'; '.join(squash_hits[:3])}")

    real_textures = {k: v for k, v in textures.items() if k != "particle"}
    unique_paths = {v for v in real_textures.values() if isinstance(v, str)}
    if len(elements) >= 4 and len(unique_paths) == 1 and len(used_tex) <= 1:
        warnings.append(
            f"[multi_part_single_texture] {len(elements)} elements all share 1 texture `{next(iter(unique_paths))}`; "
            "consider splitting distinct materials (#top/#side/#metal/#leg)."
        )

    return issues, warnings


def main():
    ap = argparse.ArgumentParser(description="Audit Minecraft 3D block/item JSON models.")
    ap.add_argument("path", help="Path to a .json model file or directory of .json models")
    args = ap.parse_args()

    targets = []
    if os.path.isdir(args.path):
        for r, _, fs in os.walk(args.path):
            for fn in sorted(fs):
                if fn.endswith(".json"):
                    targets.append(os.path.join(r, fn))
    elif os.path.isfile(args.path):
        targets.append(args.path)
    else:
        print(f"[ERROR] Path not found: {args.path}", file=sys.stderr)
        sys.exit(1)

    if not targets:
        sys.exit("No JSON models found")
    total_issues = 0
    total_warnings = 0
    for fp in targets:
        try:
            issues, warnings = audit_model_file(fp)
        except (OSError, ValueError, AttributeError, IndexError, TypeError) as exc:
            issues, warnings = [f"Invalid model: {exc}"], []
        total_issues += len(issues)
        total_warnings += len(warnings)
        if issues or warnings or len(targets) == 1:
            print(f"=== MC JSON AUDIT: {fp} ===")
            for w in warnings:
                print(f"  [WARN]  {w}")
            for e in issues:
                print(f"  [ERROR] {e}")
            if not issues and not warnings:
                print("  [PASS] Clean 3D model.")

    print(f"Scanned {len(targets)} model(s): errors={total_issues}, warnings={total_warnings}")
    sys.exit(1 if total_issues else 0)


if __name__ == "__main__":
    main()
