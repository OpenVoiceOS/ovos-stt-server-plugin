# Run your own server

<!-- agent-hint
covers: server commands, the client block, a Vosk example and the HTTP calls
source: ovos_stt_plugin_server/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, language-detection.md
-->

Your own server keeps the audio on your hardware, and you choose the model.
It also removes the dependence on the uptime of a public server.

## Start a server

[ovos-stt-plugin-onnx-asr](https://github.com/OpenVoiceOS/ovos-stt-plugin-onnx-asr) is the recommended engine.
It runs ONNX models and selects a model for the language of each request.

```bash
uv pip install --prerelease=allow ovos-stt-http-server "ovos-stt-plugin-onnx-asr[cpu]"
ovos-stt-server --engine ovos-stt-plugin-onnx-asr
```

Use `--prerelease=allow`, because the stable releases of these packages are far behind the prereleases.

The server listens on port `8080` of all interfaces and speaks plain HTTP.
Put a reverse proxy in front of it when you need HTTPS.

For a supported GPU, install the `[gpu]` extra in place of `[cpu]`.
Install only one of the two, because both runtimes give the same `onnxruntime` module.

## Point the plugin at the server

```json
{
  "stt": {
    "module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": ["http://192.168.1.50:8080/stt"]
    }
  }
}
```

## Example: Italian with Vosk

The server runs one STT engine, which you name with `--engine`.
This example uses [ovos-stt-plugin-vosk](https://github.com/OpenVoiceOS/ovos-stt-plugin-vosk).

```bash
uv pip install --prerelease=allow ovos-stt-http-server ovos-stt-plugin-vosk
ovos-stt-server --engine ovos-stt-plugin-vosk
```

```json
{
  "lang": "it-IT",
  "stt": {
    "module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": ["http://localhost:8080/stt"]
    },
    "ovos-stt-plugin-vosk": {
      "lang": "it-IT",
      "model": "https://alphacephei.com/vosk/models/vosk-model-small-it-0.22.zip"
    }
  }
}
```

Here the server and the listener run on one machine, so one `mycroft.conf` has the two sections.
The server reads `ovos-stt-plugin-vosk`, and the listener reads `ovos-stt-plugin-server`.
The listener sends the global `lang` with each request, and the Vosk engine selects the model of that language.
For this reason, the global `lang` must be Italian.
With two machines, each machine keeps only its own section, and the listener keeps the global `lang`.
On the listener, replace `localhost` in `urls` with the address of the server.

## What a server must answer

You can use a different server when it answers these calls.

| Call | Request body | Query parameter | Response |
|---|---|---|---|
| `POST` to an STT URL | WAV data | `lang` | The text, as the whole body. |
| `POST` to a detection URL | audio data | `valid_langs`, comma separated | JSON with the keys `lang` and `conf`. |

Each request has the header `Content-Type: audio/wav`.
When the listener calls the detector as a transformer, the body is the audio data without a WAV header.

The plugin sends no `sample_rate` and no `sample_width` parameter.
The prerelease of `ovos-stt-http-server` then assumes 16000 Hz and 2 bytes for each sample.
Record at that format when you use that server.

---
[← Prev](language-detection.md) · [Home](index.md) · [Next →](python.md)
