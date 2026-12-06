# Contributing

Thank you for contributing to `ysm-model-craft`.

## Clean-Room & Asset Policy

- **No third-party model assets**: Never commit commercial, closed-source, or third-party character models, textures, audio files, or animation packs.
- **No machine-specific paths or secrets**: Keep all scripts portable (relative paths or CLI arguments only) and never commit local paths, tokens, or credentials.
- **Synthetic test fixtures only**: All automated tests under `tests/` must generate synthetic in-memory/temporary models and textures at runtime.

## Change Workflow

1. Describe the exact YSM version feature, bug fix, or workflow improvement.
2. Add or update a synthetic unit test in `tests/test_ysm_toolkit.py` that covers the change.
3. Verify locally before opening a pull request:
   ```bash
   python3 -m py_compile scripts/*.py tests/*.py
   python3 -m unittest discover -s tests -v
   ```
4. Keep both `README.md` (English) and `README.zh-CN.md` (Simplified Chinese) synchronized for user-facing changes, and update `CHANGELOG.md`.

## Licensing

By submitting a contribution, you agree that your contribution is original work licensed under **GNU AGPLv3** (see [LICENSE](./LICENSE)) and conforms to [NOTICE.md](./NOTICE.md).
