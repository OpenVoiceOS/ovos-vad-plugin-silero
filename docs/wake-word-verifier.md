# Wake word verifier

<!-- agent-hint
covers: how to turn on ovos-ww-verifier-silero, how it decides, its keys, the audio that it gets
source: ovos_vad_plugin_silero/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/configuration.md, docs/python.md
-->

This page tells you how to use `ovos-ww-verifier-silero`. The verifier examines the audio of a wake word detection, and it rejects the detection when the audio holds too little speech.

## Turn it on

The verifier is not a value of `listener.VAD.module`. It has its own section, `listener.ww_verifiers`.

1. Install a listener that runs verifiers. The stable release of `ovos-dinkum-listener` runs no verifier.

   ```bash
   uv pip install --prerelease=allow "ovos-dinkum-listener>=0.6.0a1"
   ```

2. Add this block to `mycroft.conf`:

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

3. Restart OpenVoiceOS.

The listener loads each installed verifier unless its block has `"enabled": false`. The stock `mycroft.conf` of the `ovos-config` prereleases sets `false` for this verifier.

## Pre-wake VAD

The key `listener.vad_pre_wake_enabled` makes the listener run the VAD before the wake word engine. The stock `mycroft.conf` of the `ovos-config` prereleases says that the verifier is of no use while this key is `true`.

With the key at `true`, the audio that the verifier gets starts after the chunk in which the VAD finds speech. The start of the wake word can then be absent from that audio. Set the key to `false` when you use the verifier.

## How it decides

1. The verifier cuts the audio into frames of 512 samples, which is 32 ms. The frames end at the detection. It drops a partial frame at the start.
2. It clears the model state, then gives each frame to the model.
3. A frame is speech when its probability is `threshold` or more.
4. It moves a window of `window_seconds` over the frames and finds the window with the most speech.
5. It accepts the detection when the share of speech frames in that window is `min_speech_ratio` or more.

<!-- derived: window -->
With the code defaults, the window is 31 frames, and it must hold 5 speech frames.

The verifier takes the share from the best window only, so silence outside that window does not lower it. When the audio is shorter than the window, the window is the full audio. The verifier rejects audio of less than one frame. It also rejects audio with an odd number of bytes.

## Audio that it gets

The listener gives the verifier the last chunks up to the detection. The key `listener.wakeword_chunks_to_save` sets the number of chunks, and its default is 15. With chunks of 4096 bytes, 15 chunks are 1.92 s of audio. The wake word must be inside that audio.

The listener applies the verifier to wake words. It does not apply it to hotwords, stop words or wake-up words.

A verifier that does not load does not stop the listener. A verifier that raises an exception does not reject the detection.

## Keys

Put these keys in `listener.ww_verifiers.ovos-ww-verifier-silero`.

<!-- keys: SileroVADVerifier -->
| Key | Default | Effect |
| :--- | :--- | :--- |
| `model` | the bundled `silero_vad.onnx` | Path to a different model file |
| `threshold` | `0.5` | Speech probability that a frame needs to count as speech |
| `min_speech_ratio` | `0.15` | Share of speech frames that the best window needs |
| `window_seconds` | `1.0` | Length of the window, in seconds |

The listener also reads `enabled` from this block.

The stock `mycroft.conf` of the `ovos-config` prereleases sets `threshold` to `0.1`. That value replaces the code default, and it applies to each frame.

The `model` key has the same rules as for the VAD plugin. See [Custom model](configuration.md#custom-model).

---

[← Prev](configuration.md) · [Home](index.md) · [Next →](python.md)
