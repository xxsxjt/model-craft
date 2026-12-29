#!/usr/bin/env python3
"""YSM Model Integrity Auditor & Auto-Fixer (YSM 2.3 - 2.6.5 | MC 1.20.1 / 1.21.1 / 26.1.2).

Checks an unpacked YSM directory or .zip archive for common in-game bugs & quality issues:
  1. Orphan parent bones
  2. Per-Face UV cubes retaining `"mirror": true` (causes inverted lighting / black shadows in-game!)
  3. Out-of-bounds UV coordinates
  4. Dangling animation controller references (controller references an animation missing from animation JSONs)
  5. YSM 2.6.5 canonical slot key checks (`irons_spell_books`, `immersive_melodies`), SlashBlade 4-locator & TLM BackpackLocator checks
  6. Invisible held-item trap (`RightHandLocator` scaled to 0 by default)
  7. Texture size, quadrant pixel usage, texel density, YSM 2.6.5 semi-transparent pixel ratio, and geometry complexity warnings

Usage:
  python3 scripts/audit_ysm.py <pack_dir_or_zip> [--fix]
"""

import argparse
import io
import json
import os
import sys
import zipfile
from contextlib import ExitStack
from pathlib import Path

import numpy as np
from PIL import Image

if __package__:
    from .delivery import files_under
    from .render_3view import make_R_ysm
else:
    from delivery import files_under
    from render_3view import make_R_ysm


def _hat_box(cube):
    """Cube center, local axes and half widths in the shared bone frame."""
    size = np.asarray(cube['size'], dtype=float)
    center = np.asarray(cube['origin'], dtype=float) + size / 2
    pivot = np.asarray(cube.get('pivot', center), dtype=float)
    axes = make_R_ysm(cube.get('rotation') or [0, 0, 0])
    half = size / 2 + (cube.get('inflate') or 0)
    if not np.isfinite([center, pivot, half]).all():
        raise ValueError('Non-finite hat cube')
    if np.any(half <= 0):
        return None  # A plane may still be visible; it has no solid volume to test.
    return pivot + axes @ (center - pivot), axes, half


def _hat_overlap(left, right):
    """Positive-volume OBB overlap, excluding face contact within 1e-6 units."""
    ca, a, ha = left
    cb, b, hb = right
    cross = np.cross(a.T[:, None, :], b.T[None, :, :]).reshape(9, 3)
    axes = np.vstack((a.T, b.T, cross))
    lengths = np.linalg.norm(axes, axis=1)
    reach = np.abs(axes @ a) @ ha + np.abs(axes @ b) @ hb
    gap = reach - np.abs(axes @ (ca - cb))
    return np.all((lengths < 1e-10) | (gap > 1e-6 * lengths))


def _hat_evidence(cubes, straight, diagonal):
    """Bound pair work even for large imported models. Report incomplete coverage."""
    total = len(straight) * len(diagonal)
    angles = f'near-45 deg cube indices (zero-based): {diagonal[:8]} ({len(diagonal)} total)'
    if total > 4096:
        return f'{angles}; static overlap not tested ({total} pairs exceeds 4096)'
    boxes = {i: _hat_box(cubes[i]) for i in straight + diagonal}
    tested = hits = 0
    samples = []
    for i in straight:
        for j in diagonal:
            if boxes[i] is None or boxes[j] is None:
                continue
            tested += 1
            if _hat_overlap(boxes[i], boxes[j]):
                hits += 1
                if len(samples) < 4:
                    samples.append((i, j))
    return (f'{angles}; static overlaps: {hits}/{tested} tested pairs; '
            f'non-solid pairs skipped: {total - tested}; sample pairs (0, 45 deg): {samples}')


def load_pack_files(path, stack):
    """Returns (is_zip, list_files_fn, read_bytes_fn)."""
    if os.path.isdir(path):
        root = Path(path)
        members = {p.relative_to(root).as_posix(): p for p in files_under(root)}

        def read_bytes(rel):
            return members[rel].read_bytes() if rel in members else None

        def list_files():
            return sorted(members)

        return False, list_files, read_bytes
    elif zipfile.is_zipfile(path):
        zf = stack.enter_context(zipfile.ZipFile(path, "r"))
        names = sorted(zf.namelist())
        if len(names) != len(set(names)):
            raise ValueError("Duplicate ZIP member")
        prefix = ""
        if not any(n == "ysm.json" for n in names):
            for n in names:
                if n.endswith("/ysm.json"):
                    prefix = n[:-len("ysm.json")]
                    break

        def read_bytes(rel):
            key = prefix + rel
            return zf.read(key) if key in zf.namelist() else None

        def list_files():
            return [n[len(prefix):] for n in names if n.startswith(prefix) and not n.endswith("/")]

        return True, list_files, read_bytes
    else:
        raise FileNotFoundError(f"Not a directory or zip file: {path}")


