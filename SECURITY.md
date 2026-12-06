# Security Policy

## Scope

This repository publishes open-source CLI scripts, workflow documentation, and minimal JSON templates for Yes Steve Model (YSM) development. It does not execute network requests, collect telemetry, or bundle credentials or third-party binary assets.

## Reporting Issues

Please report suspected security defects (such as unsafe archive path traversal in zip handling or unexpected file overwrites) or intellectual-property/attribution concerns through the repository's GitHub Issues or by contacting the maintainer directly.

Include:
- Affected script or file path
- Minimal synthetic reproduction steps
- Expected vs. observed behavior

## Safety Guarantees

- `scripts/pack_ysm.py` refuses to overwrite existing `.zip` archives by default unless `--overwrite` is explicitly passed.
- `scripts/scaffold_animations.py` merges new entries non-destructively and preserves existing custom animation definitions.
- `scripts/audit_ysm.py` operates read-only unless `--fix` is explicitly specified on an unpacked directory.
