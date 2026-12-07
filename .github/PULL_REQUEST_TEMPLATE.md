## Summary

<!-- What does this change and why? Link related issues, e.g. "Fixes #123". -->

## Type of change

<!-- Check one. The matching label decides the release notes section and the next version. -->
<!-- Branch prefixes (feat/, fix/, docs/, chore/) set it automatically. -->

- [ ] Bug fix (`bug`)
- [ ] New feature (`enhancement`)
- [ ] Breaking change: existing configurations or automations need to be adapted (`breaking-change`)
- [ ] Documentation only (`documentation`)
- [ ] Maintenance: CI, tooling, tests, refactoring (`maintenance`)
- [ ] Dependency update (`dependencies`)

## Checklist

- [ ] `scripts/lint --check` passes (Ruff, mypy strict)
- [ ] `scripts/test` passes, coverage stays at 95 % or higher
- [ ] Tests added or updated for the changed behavior
- [ ] `strings.json` and `translations/en.json` are identical, all other files in `translations/` have the same keys (if texts changed)
- [ ] Documentation in `docs/en` and `docs/de` and the README updated (if behavior or options changed)
- [ ] Examples in `examples/` still work (if entities or attributes changed)

See [CONTRIBUTING.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/CONTRIBUTING.md) for details.
