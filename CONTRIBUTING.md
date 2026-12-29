# Contributing

Thank you for contributing to `model-craft`. Start with the [maintainer map](AGENTS.md). Use [SKILL.md](SKILL.md) for asset production.

## Clean-Room & Asset Policy

- **No new third-party model assets**: Do not replace the bundled examples or add private assets. The [YSM source policy](NOTICE.md#ysm-sources) applies to snippets and adapted data too: only verified official YSM templates or explicitly MIT-licensed YSM assets qualify. Record the pinned source, file and license scope. Keep project-specific examples out of generic tools.
- **No machine-specific paths or secrets**: Keep all scripts portable (relative paths or CLI arguments only) and never commit local paths, tokens, or credentials.
- **Synthetic test fixtures only**: All automated tests under `tests/` must generate synthetic in-memory/temporary models and textures at runtime.

## Change Workflow

1. Describe the target format, expected behavior, compatibility constraints and a minimal reproduction. Preserve existing CLI names and receipt semantics; document any migration before changing them.
2. Add a focused synthetic test for the new behavior and a failure case. Register any new CLI or reference in the owning `SKILL.md`. Keep [YSM](skills/ysm/SKILL.md) self-contained, with its dependencies, notice and assets inside `skills/ysm/`. Keep examples runnable in a new directory without private services or assets.
3. Verify locally before opening a pull request:
   ```bash
   python -m pip install -r requirements.txt
   python -m unittest discover -s tests -v
   git diff --check
   ```
4. Keep command sequences in both READMEs synchronized. Update the relevant reference and the Unreleased section of `CHANGELOG.md`. Do not duplicate complete guides in multiple entry points.
5. Review the proposed diff. State what was tested, which warnings remain, which runtime checks were not run and how to revert. CI runs the same test suite on Linux and Windows; it cannot validate the viewer or a game client.

## Licensing

By submitting a contribution, you agree that your contribution is original work licensed under **GNU AGPLv3** (see [LICENSE](./LICENSE)) and conforms to [NOTICE.md](./NOTICE.md).
