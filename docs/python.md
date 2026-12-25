# Use from Python

<!-- agent-hint
covers: the three classes, their signatures and methods, two examples
source: ovos_vad_plugin_silero/__init__.py, test/test_verifier.py
generated: no
verify: python3 docs/check_examples.py
see: docs/configuration.md, docs/wake-word-verifier.md
-->

This page tells you how to call the plugins from your own code. All audio is 16 kHz, 16-bit, mono PCM.

## VAD

`SileroVAD(config=None, sample_rate=None)` reads the keys of [VAD configuration](configuration.md) from `config`.

| Method | Result |
| :--- | :--- |
| `is_silence(chunk)` | True when the speech probability of the chunk is below `threshold` |
| `extract_speech(audio)` | The audio from the start of speech to the next long silence, or `None` when the audio ends first |
| `reset()` | Clears the model state |

This code reads a WAV file in chunks of 512 samples:

```python
import wave

from ovos_vad_plugin_silero import SileroVAD

vad = SileroVAD({"threshold": 0.2})
with wave.open("command.wav") as wav:
    while True:
        chunk = wav.readframes(512)
        if len(chunk) < 1024:
            break
        print(vad.is_silence(chunk))
```

## Verifier

`SileroVADVerifier(config=None)` takes the keys of [Wake word verifier](wake-word-verifier.md). The method `verify(chunk)` returns True when it accepts the audio.

This code gives 1.92 s of digital silence to the verifier:

```python
from ovos_vad_plugin_silero import SileroVADVerifier

verifier = SileroVADVerifier()
print(verifier.verify(bytes(61440)))
```

```text
False
```

## Model wrapper

`SileroVoiceActivityDetector(onnx_path, intra_threads=1, inter_threads=1)` runs the model file that you give.

To get probabilities, call the object with a NumPy array of samples, `detector(audio_array, sample_rate=16000)`. It returns an array, and the first value is the speech probability.

The array has one dimension, or the shape `(1, samples)`. The call raises `ValueError` for a batch of more than one, or for a `sample_rate` other than 16000.

`SileroVAD` and `SileroVADVerifier` give the 16-bit sample values to this object without scaling. The method `reset()` clears the model state.

---

[← Prev](wake-word-verifier.md) · [Home](index.md)
