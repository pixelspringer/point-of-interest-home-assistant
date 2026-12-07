# Contributing to Point of Interest

Thanks for helping improve Point of Interest. Bug reports, feature ideas, translations and pull requests are all welcome.

By participating you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md). Questions and bug reports are covered in [SUPPORT.md](SUPPORT.md), security issues in [SECURITY.md](SECURITY.md).

## Before you start

For anything larger than a small fix, please [open an issue](https://github.com/pixelspringer/point-of-interest-home-assistant/issues/new/choose) first so we can agree on the approach before you invest time.

## Development environment

Home Assistant and its test environment only run on Linux and macOS. On Windows, use the dev container or [WSL](https://learn.microsoft.com/windows/wsl/).

### Dev container or Codespaces

Open the repository in VS Code with the Dev Containers extension ("Reopen in Container") or start a GitHub Codespace. The container uses Python 3.14 and runs `scripts/setup` automatically.

### Local setup (Linux, macOS or WSL)

Requires Python 3.14.

```bash
python3 -m venv .venv
source .venv/bin/activate
scripts/setup
```

`scripts/setup` installs `requirements_dev.txt` (test dependencies, Ruff, mypy, pre-commit) and the pre-commit git hooks.

### Windows with WSL

The repository can stay on the Windows drive; only the virtual environment lives in WSL, which keeps it fast:

```bash
# in the WSL terminal, e.g. Ubuntu
cd /mnt/c/<path>/point-of-interest-home-assistant
python3.14 -m venv ~/.venvs/poi && source ~/.venvs/poi/bin/activate
scripts/setup
scripts/lint && scripts/test
```

For the screenshots, install [Docker](https://docs.docker.com/engine/install/) in WSL (or Docker Desktop with WSL integration) and the browser libraries once with `sudo ~/.venvs/poi-shots/bin/python -m playwright install-deps chromium`, see [below](#screenshots-and-documentation-build).

### Scripts

| Command | Purpose |
| --- | --- |
| `scripts/setup` | Install the development dependencies and the git hooks |
| `scripts/lint` | Format with Ruff, apply Ruff fixes, then run mypy |
| `scripts/lint --check` | Same checks without changing files (as in CI) |
| `scripts/test` | Run pytest with coverage; extra arguments are passed to pytest |
| `scripts/develop` | Start Home Assistant on <http://localhost:8123> with the integration from `config/` |
| `scripts/install-ha minimum\|latest` | Install the minimum or the latest supported Home Assistant into the active environment (requires [uv](https://docs.astral.sh/uv/)) |
| `scripts/screenshots [en] [de]` | Check the examples and take the documentation screenshots with Home Assistant in Docker |

## Coding standards

- **Formatting and linting:** [Ruff](https://docs.astral.sh/ruff/) with the rules in `pyproject.toml`. Docstrings follow the Google convention.
- **Typing:** mypy in strict mode for `custom_components/point_of_interest`.
- **Tests:** every change in behavior needs a test. Coverage must stay at 95 % or higher; `scripts/test` fails below that. The opening hours parser in `opening_hours.py` has no Home Assistant dependencies; add a case to `tests/test_opening_hours.py` for every syntax it learns.
- **Home Assistant conventions:** follow the [developer documentation](https://developers.home-assistant.io/) and never block the event loop. The `holidays` library imports country data on first use, so it is only called in the executor.
- **Dashboard badge and card:** `custom_components/point_of_interest/frontend/point-of-interest-cards.js` is plain JavaScript without a build step and uses only elements of Home Assistant (the entity badge via `loadCardHelpers`, `ha-card`, `ha-icon`, `ha-form`) and theme variables. `dashboard.py` serves and loads it. It is checked and photographed by the screenshot run with `examples/badges.yaml` and the cards in `examples/dashboard.yaml`.
- **Nominatim:** respect the [usage policy](https://operations.osmfoundation.org/policies/nominatim/). Do not add automatic requests beyond those documented in [SECURITY.md](SECURITY.md#data-flow-and-privacy).
- **Compatibility:** only use APIs available in the minimum Home Assistant version from `hacs.json` (currently 2026.3.0). To check, run `scripts/install-ha minimum` followed by `scripts/test` in a separate virtual environment.
- **Test dependencies:** `holidays` in `requirements_test.txt` is not updated by Dependabot. When a Dependabot pull request bumps `pytest-homeassistant-custom-component`, set it to the version in the `workday` manifest of the new Home Assistant release.

Run `scripts/lint` and `scripts/test` before you push. The pre-commit hooks run Ruff and basic file checks on every commit.

## Translations

User-facing texts live in `custom_components/point_of_interest/`:

- `strings.json` is the source for English. `translations/en.json` must be an exact copy:

  ```bash
  cp custom_components/point_of_interest/strings.json custom_components/point_of_interest/translations/en.json
  ```

- Every file in `translations/` must contain the same keys; `tests/test_translations.py` checks this.
- The status texts ("Closes today at 18:00") are built in `localization.py`, which has the same languages. A new language needs both a `translations/<language>.json` and an entry in `localization.py`.
- New languages and corrections are welcome from native or fluent speakers. If you change an English text and do not speak the other languages, mention it in the pull request.

## Documentation

The documentation in `docs/en` and `docs/de` is published to [GitHub Pages](https://pixelspringer.com/point-of-interest-home-assistant/). Please update both languages when behavior or options change, and add new pages to the `nav` of both `mkdocs.yml` and `mkdocs.de.yml`. Screenshots are generated automatically by the `Docs` workflow; do not commit them.

### Screenshots and documentation build

The workflow [`docs.yaml`](.github/workflows/docs.yaml) runs on every pull request, on every push to `main` and every Monday:

1. [`screenshots/shoot.py`](screenshots/shoot.py) starts the current Home Assistant release in Docker, in English and German, in a time zone in which it is about 10 am.
2. The script completes the onboarding, sets up three places like a user would (*Manual: OSM format* and *Manual: weekday schedule*, no OpenStreetMap lookup), checks their status and loads every example from [`examples/`](examples), including the badge and card of the integration and their visual editor. It fails if a status is wrong, a card shows an error, an automation does not load or Point of Interest logs an error.
3. It takes all screenshots in light and dark mode. On `main` the documentation in [`docs/`](docs) is built with Zensical and published on GitHub Pages; the README shows the light example screenshot from there.

To run it locally (Linux or WSL with Docker), in a separate virtual environment because the screenshot requirements conflict with the pins of Home Assistant:

```bash
python3.14 -m venv ~/.venvs/poi-shots && source ~/.venvs/poi-shots/bin/activate
pip install -r requirements_screenshots.txt && python -m playwright install chromium
scripts/screenshots          # en and de, or e.g. "scripts/screenshots de"
pip install -r requirements_docs.txt && zensical serve
```

`scripts/screenshots` starts Home Assistant on port 8124 (`HA_PORT`) and writes to `docs/<language>/assets/screenshots`. To run against an instance you started yourself, use `screenshots/shoot.py prepare` and `run` directly; the run can be repeated against the same instance, it logs in again and skips the setup.

The README is also shown inside Home Assistant by HACS, which does not support `<picture>` or relative links. Keep its links absolute and its images plain.

## Branches and pull requests

Name branches with a prefix so the pull request is labeled automatically:

| Prefix | Label | Use for |
| --- | --- | --- |
| `feat/` | `enhancement` | New features |
| `fix/` | `bug` | Bug fixes |
| `docs/` | `documentation` | Documentation only |
| `chore/` or `ci/` | `maintenance` | CI, tooling, tests, refactoring |

Changes to Markdown, `docs/`, `examples/` or the tooling files are labeled by path as well.

1. Fork the repository and create a branch from `main`.
2. Make your changes with tests, documentation and translations.
3. Run `scripts/lint` and `scripts/test`.
4. Open a pull request and fill in the template. Use a clear, imperative title; it becomes the line in the release notes.
5. CI (lint, tests, hassfest, HACS validation, documentation build) must pass before merging.

Labels decide where a change appears in the release notes and which part of the version is increased: `breaking-change` (major), `enhancement` (minor), everything else (patch). Use `skip-changelog` for changes that should not be listed.

## Releases (maintainers)

1. Merge the pull requests for the release. [Release Drafter](https://github.com/release-drafter/release-drafter) keeps a draft release with the notes and the next version derived from the labels.
2. Set `version` in `custom_components/point_of_interest/manifest.json` to that version (and `homeassistant` in `hacs.json` if the minimum changed) and merge it.
3. Review the draft release, adjust the version if needed (or run the `Release Drafter` workflow with an explicit version) and publish it with a tag `vMAJOR.MINOR.PATCH`.
4. The `Release` workflow checks that the tag matches `manifest.json`. HACS picks up the new release automatically.
