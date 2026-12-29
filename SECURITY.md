# Security Policy

## Scope

The local Python tools process user-selected asset files. The optional WebGL viewer loads third-party JavaScript from CDNs; it is not an offline-only viewer. See [NOTICE.md](NOTICE.md) for the origin of the bundled YSM examples. Use synthetic fixtures for public reports.

## Reporting Issues

Please report suspected security defects (such as unsafe archive path traversal in zip handling or unexpected file overwrites) or intellectual-property/attribution concerns through the repository's GitHub Issues or by contacting the maintainer directly.

Include:
- Affected script or file path
- Minimal synthetic reproduction steps
- Expected vs. observed behavior

## Safety Guarantees

- `skills/ysm/scripts/pack_ysm.py` refuses existing ZIP destinations unless `--force` is explicitly passed. Keep the ZIP outside the runtime directory. The optional `--auto-fix` changes input files; use a copy.
- `scripts/delivery.py` records new external receipts only. A receipt compares bytes, not authorship, rights, or visual quality.
- `skills/ysm/scripts/scaffold_animations.py` merges new entries non-destructively and preserves existing custom animation definitions.
- `skills/ysm/scripts/audit_ysm.py` operates read-only unless `--fix` is explicitly specified on an unpacked directory.
