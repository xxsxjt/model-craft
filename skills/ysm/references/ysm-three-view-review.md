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

<a id="cast-and-clipping"></a>
### Cast consistency and clipping / 系列精度与穿模复核

**Compare what ships.** Reopen the selected reference and candidate ZIPs. If an installed copy is the baseline, match its digest first. Record these comparisons independently:

- **Rig and motion:** Compare scale, named bones, parents, pivots and visible geometry. Then compare slot paths, controller states, clip names, resolved tracks and secondary-motion inputs. Count shared files once even if registered under multiple aliases. A matching bone count or shared clip name does not establish equal behavior. The same motion can put a wider sleeve through an accessory.
- **Visible detail:** Compare the same camera, pose, ground line and output size, including the intended small display size. Inspect the narrowest visible lines, spacing, color clusters and silhouette steps. Count the entire component subtree separately from the whole model and first-person rig. Compare parts at the same scale before changing either the model size or texture resolution. For a marked detail, hide one candidate layer at a time and match the changed pixels to the marked area before editing.

**Write the expected relationship first.** A part can need contact at one end and clearance at the other. Test the actual solid pieces, excluding hidden locators and inactive layers. A geometry test cannot tell whether a face is transparent or hidden by another layer.

| Relationship | What to inspect | Common false pass |
| --- | --- | --- |
| Attachments and toggles | Check each independent stem against its actual seat in every relevant pose. Check the hidden state, then restore all layers. | A neighboring decoration touches the base while the stem floats. |
| Headwear and hair | In hat-local coordinates, inspect the crown from above without trim hiding the roots. Check the underside and outer edge separately. Restore the complete outfit and inspect raised arms too. | No hair through the crown, but a hand passes through the brim. |
| Continuous garments | Mark open and closed layers. Isolate the lining. Check the waist, each vertical join, adjacent folds and both side seams through bending and turns. | Clearing the knee creates a slit in a previously closed layer. |
| Knees, leggings and footwear | Check joint continuity during flexion, then test the first panel below the waist as well as lower panels against legs, stockings and footwear. Record hip joins separately. | A static overlap hides a bend gap, or one leg accessory never enters the test set. |
| Visible layer order | Compare depth inside the projected garment, not bare legs outside the hem. For flicker, track which surface is nearest at the same material points across neighboring frames. | An opaque outer layer hides an inner gap, or two nearly coplanar faces exchange order without a large penetration. |
| Arms, props and effects | Test both sleeves against each other, face, hair, equipment and clothing. Check the effect separately from the arm. Verify the first-person mesh and its own tracks. | A clear palm or a visible hand says nothing about a cuff, a sightline or an external item mesh. |

**Trace a hat warning.** `audit_ysm.py` keeps the `HAT 45-DEG INTERSECTION` warning for mixed near-zero and near-45° local Y angles on the same hat/beret bone. The console lists zero-based indices and static solid-box overlaps using the renderer's cube rotations, pivots and inflation. Face contact within `1e-6` model units does not count. Flat or collapsed pairs are listed as skipped; over 4,096 candidate pairs the geometry check is explicitly untested. Child bones, hair, cutouts and the visible silhouette are outside this test. Overlap inside a band may be intentional. The Python return value retains the historical warning strings for receipt comparison; use the printed evidence for diagnosis.

**Check time as well as pose.** Replay the packed data. Include rest, reversals, starts/stops, pitch and yaw, locomotion, riding, water, climbing, action-wheel clips, held layers, integrations and first-person states where present. Test both directions of relevant transitions with inertia active. Inspect the entire short blend, not just endpoints and angle extrema: the worst frame can precede peak rotation. For a controller conflict, compare the combined result to isolated layers. Label any simulated blend or override as a hypothesis until reproduced in the client.

**Record coverage per pair and scenario.** Keep a private sheet with the pack digest, rig, display state, clip or transition, active layers, camera, sample rate and window, tested parts, expected relationship, tolerance, affected/tested frames, worst frame and cube IDs, depth or exposed pixels, and actual visual finding. Count the union of affected frames within a scenario; never sum overlapping pair counts. Label sampled, skipped, unsupported and untested cases. A frame count without the tested pair and denominator is not a clearance claim.

Reopen the worst frame and its neighbors with the original texture, an oblique view and a temporary part-ID tint that preserves cutouts and depth. Compare the same input on the reference. Mark **inherited**, **new** or **inconclusive**, and distinguish hidden contact, visible clipping and intended overlap. After a fix, rerun the failing range, adjacent transitions and protected checks. Publish only the general method or material permitted by the [YSM source policy](../NOTICE.md#ysm-sources).

**中文操作要点：** 用实包比骨名、父子关系、轴心和实际轨道；同尺寸看最细线宽、符号密度和轮廓台阶，局部块数不能代表整个人物。先列出必须接合、必须避让、允许贴合的部件。逐根查挂点，帽顶与帽檐分查；内裙单独看横纵接缝，再查裙腿相交与遮挡顺序。短切换逐帧扫，不能只取首尾和俯仰极值。记录动作、叠加层、时窗、帧率、对象、阈值、命中帧并集与分母、最坏帧、深度及画面。以旧版同帧对照区分继承问题与新增问题。离线未加载的物品、控制器状态和实机效果明确列为未验证。

## 7. Mark Evidence Level Honestly

Keep separate results for (a) JSON/UV/bone/controller audits, (b) offline orthographic and animation-pose previews, and (c) Minecraft/YSM in-game verification. Offline previews cannot confirm runtime blending, mod controller behavior, held-item attachment, or physics. Record the exact game/YSM/mod versions and screenshots for any in-game claim; otherwise label that item “not game-tested.”

## 8. Package Without Losing the Audit Trail

Use the [shared delivery checklist and receipt commands](delivery.md) for the final files.

Keep the previous source version intact. Finish any repairs on the new copy, then run `audit_ysm.py` and the relevant tests. Render and sample poses from that exact copy. Record SHA-256 for the inputs, editable project, runtime files, three-view board, action sheets and score table in a separate validation receipt.

Run `pack_ysm.py` without `--auto-fix` on the reviewed copy. Keep the ZIP and review evidence outside the pack directory. Reopen the ZIP, verify paths and CRCs, and compare each required runtime member's SHA-256 with the receipt. Record the final ZIP hash in a sidecar. If a fix changes the inputs, repeat the affected checks and renders, update the receipt and build a new ZIP.

If the project calls for an [instance update](delivery.md#ysm-updates), replace the approved active copies after verification. Preserve historical versions outside the loader's model directory.
