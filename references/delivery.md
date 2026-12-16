# Export and delivery checklist / 导出与交付

Apply this workflow to a **versioned candidate**, not the only copy of a source.
Binary agreement is not proof of likeness, animation quality or compatibility.

## 1. Establish the target

Record the format, runtime/version, visible side, orientation, required attachments, motion and protected features. Choose an authorized base or original geometry that fits those constraints; explain significant departures from the reference. Do not force every design onto the same rig.

- For a clock, compass or ordered ring, project **the exported geometry** onto the agreed front plane after all reflections and rotations. Define zero and direction. On a normal analog clock XII is above the center, I upper right and XI upper left. Check each interval and numeral orientation, then look for clipping from the side and back. Do not apply clockwise expectations to intentionally reversed artwork.
- For a UV warning, identify the element and face; account for 90°/270° UV rotation. Compare the face proportions with the sampled texels and inspect the rendered detail. Intentional flat-color strips may be fine; document the reason instead of repainting to lower the warning count.
- For YSM, follow the [three-view and motion review](ysm-three-view-review.md). Fix only the working copy. Re-audit and render **after** any change. Do not auto-fix while packaging reviewed data.

## 2. Separate runtime and evidence

Keep the runtime tree minimal. Keep editable masters, permitted references, previews, audit reports, ZIP and receipt outside it unless the runtime needs them. Do not pass a directory containing private or unrelated material. Use distinct evidence basenames. The CLI checks all files under an evidence directory, including nested files. Use normal files and directories, not links.

From the repository root, after generating the sample in the README:

```bash
python scripts/delivery.py record my_pack review.json --ysm --zip Aria_v1.zip --evidence aria_3view.png crops
python scripts/delivery.py verify my_pack review.json --ysm --zip Aria_v1.zip --evidence aria_3view.png crops
```

For an arbitrary exported tree, omit `--ysm` and optionally omit `--zip`:

```bash
python scripts/delivery.py record exported review.json --evidence source-art previews
python scripts/delivery.py verify exported review.json --evidence source-art previews
```

- Supply the same selections to both commands. `record` creates a new receipt and refuses to replace one. `verify` compares against the saved receipt, never regenerates it. Use a new version after an intentional change.
- Schema 1: `profile` is `all` or `ysm`; `runtime` and `evidence` map portable names to SHA-256. Evidence names start with the selected basename. `zip_sha256` is present only with `--zip`. The receipt is external; never package it inside the ZIP it describes.
- The YSM profile skips runtime basenames beginning with `audit_` or `_preview_`, matching the packer. **Other files are included.** Check the staging tree before packing. ZIP validation reads each file through its CRC and compares its name and SHA-256, rejecting duplicates, missing and unexpected files. Directory entries are ignored.
- A receipt records a byte snapshot; it cannot prove that a preview was rendered from a specific asset. Confirm the render inputs and settings separately. A stale or failed check means stop, inspect the difference, repeat affected audits and renders, then rebuild.

## 3. Report evidence

| Scope | Report |
| --- | --- |
| Files | Candidate version, format, errors, reviewed warnings, file and ZIP checks |
| Offline | Cameras, comparison scale, sampled poses, issues still visible |
| Runtime | Actual engine, loader and versions tested, or **not tested** |

中文：先确认正面、字序与导出坐标，再复核 UV 和关键姿势。修复后重做相关预览；按相同参数记录、复核包外清单。文件一致不代表画面正确，离线预览不代表实机通过。
