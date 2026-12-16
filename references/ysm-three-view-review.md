# YSM Three-View Refinement & Animation Review

Use this workflow when refining an existing YSM character from front, side, and back reference art. It supplements `ysm-architecture.md`, `animations-and-mods.md`, and `troubleshooting.md`; it does not replace the target-version in-game check.

## 1. Freeze a Comparable Baseline

1. Run `python3 scripts/audit_ysm.py <pack>` and record the target Minecraft, loader, YSM version, model scale, texture size, and current warnings.
2. Copy the pack to a new versioned directory (`character_v2`, `character_v3`, …). Never edit the only copy of a working pack.
3. Record a protected list before editing: face/eye geometry and source pixels, hand and item locators, model pivots, animation/controller files, physics chains, mod hooks, and any approved outfit details. Change a protected item only when the reference requires it, then document the reason and rerun its checks.
4. Keep the original reference sheets and model renders as separate, unmodified files. Do not paint reference artwork into the model texture.

## 2. Read All Three Views

Make a reference board with **front, side, and back** views for every character. Crop the figure, preserve the uncropped source, and annotate the view direction and any uncertain details.

- The **front view is the authority** for facing, left/right placement, visible silhouette, face, and garment overlap. When references conflict, follow the front view.
- Use the side view to resolve depth, brim/hair projection, sleeve and skirt thickness, shoe profile, and which layers sit in front of one another.
- Use the back view to resolve hair mass, coat tails, bows, back ornaments, and rear hem shape. Do not mirror a side view to invent a back design.
- Record conflicts explicitly instead of averaging incompatible views. A view that does not show a feature is not evidence that the feature is absent.

Create a short landmark sheet before touching geometry: overall height; head top, chin, shoulder, waist, crotch, knee, ankle, and ground; head width; shoulder and hip width; hem height; hair extent; and the major accessory locations. Measure each view independently and map those measurements to the model's established coordinate scale.

## 3. Refine Geometry, Pivots, and Pixels Together

- Preserve the model's axis convention and authored parent hierarchy. Move the joint first, then update every inner/outer mesh layer and accessory that must follow it.
- Place the knee pivot at the visible bend, not at an arbitrary midpoint. Keep left/right segment lengths and pivots symmetric unless the front reference is intentionally asymmetric.
- Extend neighboring geometry slightly through the joint so small animation rotations do not reveal a gap. Keep outer clothing just clear of inner geometry; avoid coincident duplicate faces that can z-fight.
- Treat leggings, stockings, and tights as material, not automatic decoration. A continuous light/dark stripe reads as a seam or pattern; use it only when the source shows a seam. Represent reflected light as a small, source-supported pixel patch with the same direction and color family as the reference.
- Preserve crisp pixel clusters and the approved texture resolution. Do not add smooth gradients, repeated highlights, or subpixel UVs to simulate fabric sheen.
- Keep long hair, skirts, coat tails, bows, and back ornaments on the intended animation/physics bones. Confirm the relevant `main`, `extra`, `fp_arm`, and mod-specific tracks still target the edited rig.

## 4. Render a Fair Three-View Comparison

Render front/side/back at 0°/90°/180° with `scripts/render_3view.py`. Use the same orthographic scale, canvas, ground line, lighting, texture sampling, and alpha/culling rules for every version. Show one original view beside its corresponding model view; keep a “front locked” option when an interactive reference board follows model rotation.

For each angle, inspect the full figure and zoom crops for:

- outer contour and body landmarks;
- face/eye pixels and hair outline;
- waist-to-hip and thigh-to-knee-to-ankle transitions;
- sleeve cuffs, hems, shoe/toe/heel profile, and visible layer order;
- side depth and back-only details.

Do not infer likeness from a single front render. Keep a written issue list per role and per angle, and rerender after each structural edit.

## 5. Rank Versions with a Recorded Rubric

Compare versions using identical camera and render settings. Score **visual likeness** separately from animation or package correctness:

| Component | Points per view |
| --- | ---: |
| Outer silhouette and major contour breaks | 40 |
| Landmark and proportion placement | 25 |
| Garment mass, layer order, and main color regions | 20 |
| Character-specific hair, hat, shoe, and accessory cues | 15 |

Compute the overall likeness as `0.60 × front + 0.20 × side + 0.20 × back`. Keep a one-line evidence note for each view and score; use the same reviewers and criteria for all candidate versions. List versions from highest score to lowest, with version number as a tie-breaker. Call a new version “closest to the reference” only after it actually ranks first; otherwise revise it or report the measured order accurately. Run the compatibility/animation audit as a separate pass rather than adding its result to likeness.

## 6. Audit Animation Coverage and Attachments

Run the static integrity audit, then inspect the actual linked animation files and bone tracks. At minimum, sample these families where the model/package provides them:

| Area | Samples |
| --- | --- |
| `main` | idle, walk at two phases, run at two phases, sneak/crouch, jump/apex/landing, fly, swim, climb, sit, ride/boat, hit reaction |
| `arm` | empty hand, sword swing, bow draw, shield/block, eat/drink, main hand and offhand |
| `extra` | representative custom pose/emote and any signature action |
| `fp_arm` | idle and movement layers; swing/use poses; both hand sides; cuff and sleeve continuity |
| Registered integrations | spell casts (`iss`/`irons_spell_books`), firearm (`tac`), and any other declared mod channel |

For each sample, check joint direction, foot/hand placement, layer clipping, hair/cloth motion, attachment orientation, and screen-edge/crosshair clearance. Confirm every animation bone exists in the correct model, every controller reference resolves, and both first-person arms match the intended hand geometry. A channel name being present is not proof that its pose or controller works.

## 7. Mark Evidence Level Honestly

Keep separate results for (a) JSON/UV/bone/controller audits, (b) offline orthographic and animation-pose previews, and (c) Minecraft/YSM in-game verification. Offline previews cannot confirm runtime blending, mod controller behavior, held-item attachment, or physics. Record the exact game/YSM/mod versions and screenshots for any in-game claim; otherwise label that item “not game-tested.”

## 8. Package Without Losing the Audit Trail

Use the [shared delivery checklist and receipt commands](delivery.md) for the final files.

Keep the previous version intact. Finish any repairs on the new copy, then run `audit_ysm.py` and the relevant tests. Render and sample poses from that exact copy. Record SHA-256 for the inputs, editable project, runtime files, three-view board, action sheets and score table in a separate validation receipt.

Run `pack_ysm.py` without `--auto-fix` on the reviewed copy. Keep the ZIP and review evidence outside the pack directory. Reopen the ZIP, verify paths and CRCs, and compare each required runtime member's SHA-256 with the receipt. Record the final ZIP hash in a sidecar. If a fix changes the inputs, repeat the affected checks and renders, update the receipt and build a new ZIP.
