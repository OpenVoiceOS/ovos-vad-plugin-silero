# ovos-vad-plugin-silero

Two OpenVoiceOS plugins that run a bundled Silero VAD ONNX model: a voice activity detector and a wake word verifier.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_vad_plugin_silero/__init__.py` | All the code: `SileroVoiceActivityDetector`, `SileroVAD`, `SileroVADVerifier` |
| `ovos_vad_plugin_silero/silero_vad.onnx` | Bundled model, shipped as package data |
| `ovos_vad_plugin_silero/version.py` | Version block. The release workflows write it. Do not edit it |
| `pyproject.toml` | Metadata, dependencies, entry points |
| `test/test_verifier.py` | Verifier decisions on `test/fixtures/command.wav`, silence and noise |
| `test/test_e2e_listener.py` | VAD plugin alone and in the `ovoscope` listener harness |
| `test/conftest.py` | Skips the end-to-end file when the Python version is too old for `ovoscope` |
| `docs/` | User pages. `docs/check_examples.py` compares their tables with the code |

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test -v
```

`.github/workflows/build_tests.yml` runs `pytest` on `test/` with the `test` extra. `.github/workflows/coverage.yml` measures coverage of `ovos_vad_plugin_silero`.

## Lint

```bash
ruff check
```

`.github/workflows/lint.yml` runs `ruff`.

## Docs check

```bash
python3 docs/check_examples.py
```

The script uses only the standard library. No workflow runs it.

## Rules

- Entry points: `ovos-vad-plugin-silero` in `opm.VAD`, `ovos-ww-verifier-silero` in `opm.wake_word.verifier`. `.github/workflows/opm-check.yml` reports if the plugin manager finds each plugin type. A type that it does not find does not fail the workflow, so read the report.
- `test/test_verifier.py` requires that the verifier accepts a short word after silence or before silence.
- It also requires that the verifier rejects silence, low noise and audio of less than one frame.
- It also requires that a result does not depend on the call before it.
- Open pull requests against `dev`. A merge to `dev` publishes an alpha (`.github/workflows/release_workflow.yml`), unless the pull request changes only documentation.
- For that workflow, a script in `docs/` is not documentation.
- When you change a key or a default, change the key table in `README.md` or `docs/`, then run the docs check.
