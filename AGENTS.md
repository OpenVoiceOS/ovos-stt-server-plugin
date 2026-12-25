# AGENTS.md

This package is an OpenVoiceOS plugin that sends audio to a speech-to-text server over HTTP.
It also has an audio transformer that asks a server which language the audio is in.

## Map

| Path | Content |
|---|---|
| `ovos_stt_plugin_server/__init__.py` | All the code: `OVOSHTTPServerSTT`, `OVOSServerLangClassifier`, `OVOSHTTPServerSTTConfig` |
| `ovos_stt_plugin_server/version.py` | Version block, which the release workflows edit |
| `pyproject.toml` | Metadata, dependencies and the three entry points |
| `test/test_entry_points.py` | Tests of the entry points |
| `docs/` | User documentation and `docs/check_examples.py` |
| `.github/workflows/` | CI, which calls shared workflows of `OpenVoiceOS/gh-automations` |

The PyPI name is `ovos-stt-plugin-server`, and the repository name is `ovos-stt-server-plugin`.

## Test and lint

`.github/workflows/build-tests.yml` builds the wheel, installs it with the `test` extra and runs `pytest test`.
The local form is:

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test
```

`.github/workflows/lint.yml` runs this command:

```bash
ruff check . --exclude _gh_automations
```

Check the documentation tables against the code:

```bash
python3 docs/check_examples.py
```

## Other checks in CI

- `opm-check.yml`: OPM finds and loads the plugin.
- `repo-health.yml`: health checks of the repository, with the version file.
- `license_check.yml` and `pip_audit.yml`: licenses and known vulnerabilities of the dependencies.
- `release-preview.yml`: the version that a merge publishes.
- `release_workflow.yml`: publishes an alpha when a pull request is merged into `dev`.

## Rules that the tests enforce

- The package declares exactly three entry points, and each one loads.
- The `opm.stt` object is a subclass of `STT`.
- The `opm.transformer.audio` object is a subclass of `AudioLanguageDetector`.
- The `opm.stt.config` object is a mapping, and `get_stt_module_configs` returns it empty.

## Rules for changes

- Do not edit `version.py`.
- Open pull requests against `dev`.
- When you change a config key, a default, a public server or an entry point, change the docs tables too.
