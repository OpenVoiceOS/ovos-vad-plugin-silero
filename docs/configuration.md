# VAD configuration

<!-- agent-hint
covers: the keys of the VAD plugin, the audio format, when the listener calls the plugin, a custom model
source: ovos_vad_plugin_silero/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/wake-word-verifier.md, docs/python.md
-->

This page gives all the settings of `ovos-vad-plugin-silero`. It also says which audio the plugin can read.

## Select the plugin

The stock `mycroft.conf` of `ovos-config` selects this plugin. To select it in your own file, use this block:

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

Restart OpenVoiceOS after you change the file.

## Plugin keys

Put these keys in `listener.VAD.ovos-vad-plugin-silero`.

<!-- keys: SileroVAD -->
| Key | Default | Effect |
| :--- | :--- | :--- |
| `model` | the bundled `silero_vad.onnx` | Path to a different model file |
| `threshold` | `0.2` | A chunk with a speech probability below this value is silence |

A high `threshold` marks more chunks as silence. A low `threshold` marks more chunks as speech.

## Keys that the plugin manager reads

`ovos-plugin-manager` reads these keys from the same block. The [`VADEngine` template](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/templates/vad.py) reads the first three keys. The [VAD factory](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/vad.py) reads `fallback_module`.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `padding_duration_ms` | `300` | Length of the sliding window that `extract_speech` uses, in milliseconds |
| `frame_duration_ms` | `30` | Length of each frame that `extract_speech` gives to the model, in milliseconds |
| `thresh` | `0.8` | `extract_speech` starts when more than this share of the window is speech, and stops when more than this share is silence |
| `fallback_module` | none | VAD plugin that the factory loads when this plugin does not load |

The stock `mycroft.conf` sets `fallback_module` to `ovos-vad-plugin-precise`. The factory uses the fallback only at load time.

## When the listener calls the plugin

`ovos-dinkum-listener` calls the plugin in these cases:

- After the wake word, to find the start and the end of the voice command.
- Before the wake word, when `listener.vad_pre_wake_enabled` is `true`. The wake word engine then gets audio only after the plugin finds speech.
- In recording mode, continuous mode and hybrid mode, to find speech.
- To remove silence from the command before speech to text. This occurs when `listener.remove_silence` is `true`, the speech to text plugin does not stream, and the recording is longer than 1 second. The listener calls `extract_speech` for this. It keeps the full recording when `extract_speech` returns no audio or less than 1 second of audio.

The listener sets the timing of the command with its own keys, for example `listener.silence_end` and `listener.recording_timeout`.

## Audio format

| Property | Value |
| :--- | :--- |
| Sample rate | 16000 Hz |
| Sample size | 16-bit signed PCM |
| Channels | 1 |

The plugin reads each chunk as 16-bit samples. It does not resample the audio, and it does not examine the sample rate. Keep `listener.sample_rate` at `16000`.

A microphone that sends 32-bit samples gives wrong results. [Issue 34](https://github.com/OpenVoiceOS/ovos-vad-plugin-silero/issues/34) tracks this limit. To prevent the problem, set the microphone plugin to send 16-bit samples.

## Model state

The model keeps a state from one chunk to the next. The `reset()` method clears the state.

ONNX Runtime uses one intra-op thread and one inter-op thread for the model. No configuration key changes these two numbers.

## Custom model

The `model` key takes the path of an ONNX file. The plugin does not download a model, and it does not expand `~` in the path.

The file must have the same interface as the bundled model:

| Tensor | Direction | Content |
| :--- | :--- | :--- |
| `input` | in | Audio samples as `float32`, shape `(1, samples)` |
| `h0` | in | State, shape `(2, 1, 64)` |
| `c0` | in | State, shape `(2, 1, 64)` |
| first output | out | Shape `(1, 2, 1)`. The plugin reads the second value as the speech probability |
| second and third output | out | The `h0` and `c0` values for the next call |

---

[Home](index.md) · [Next →](wake-word-verifier.md)
