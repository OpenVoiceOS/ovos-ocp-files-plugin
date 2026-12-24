# ovos-ocp-files-plugin

An OCP stream extractor for local files, plus a copy of the `audio-metadata` tag reader that it uses.

## Map

| Path | Content |
| --- | --- |
| `ovos_ocp_files_plugin/plugin.py` | `OCPFilesMetadataExtractor`, the plugin |
| `ovos_ocp_files_plugin/api.py` | `load`, `loads`, `determine_format` |
| `ovos_ocp_files_plugin/formats/` | One parser per format and tag type |
| `ovos_ocp_files_plugin/models.py` | `Format`, `Tags`, `Picture`, `StreamInfo` base classes |
| `ovos_ocp_files_plugin/tbm_utils/` | Binary reader and mapping types for the parsers |
| `ovos_ocp_files_plugin/__about__.py` | Metadata of the copied reader, not of this package |
| `ovos_ocp_files_plugin/version.py` | Package version |
| `ovos_ocp_files_plugin/config.py` | A constant that no code imports |
| `test/` | Tests of the reader, with audio and binary fixtures |
| `docs/` | User pages and `check_examples.py` |

## Setup and tests

These commands follow `.github/workflows/build-tests.yml`:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test -v
```

Coverage (`.github/workflows/coverage.yml`, minimum 0):

```bash
.venv/bin/python -m pytest test/ --cov=ovos_ocp_files_plugin
```

Lint (`.github/workflows/lint.yml`, ruff, does not fail the job):

```bash
ruff check .
```

Docs check, which no workflow runs:

```bash
python3 docs/check_examples.py
```

## Rules

- `.github/workflows/build-tests.yml` builds the package, installs it and runs `test/`.
- `.github/workflows/opm-check.yml` requires the entry point `ovos-ocp-files-plugin` and validates its interface.
- `.github/workflows/license_check.yml` and `pip_audit.yml` check the dependency licenses and known vulnerabilities.
- `.github/workflows/conventional-label.yml` labels a PR from its conventional commit title.
- `.github/workflows/release_workflow.yml` writes `version.py` and `CHANGELOG.md`. Do not edit them by hand.
- `docs/check_examples.py` compares the extension list, the result keys and the tag maps in the pages with the source.
- No test covers `plugin.py`.
- `plugin.py` uses four spaces, `tbm_utils/` uses two spaces and the reader modules use tabs. Keep the indentation of each file.
