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

<a id="ysm-updates"></a>
## 3. Update an existing YSM instance / 覆盖实例旧包

Read the project's delivery policy first. If the user has already specified automatic replacement and the target instance, finish the update in this delivery without waiting for another preview approval. A preview-only request takes precedence. If the target or character mapping is unclear, resolve that before writing. The skill does not discover game installations or launch a client.

1. **Identify the active copies.** Use the exact instance's model directory (often `config/yes_steve_model/custom`). Pin each old basename and SHA-256 from the last installation record or a checked inventory. Map one old pack to one reviewed replacement. Never infer ownership from a version suffix, wildcard or modification time. If given a collection, verify the outer archive and use the individual character ZIPs, not the collection itself.
2. **Verify the release.** Run `delivery.py verify` above for each role with the same evidence used for `record`. `update_ysm.py` checks the reviewed ZIP hash, root `ysm.json` membership and runtime member hashes/CRCs against that receipt. It does not re-render, re-audit or recheck the evidence tree. Keep the source ZIP and receipt outside the active directory.
3. **Apply the batch.** Use a quiet target with no concurrent writers. Repeat `--replace OLD_NAME OLD_SHA256 NEW_ZIP RECEIPT` once per character in the same invocation. The installed name is the new ZIP's basename. The command updates existing packs only; unrelated files stay in place. The default is a read-only plan. For an authorized automatic update, run `--apply` directly; it performs the same preflight before writing.

Example: the README's `Aria_v1.zip` replaces `Aria_v0.zip`. Set `OLD_SHA256` to the verified **old** digest. Set `MODEL_DIR` to the existing instance model directory and `BACKUP_DIR` to a fresh external backup path with an existing parent. Keep both outside the skill checkout.

```bash
python3 scripts/update_ysm.py "$MODEL_DIR" --replace Aria_v0.zip "$OLD_SHA256" ./Aria_v1.zip ./review.json
python3 scripts/update_ysm.py "$MODEL_DIR" --replace Aria_v0.zip "$OLD_SHA256" ./Aria_v1.zip ./review.json --apply "$BACKUP_DIR"
python3 scripts/update_ysm.py "$MODEL_DIR" --replace Aria_v0.zip "$OLD_SHA256" ./Aria_v1.zip ./review.json --check
```

- **Before switching:** a stale pin, overlapping mapping or occupied new name stops the batch. The tool verifies external copies of the originals, writes `before.json` with the mapping and digests, and stages the new bytes on the target volume. Same-name updates use file replacement. Renamed updates require hard links for exclusive publication without overwriting another pack.
- **After switching:** it reads the active hashes and checks that the named superseded files are gone before writing `installed.json` beside the backups. `--check` repeats that comparison without writing. Keep these local records separate from the immutable export receipt. For the next update use the current installed hashes, not the original pre-install snapshot.
- **Recovery:** a failed switch or final check triggers rollback. This is not a crash-atomic directory swap. After an interruption, use `before.json` to compare active files with `previous` and `expected`. Restore the backed-up ZIPs under their original names, retiring only verified replacements in the mapping. Stop on unrecognized changes. Keep backups and review files out of the loader's search path.

中文：遵循项目已约定的自动覆盖策略，明确仅看稿时除外。按旧包名和旧哈希逐人映射，整批预检、实例外备份、替换、回读，改名也要核实旧名已退出。只操作映射中的角色。下载副本不算安装，安装回执不等于客户端实测。

## 4. Report evidence

| Scope | Report |
| --- | --- |
| Files | Candidate version, format, errors, reviewed warnings, file and ZIP checks |
| Offline | Cameras, comparison scale, sampled poses, issues still visible |
| Installation | Whether requested, exact instance, updated roles, retired names, readback and rollback location |
| Runtime | Actual engine, loader and versions tested, or **not tested** |

中文：先确认正面、字序与导出坐标，再复核 UV 和关键姿势。修复后重做相关预览；按相同参数记录、复核包外清单。文件一致不代表画面正确，离线预览不代表实机通过。
