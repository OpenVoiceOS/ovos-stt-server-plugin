# OVOS STT server plugin documentation

<!-- agent-hint
covers: the reading order of the documentation
source: ovos_stt_plugin_server/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

The plugin gives an OpenVoiceOS device speech-to-text from a server, so the device runs no speech engine.
Install instructions are in the [README](../README.md).

```mermaid
flowchart LR
    L[listener] -->|audio| P[ovos-stt-plugin-server]
    P -->|POST /stt| S[STT server]
    S -->|text| P
    P -->|text| L
```

| Page | What you get there |
|---|---|
| [Configuration](configuration.md) | All keys, server selection, public servers, failures and TLS. |
| [Audio language detection](language-detection.md) | How to enable the second plugin and what it returns. |
| [Run your own server](self-hosting.md) | Server commands, a Vosk example and the HTTP calls that a server must answer. |
| [Use from Python](python.md) | Entry points, classes and methods. |
