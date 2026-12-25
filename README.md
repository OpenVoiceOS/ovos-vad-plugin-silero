# Silero VAD

<!-- agent-hint
covers: what the two plugins do, the install, the mycroft.conf blocks, one Python example
source: ovos_vad_plugin_silero/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin detects speech in audio with a [Silero VAD](https://github.com/snakers4/silero-vad) model. The listener uses voice activity detection (VAD) to find where a voice command ends. The model file is part of the package, so the plugin downloads no model.

The package has two plugins:

<!-- entry-points -->
| Name in `mycroft.conf` | Plugin type | What it does |
| :--- | :--- | :--- |
| `ovos-vad-plugin-silero` | VAD | Tells the listener if an audio chunk is speech or silence |
| `ovos-ww-verifier-silero` | Wake word verifier | Rejects a wake word detection when its audio holds too little speech |

## Install

```bash
uv pip install --prerelease=allow ovos-vad-plugin-silero
```

Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

The `--prerelease=allow` option is necessary. The stable release scores the wake word audio with a different method. It does not read `min_speech_ratio` or `window_seconds`.

The input audio must be 16 kHz, 16-bit, mono PCM. The plugin does not convert 32-bit samples ([issue 34](https://github.com/OpenVoiceOS/ovos-vad-plugin-silero/issues/34)).

## Configuration

### VAD

```json
{
  "listener": {
    "VAD": {
      "module": "ovos-vad-plugin-silero",
      "ovos-vad-plugin-silero": {
        "threshold": 0.2
      }
    }
  }
}
```

<!-- keys: SileroVAD threshold -->
| Key | Default | Effect |
| :--- | :--- | :--- |
| `threshold` | `0.2` | A chunk with a speech probability below this value is silence |

[VAD configuration](docs/configuration.md) lists all the keys.

### Wake word verifier

The verifier is off in the stock `mycroft.conf` of the `ovos-config` prereleases. It needs a prerelease of the listener:

```bash
uv pip install --prerelease=allow "ovos-dinkum-listener>=0.6.0a1"
```

```json
{
  "listener": {
    "vad_pre_wake_enabled": false,
    "ww_verifiers": {
      "ovos-ww-verifier-silero": {
        "enabled": true
      }
    }
  }
}
```

[Wake word verifier](docs/wake-word-verifier.md) says why this block sets `vad_pre_wake_enabled` to `false`, and lists the keys.

## Example

This code gives 512 samples of digital silence to the VAD plugin:

```python
from ovos_vad_plugin_silero import SileroVAD

vad = SileroVAD()
chunk = bytes(1024)
print(vad.is_silence(chunk))
```

```text
True
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [VAD configuration](docs/configuration.md) | All VAD keys, the audio format, a custom model |
| [Wake word verifier](docs/wake-word-verifier.md) | How to turn it on, how it decides, its keys |
| [Use from Python](docs/python.md) | The three classes and their methods |
| [VAD plugins in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/vad-plugins/) | This plugin next to the other VAD plugins |

## Related projects

- [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) is the OVOS listener that loads the two plugins.
- [ovos-simple-listener](https://github.com/OpenVoiceOS/ovos-simple-listener) is a small listener that loads the VAD plugin.
- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) defines the `VADEngine` and `HotWordVerifier` templates.

## Credits

The package runs the VAD model of the [silero-vad](https://github.com/snakers4/silero-vad) project.

## License

[Apache-2.0](LICENSE)