def audit_pack(path, auto_fix=False):
    with ExitStack() as stack:
        try:
            return _audit_pack(path, auto_fix, stack)
        except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError,
                ZeroDivisionError, zipfile.BadZipFile) as exc:
            message = f"Invalid YSM input ({type(exc).__name__}): {exc}"
            print(f"[ERROR] {message}")
            return [message], []


def _audit_pack(path, auto_fix, stack):
    is_zip, list_files, read_bytes = load_pack_files(path, stack)
    if auto_fix and is_zip:
        print("[WARN] --fix only modifies unpacked directories; ignoring --fix on .zip archive.")
        auto_fix = False

    files = list_files()
    file_set = set(files)
    issues = []
    warnings = []
    warning_display = {}

    # 1. ysm.json
    ysm_raw = read_bytes("ysm.json")
    if not ysm_raw:
        issues.append("Missing ysm.json")
        ysm = {}
    else:
        ysm = json.loads(ysm_raw.decode("utf-8"), strict=False)

    spec_ver = ysm.get("spec", "legacy")
    files_sec = ysm.get("files", {})
    player_sec = files_sec.get("player", {})
    missing_refs = []

    # 2. Locate main model
    main_rel = player_sec.get("model", {}).get("main", "models/main.json")
    main_raw = read_bytes(main_rel)
    if not main_raw:
        issues.append(f"Missing main model: {main_rel}")
        for issue in issues:
            print(f"[ERROR] {issue}")
        return issues, warnings

    model = json.loads(main_raw.decode("utf-8"))
    geo = model["minecraft:geometry"][0]
    desc = geo["description"]
    uv_w = desc.get("texture_width", 256)
    uv_h = desc.get("texture_height", 256)
    bones = geo["bones"]
    bmap = {b["name"]: b for b in bones}
    if not bones or len(bmap) != len(bones):
        issues.append("Expected nonempty main skeleton with unique bone names")
    arm_bmap = {}
    arm_rel = player_sec.get("model", {}).get("arm")
    if arm_rel:
        arm_raw = read_bytes(arm_rel)
        if not arm_raw:
            missing_refs.append(f"model.arm -> {arm_rel}")
        else:
            try:
                arm_model = json.loads(arm_raw.decode("utf-8"))
                arm_geo = arm_model["minecraft:geometry"][0]
                arm_bmap = {b["name"]: b for b in arm_geo.get("bones", [])}
            except Exception as ex:
                issues.append(f"Invalid arm model JSON in {arm_rel}: {ex}")

    # Check orphan bones
    orphans = [b["name"] for b in bones if b.get("parent") and b["parent"] not in bmap]
    if orphans:
        issues.append(f"Orphan bones ({len(orphans)}): {orphans[:10]}")

    # Check mirror: true on Per-Face UV cubes (CRITICAL IN-GAME BLACK SHADOW BUG!)
    mirror_perface = []
    oob_uv = 0
    total_cubes = 0
    angled_cubes = 0
    for b in bones:
        for idx, c in enumerate(b.get("cubes", [])):
            total_cubes += 1
            rot = c.get("rotation")
            if rot and any(abs(v) > 0.1 for v in rot):
                angled_cubes += 1
            u = c.get("uv")
            if c.get("mirror") and isinstance(u, dict):
                mirror_perface.append((b["name"], idx))
                if auto_fix:
                    del c["mirror"]
            if isinstance(u, dict):
                for fd in u.values():
                    if isinstance(fd, dict) and "uv" in fd and "uv_size" in fd:
                        u0, v0 = fd["uv"]
                        uw, vh = fd["uv_size"]
                        if min(u0, u0 + uw) < -0.5 or max(u0, u0 + uw) > uv_w + 0.5 or min(v0, v0 + vh) < -0.5 or max(v0, v0 + vh) > uv_h + 0.5:
                            oob_uv += 1

    if mirror_perface and not auto_fix:
        issues.append(
            f"CRITICAL: {len(mirror_perface)} Per-Face UV cubes have `mirror: true` "
            f"(causes inverted normals / single-side black shadows in Minecraft!). Run with --fix."
        )
    elif mirror_perface and auto_fix:
        print(f"[FIXED] Stripped `mirror: true` from {len(mirror_perface)} Per-Face UV cubes.")

    if oob_uv > 0:
        warnings.append(f"Found {oob_uv} face UVs slightly outside [0..{uv_w}, 0..{uv_h}]")

    if total_cubes < 60:
        warnings.append(
            f"Low geometry complexity ({total_cubes} cubes). Anime YSM models typically need 60+ sculpted cubes; "
            "consider starting from `scripts/generate_base_rig.py` or adding layered hair/skirt drapery."
        )
    elif angled_cubes == 0:
        warnings.append("Zero rotated/angled cubes detected; adding subtle angles to bangs and skirt panels improves silhouette.")

    if auto_fix and mirror_perface:
        with open(os.path.join(path, main_rel), "w", encoding="utf-8") as f:
            json.dump(model, f, ensure_ascii=False, separators=(",", ":"))

    # 3. Check registered animations, controllers, dangling controller refs, projectiles, vehicles & mod locators
    anim_map = player_sec.get("animation", {})
    defined_anim_names = set()
    missing_animation_bones = []
    for slot, rel in anim_map.items():
        if isinstance(rel, str):
            if rel not in file_set:
                missing_refs.append(f"animation.{slot} -> {rel}")
            else:
                araw = read_bytes(rel)
                if araw:
                    try:
                        adata = json.loads(araw.decode("utf-8"), strict=False)
                        animations = adata.get("animations", {})
                        if isinstance(animations, dict):
                            defined_anim_names.update(animations.keys())
                            target_bones = arm_bmap if slot == "fp_arm" and arm_bmap else bmap
                            for anim_name, anim in animations.items():
                                if not isinstance(anim, dict):
                                    continue
                                tracks = anim.get("bones", {})
                                if not isinstance(tracks, dict):
                                    continue
                                for bone_name in tracks:
                                    if bone_name not in target_bones:
                                        missing_animation_bones.append(
                                            f"{slot}.{anim_name} -> `{bone_name}`"
                                        )
                    except Exception as ex:
                        issues.append(f"Invalid JSON in {rel}: {ex}")

    if missing_animation_bones:
        issues.append(
            f"Animation track references unknown bone(s) ({len(missing_animation_bones)}): "
            f"{missing_animation_bones[:12]}"
        )

    # Warn on legacy short slot keys in YSM 2.6.5+
    if "iss" in anim_map and "irons_spell_books" not in anim_map:
        warnings.append("Legacy slot key `iss` used; YSM 2.6.5+ canonical manifest key is `irons_spell_books`.")
    if "im" in anim_map and "immersive_melodies" not in anim_map:
        warnings.append("Legacy slot key `im` used; YSM 2.6.5+ canonical manifest key is `immersive_melodies`.")

    # Check controllers exist AND validate every animation name referenced inside controllers
    dangling_ctrl_anims = []
    for ctrl in player_sec.get("animation_controllers", []):
        if isinstance(ctrl, str):
            if ctrl not in file_set:
                missing_refs.append(f"animation_controller -> {ctrl}")
            else:
                craw = read_bytes(ctrl)
                if craw:
                    try:
                        cdata = json.loads(craw.decode("utf-8"), strict=False)
                        for cname, cbody in cdata.get("animation_controllers", {}).items():
                            for sname, sbody in cbody.get("states", {}).items():
                                for ref in sbody.get("animations", []):
                                    aname = ref if isinstance(ref, str) else (next(iter(ref.keys())) if isinstance(ref, dict) and ref else None)
                                    if aname and aname not in defined_anim_names:
                                        dangling_ctrl_anims.append(f"{ctrl}:{cname}.{sname} -> `{aname}`")
                    except Exception as ex:
                        issues.append(f"Invalid JSON in controller {ctrl}: {ex}")

    if dangling_ctrl_anims:
        issues.append(f"Dangling controller animation reference(s) ({len(dangling_ctrl_anims)}): {dangling_ctrl_anims[:8]}")

    for section_name in ("projectiles", "vehicles"):
        entries = files_sec.get(section_name, [])
        if isinstance(entries, list):
            for idx, entry in enumerate(entries):
                if isinstance(entry, dict):
                    for field in ("model", "texture", "animation"):
                        val = entry.get(field)
                        if isinstance(val, str) and val not in file_set:
                            missing_refs.append(f"{section_name}[{idx}].{field} -> {val}")
    tex_entries = player_sec.get("texture", [])
    if isinstance(tex_entries, (str, dict)):
        tex_entries = [tex_entries]
    texture_paths = []
    for index, entry in enumerate(tex_entries):
        ref = entry.get("uv") if isinstance(entry, dict) else entry
        if not isinstance(ref, str) or ref not in file_set:
            missing_refs.append(f"texture[{index}] -> {ref}")
        else:
            texture_paths.append(ref)
    if missing_refs:
        issues.append(f"Missing referenced files ({len(missing_refs)}): {missing_refs[:8]}")

    # SlashBlade 2.3+ 4-locator completeness check
    if "slashblade" in anim_map:
        sb_req = ["BladeLocator", "SheathLocator", "LeftWaistLocator", "RightWaistLocator"]
        sb_missing = [n for n in sb_req if n not in bmap]
        if sb_missing:
            warnings.append(
                f"SlashBlade animation registered, but missing required locators {sb_missing} "
                "(YSM falls back to legacy flat swing unless all 4 locators exist)."
            )

    # Touhou Little Maid 2.4+ BackpackLocator check
    if "tlm" in anim_map and "BackpackLocator" not in bmap:
        warnings.append("TLM (`tlm`) animation registered, but `BackpackLocator` bone not found in main model.")

    # 4. Check generic RightHandLocator invisible-weapon trap
    arm_rel = anim_map.get("arm", "animations/arm.animation.json")
    arm_raw = read_bytes(arm_rel)
    if arm_raw and "RightHandLocator" in bmap:
        arm_txt = arm_raw.decode("utf-8", errors="ignore")
        rhl_parent = bmap["RightHandLocator"].get("parent", "")
        for chk_bn in filter(None, ["RightHandLocator", rhl_parent]):
            if f'"{chk_bn}"' in arm_txt and "==1)?1:0" in arm_txt.replace(" ", ""):
                warnings.append(
                    f"CHECK HELD WEAPON VISIBILITY: `{chk_bn}` uses a conditional scale expression in `{arm_rel}` "
                    "that hides vanilla weapons when its roaming toggle is 0. Verify a custom weapon bone is populated or invert the default."
                )
                break

    # 5. Texture, texel density & YSM 2.6.5 semi-transparency audit
    tex_rel = texture_paths[0] if texture_paths else None
    if not tex_rel:
        tex_rel = next((f for f in files if f.endswith(".png") and "textures/" in f), None)

    tex_info = "N/A"
    if not tex_rel and not tex_entries:
        issues.append("Missing player texture")
    if tex_rel:
        traw = read_bytes(tex_rel)
        if not traw:
            issues.append(f"Empty player texture: {tex_rel}")
        else:
            im = Image.open(io.BytesIO(traw)).convert("RGBA")
            tw, th = im.size
            sx, sy = tw / uv_w, th / uv_h
            arr = np.array(im)
            alpha = arr[:, :, 3]
            a = alpha > 0
            semi_cnt = int(np.sum((alpha > 0) & (alpha < 255)))
            opaque_or_semi = int(np.sum(a))
            semi_pct = (100.0 * semi_cnt / opaque_or_semi) if opaque_or_semi > 0 else 0.0
            if semi_pct > 15.0:
                warnings.append(
                    f"Semi-transparent pixels = {semi_pct:.1f}% ({semi_cnt} px). "
                    "YSM 2.6.5 optimizes opaque rendering; high semi-transparency can reduce FPS."
                )
            hm, wm = th // 2, tw // 2
            q_tl = int(np.sum(a[:hm, :wm]))
            q_tr = int(np.sum(a[:hm, wm:]))
            q_bl = int(np.sum(a[hm:, :wm]))
            q_br = int(np.sum(a[hm:, wm:]))
            dens = []
            for b in bones:
                for c in b.get("cubes", []):
                    sz = c["size"]
                    u = c.get("uv")
                    if isinstance(u, list):
                        dens.append(sx)
                    elif isinstance(u, dict):
                        for fn, fd in u.items():
                            if not isinstance(fd, dict) or "uv_size" not in fd:
                                continue
                            uw, vh = abs(fd["uv_size"][0]), abs(fd["uv_size"][1])
                            bw, bh = (abs(sz[0]), abs(sz[1])) if fn in ("north", "south") else ((abs(sz[2]), abs(sz[1])) if fn in ("east", "west") else (abs(sz[0]), abs(sz[2])))
                            if bw > 0.25 and uw > 0:
                                dens.append((uw * sx) / bw)
                            if bh > 0.25 and vh > 0:
                                dens.append((vh * sy) / bh)
            med_d = float(np.median(dens)) if dens else 0.0
            p90_d = float(np.percentile(dens, 90)) if dens else 0.0
            tex_info = (
                f"{tex_rel} ({tw}x{th}, UV {uv_w}x{uv_h}, semi_alpha={semi_pct:.1f}%) | "
                f"quadrants TL={q_tl} TR={q_tr} BL={q_bl} BR={q_br} | "
                f"density median={med_d:.2f} (~{16*med_d:.0f}x), p90={p90_d:.2f} (~{16*p90_d:.0f}x)"
            )

    # Hard Craftsmanship Quality Gates (v1.3.0)
    children_by_parent = {}
    for b in bones:
        par = b.get("parent")
        if par:
            children_by_parent.setdefault(par, []).append(b["name"])

    for b in bones:
        bn = b["name"]
        bn_l = bn.lower()
        cubes = b.get("cubes", [])
        # Gate A: Rigid single-slab long skirt (>11.5u tall with no child hinge)
        if ("skirt" in bn_l or "tailcoat" in bn_l) and not bn_l.endswith("_lower"):
            tall = [c for c in cubes if c["size"][1] > 11.5]
            if tall and not children_by_parent.get(bn):
                warnings.append(
                    f"RIGID LONG SKIRT `{bn}`: {len(tall)} cube(s) >11.5u tall without a hinged `_Lower` child bone "
                    "(split into 2 articulated tiers with delayed-phase Molang + alpha=0 scalloped lace hem)."
                )
        # Gate B: Blocky rectangular shoe brick
        if any(k in bn_l for k in ("xiezi", "shoe", "boot")):
            bricks = [c for c in cubes if c["size"][0] >= 3.6 and c["size"][2] >= 5.8 and c["size"][1] >= 1.8]
            if bricks:
                warnings.append(
                    f"BLOCKY SHOE BRICK `{bn}`: found giant box {bricks[0]['size']} "
                    "(preserve sculpted curved toe, instep slope, arch, and slender heel instead of wrapping in one brick)."
                )
        # Gate C: keep the angle screen, but check geometry before reporting contact.
        if any(k in bn_l for k in ("hat", "beret")):
            y_rots = [abs((c.get("rotation") or [0, 0, 0])[1]) for c in cubes]
            straight = [i for i, angle in enumerate(y_rots) if angle < 2.0]
            diagonal = [i for i, angle in enumerate(y_rots) if abs(angle - 45.0) < 2.0]
            if straight and diagonal:
                # Existing receipts compare the exact strings returned by audit_pack().
                tag = f"HAT 45-DEG INTERSECTION `{bn}`: "
                legacy = (tag + "overlapping 0° and 45° cubes create jagged star-gear edges "
                          "(use clean stepped voxel tiers instead).")
                warnings.append(legacy)
                warning_display[legacy] = (tag + _hat_evidence(cubes, straight, diagonal)
                                           + ". Inspect the visible rim separately.")

    glow_cnt = sum(1 for b in bones if b["name"].startswith("ysmGlow"))
    anim_slots = sorted(anim_map.keys())
    ctrl_cnt = len(player_sec.get("animation_controllers", []))
    proj_cnt = len(files_sec.get("projectiles", [])) if isinstance(files_sec.get("projectiles"), list) else 0
    veh_cnt = len(files_sec.get("vehicles", [])) if isinstance(files_sec.get("vehicles"), list) else 0
    btns = len(ysm.get("properties", {}).get("extra_animation_buttons", []))
    lang_path = files_sec.get("language_path", "lang")
    lang_files = [f for f in files if f.startswith(f"{lang_path}/") and f.endswith(".json")]

    print(f"=== YSM AUDIT: {path} ===")
    print(f"  Name      : {ysm.get('metadata', {}).get('name', '(unnamed)')} (spec={spec_ver})")
    print(f"  Geometry  : {len(bones)} bones ({glow_cnt} ysmGlow), {total_cubes} cubes ({angled_cubes} angled), orphans={len(orphans)}")
    print(f"  Texture   : {tex_info}")
    print(f"  Animations: slots={anim_slots} | defined={len(defined_anim_names)} | controllers={ctrl_cnt} | wheel_buttons={btns}")
    print(f"  YSM 2.5+  : projectiles={proj_cnt}, vehicles={veh_cnt}, i18n={len(lang_files)} ({lang_files})")
    for w in warnings:
        print(f"  [WARN]  {warning_display.get(w, w)}")
    for e in issues:
        print(f"  [ERROR] {e}")
    if not issues:
        print("  [PASS] Zero critical integrity errors.")
    return issues, warnings


def main():
    ap = argparse.ArgumentParser(description="Audit and optionally auto-fix a YSM (2.3 - 2.6.5) model package.")
    ap.add_argument("path", help="Path to unpacked YSM directory or .zip file")
    ap.add_argument("--fix", action="store_true", help="Auto-fix Per-Face UV mirror flags in place")
    args = ap.parse_args()
    issues, _ = audit_pack(args.path, auto_fix=args.fix)
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
