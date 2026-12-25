# OVOS STT server plugin

<!-- agent-hint
covers: what the plugin does, install, the mycroft.conf block, the key table, a Python example
source: ovos_stt_plugin_server/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin sends recorded speech to a speech-to-text server over HTTP and gets the text back.
The server runs the speech engine, for example [ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server).
The default OpenVoiceOS configuration selects this plugin.

**With no server URL in the configuration, the plugin sends your audio to public community servers.**
Set `urls` to [your own server](docs/self-hosting.md) to choose where the audio goes.

The package also has an [audio language detection](docs/language-detection.md) plugin.

## Install

```bash
uv pip install --prerelease=allow ovos-stt-plugin-server
```

Use `--prerelease=allow`, because these pages describe the prerelease.
The stable release 0.1.3 requires `ovos-plugin-manager` below 3.0.
It also imports `speech_recognition` without a dependency on it ([issue 45](https://github.com/OpenVoiceOS/ovos-stt-server-plugin/issues/45)).

Install the package in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.
The package name is `ovos-stt-plugin-server`, and the repository name is `ovos-stt-server-plugin`.

## Configuration

```json
{
  "stt": {
    "module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": ["http://localhost:8080/stt"]
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `urls` | none | A server URL, or a list of URLs that the plugin tries in order. |
| `url` | none | Same use as `urls`. When this key is present, the plugin ignores `urls`. |
| `verify_ssl` | `true` | `false` stops the check of the TLS certificate. Use it only on a test system. |
| `user_agent` | the `requests` user agent | The `User-Agent` header of each request. |
| `timeout` | `5` | The `requests` timeout in seconds, for each server. |
| `lang` | the global `lang` | The language of a call that gives no language. |

[Configuration](docs/configuration.md) explains server selection and what happens when a server fails.

## Example

This code needs a server on port 8080 and a WAV file with the name `command.wav`.
With `ovos-stt-http-server`, use a file of 16000 Hz and 16 bits, because [the plugin does not send the sample rate](docs/self-hosting.md#what-a-server-must-answer).

```python
from ovos_plugin_manager.utils.audio import AudioFile
from ovos_stt_plugin_server import OVOSHTTPServerSTT

stt = OVOSHTTPServerSTT({"urls": ["http://localhost:8080/stt"]})
with AudioFile("command.wav") as source:
    audio = source.read()
print(stt.execute(audio, language="en-US"))
```

It prints the text that the server sends.
It prints `None` when every server fails.

## Documentation

| Page | What you get there |
|---|---|
| [Configuration](docs/configuration.md) | All keys, server selection, public servers, failures and TLS. |
| [Audio language detection](docs/language-detection.md) | How to enable the second plugin and what it returns. |
| [Run your own server](docs/self-hosting.md) | Server commands, a Vosk example and the HTTP calls that a server must answer. |
| [Use from Python](docs/python.md) | Entry points, classes and methods. |
| [OVOS technical manual: STT server](https://openvoiceos.github.io/beta-technical-manual/stt-server/) | The server and this plugin in the full OpenVoiceOS system. |

## License

[Apache 2.0](LICENSE)
