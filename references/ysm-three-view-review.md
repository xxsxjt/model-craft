# YSM Three-View Refinement & Animation Review

Use this workflow when refining an existing YSM character from front, side, and back reference art. It supplements `ysm-architecture.md`, `animations-and-mods.md`, and `troubleshooting.md`; it does not replace the target-version in-game check.

## 1. Freeze a Comparable Baseline

1. Run `python3 scripts/audit_ysm.py <pack>` and record the target Minecraft, loader, YSM version, model scale, texture size, and current warnings.
2. Copy the pack to a new versioned directory (`character_v2`, `character_v3`, …). Never edit the only copy of a working pack.
3. Record a protected list before editing: face/eye geometry and source pixels, hand and item locators, model pivots, animation/controller files, physics chains, mod hooks, and any approved outfit details. Change a protected item only when the reference requires it, then document the reason and rerun its checks.
4. Keep the original reference sheets and model renders as separate, unmodified files. Do not paint reference artwork into the model texture.
5. For a cast, record each role's selected source hash, protected parts, accepted exceptions and latest feedback. A preferred silhouette may come from an earlier revision. Carry its known issues with it, not a later revision's test results. For a two-character fix, compare the other characters' final ZIPs to their approved hashes.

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
| Selection | Actual preview clip (often `gui` in `main`), hover/focus controllers if bound, blink, transition back to idle |
| `arm` | empty hand, sword swing, bow draw, shield/block, eat/drink, main hand and offhand |
| `extra` | representative custom pose/emote and any signature action |
| `fp_arm` | idle and movement layers; swing/use poses; both hand sides; cuff and sleeve continuity |
| Registered integrations | spell casts (`iss`/`irons_spell_books`), firearm (`tac`), and any other declared mod channel |

For each sample, check joint direction, foot/hand placement, layer clipping, hair/cloth motion, attachment orientation, and screen-edge/crosshair clearance. Confirm every animation bone exists in the correct model, every controller reference resolves, and both first-person arms match the intended hand geometry. A channel name being present is not proof that its pose or controller works.

<a id="selection-and-motion"></a>
### Selection poses / 选人姿势与眉眼

Use one pose reference per role. Mark the support foot, gesture, grip, intended contact and prop direction. Label the character's left/right separately from screen left/right. For a compact standing pose, keep the knees and shoes in order and check both soles against the floor. For a lifted step, measure the free foot separately. Compare the reference with a full-body frame at the intended card crop before inspecting a turntable.

1. **Isolate the edit.** Trace the preview through the manifest and controllers. For a preview-only change, compare the parsed animation files before and after excluding just the edited clip. Keep movement, combat, wheel toggles, item locators, first-person arms and secondary-motion settings intact. If adding a display prop, check its visibility in ordinary play as well.
2. **Diagnose the expression.** Compare idle and selection with matched head orientation, light and scale. If a character looks angry, change one variable at a time: neutral lighting, fixed brow rotation/offset, then the visible eye layer. Check any card overlay. An extra dark iris outline can be a second display layer. Prefer the approved everyday eyes when no distinct expression is requested; keep the original pixels and check open, partial, closed and reopened frames for double outlines or popping.
3. **Test what the camera sees.** Check hands, sleeves and props against the eyes and key chest details. Inspect side locks separately: they can cover the outer iris without touching the face or crossing the pupil center. For a measurable check, sample a grid across each visible iris (e.g. 9×9), test for nearer opaque hair along the camera rays, and record the affected side, frames and peak covered samples. Exclude fully closed frames; distinguish partial blinks from hair. Report the camera and sample coverage, not a blanket visibility claim.
4. **Verify the grip in depth.** A shaft can line up with a palm in front view but float behind it. Check the length of shaft inside the palm, wrist bend, sleeve clearance and tip direction from the side. For a grounded staff, measure the lower endpoint against the floor; for a drawn blade, check that the scabbard is empty. Verify deliberate contacts such as a hand on a brim separately from forbidden intersections.

### Hair and attachments / 发束与背饰

| Question | Evidence to collect |
| --- | --- |
| Does the silhouette match? | Compare the crown, ear transition, nape and tips at the same front, rear and three-quarter angles. Keep broad continuous locks where the reference calls for them. Extra short horizontal cuts can fragment the flow even when every piece is connected. |
| Is the hair connected? | Check adjacent segment overlap and a path from each moving strip back to the head in the posed geometry. A parent bone alone does not close a visual gap. |
| Does it intersect the body? | Inspect torso, collar, sleeves and moving panels separately. Exclude hidden locator boxes. Record offending pairs, frame count and worst penetration in model units. |
| Is the attachment seated? | Hide the hair briefly to inspect anchors and straps. Measure the gap to the back at several points in torso-local space, then restore the hair and check the full silhouette. Correct an oversized offset before bending the entire ponytail around a floating accessory. |

Review the **packed** animation over a full cycle, including the wrap. Compare endpoint transforms rather than raw angles (a complete turn can return to the same orientation). For motion changes, also sample head turns, pitch extremes, crouch transitions, direction reversals, abrupt stops and settling with inertia enabled. Record duration, rate, per-scenario denominators and any unmodeled controller behavior. A clean selection loop does not clear a hood collision during locomotion. Static three-view rendering and `audit_ysm.py` alone do not perform these motion or visibility checks.

中文速记：逐人锁定底稿和参考姿势。眉眼先分清光照、固定压眉、眼层和侧发遮挡，再查眨眼和循环。发型轮廓、发片接缝、身体穿插、背饰挂点与离背间距分别验收。区分持物应接触的位置和必须避让的部位；按动作记录仍存在的问题。

## 7. Mark Evidence Level Honestly

Keep separate results for (a) JSON/UV/bone/controller audits, (b) offline orthographic and animation-pose previews, and (c) Minecraft/YSM in-game verification. Offline previews cannot confirm runtime blending, mod controller behavior, held-item attachment, or physics. Record the exact game/YSM/mod versions and screenshots for any in-game claim; otherwise label that item “not game-tested.”

## 8. Package Without Losing the Audit Trail

Use the [shared delivery checklist and receipt commands](delivery.md) for the final files.

Keep the previous source version intact. Finish any repairs on the new copy, then run `audit_ysm.py` and the relevant tests. Render and sample poses from that exact copy. Record SHA-256 for the inputs, editable project, runtime files, three-view board, action sheets and score table in a separate validation receipt.

Run `pack_ysm.py` without `--auto-fix` on the reviewed copy. Keep the ZIP and review evidence outside the pack directory. Reopen the ZIP, verify paths and CRCs, and compare each required runtime member's SHA-256 with the receipt. Record the final ZIP hash in a sidecar. If a fix changes the inputs, repeat the affected checks and renders, update the receipt and build a new ZIP.

If the project calls for an [instance update](delivery.md#ysm-updates), replace the approved active copies after verification. Preserve historical versions outside the loader's model directory.
