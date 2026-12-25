# Silero VAD documentation

<!-- agent-hint
covers: the reading order of the pages and where the two plugins act in the listener
source: ovos_vad_plugin_silero/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

These pages tell you how to set up and use the two Silero plugins for OpenVoiceOS. The [README](../README.md) has the install steps.

The diagram shows where the two plugins act after the wake word engine hears audio:

```mermaid
flowchart LR
    A[Microphone audio] --> B[Wake word engine]
    B -- detection --> C{Silero verifier, if on}
    C -- reject --> A
    C -- accept --> D[Record the command]
    D --> E{Silero VAD finds enough silence, or time limit}
    E -- no --> D
    E -- yes --> F[Speech to text]
```

| Page | What you get there |
| :--- | :--- |
| [VAD configuration](configuration.md) | All VAD keys, the audio format, a custom model |
| [Wake word verifier](wake-word-verifier.md) | How to turn it on, how it decides, its keys |
| [Use from Python](python.md) | The three classes and their methods |
