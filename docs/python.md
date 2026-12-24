# Use from Python

<!-- agent-hint
covers: entry points, classes, methods and two code examples
source: ovos_stt_plugin_server/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, language-detection.md
-->

Use these classes to send audio to a server from your own program.

## Entry points

| Group | Name | Object |
|---|---|---|
| `opm.stt` | `ovos-stt-plugin-server` | `OVOSHTTPServerSTT` |
| `opm.stt.config` | `ovos-stt-plugin-server.config` | `OVOSHTTPServerSTTConfig` |
| `opm.transformer.audio` | `ovos-audio-lang-server-plugin` | `OVOSServerLangClassifier` |

`OVOSHTTPServerSTTConfig` is an empty mapping, because the languages and models depend on the server.

## Speech to text

`OVOSHTTPServerSTT(config)` takes a dictionary with the [keys](configuration.md#keys) of the STT section.
The constructor does not read the STT section of `mycroft.conf`.
With no dictionary, the plugin uses the public servers.
To build the engine that `mycroft.conf` selects, use `OVOSSTTFactory.create()` from `ovos_plugin_manager.stt`.

| Method | Returns |
|---|---|
| `execute(audio, language=None)` | The text, or `None` when every server fails. |
| `transcribe(audio, lang=None)` | A list with one pair of text and confidence `1.0`. |

`audio` is an `AudioData` object from `ovos_plugin_manager.utils.audio`.
With `lang="auto"`, `transcribe` detects the language first.

This code needs a server on port 8080 and a WAV file with the name `command.wav`.
With `ovos-stt-http-server`, use a file of 16000 Hz and 16 bits, because [the plugin does not send the sample rate](self-hosting.md#what-a-server-must-answer).

```python
from ovos_plugin_manager.utils.audio import AudioFile
from ovos_stt_plugin_server import OVOSHTTPServerSTT

stt = OVOSHTTPServerSTT({"urls": ["http://localhost:8080/stt"]})
with AudioFile("command.wav") as source:
    audio = source.read()
for text, confidence in stt.transcribe(audio, lang="pt-PT"):
    print(text, confidence)
```

The plugin does not stream.
It sends one request with all the audio.

## Language detection

`OVOSServerLangClassifier(config)` takes a dictionary with the [keys](language-detection.md#keys) of the detector.
With no dictionary, it reads the top-level `audio_transformers` section.

`detect(audio_data, valid_langs=None)` takes `AudioData` or bytes and returns a language and a confidence.

```python
from ovos_plugin_manager.utils.audio import AudioFile
from ovos_stt_plugin_server import OVOSServerLangClassifier

detector = OVOSServerLangClassifier({"urls": ["http://localhost:8080/lang_detect"]})
with AudioFile("command.wav") as source:
    audio = source.read()
lang, confidence = detector.detect(audio, valid_langs=["en-US", "pt-PT"])
print(lang, confidence)
```

---
[← Prev](self-hosting.md) · [Home](index.md)
