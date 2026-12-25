# Audio language detection

<!-- agent-hint
covers: the audio transformer ovos-audio-lang-server-plugin, its section, its keys and its result
source: ovos_stt_plugin_server/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, python.md
-->

The package has a second plugin, `ovos-audio-lang-server-plugin`, for a device that hears more than one language.
It sends the audio of an utterance to a server, and the server names the language.

## Enable it

It is an audio transformer, so it goes in the top-level `audio_transformers` section.
Put the other languages of the household in `secondary_langs`.

```json
{
  "secondary_langs": ["pt-PT"],
  "audio_transformers": {
    "ovos-audio-lang-server-plugin": {
      "urls": ["http://192.168.1.50:8080/lang_detect"]
    }
  }
}
```

The listener release decides which section turns the transformer on.

| `ovos-dinkum-listener` | Section that enables the transformer |
|---|---|
| 0.8.2a2 and later | `audio_transformers` |
| before 0.8.2a2, which includes the stable release 0.5.0 | `listener.audio_transformers` |

The plugin reads its keys from the top-level `audio_transformers` section with each of these releases.
With a release before 0.8.2a2, use this block:

```json
{
  "secondary_langs": ["pt-PT"],
  "listener": {
    "audio_transformers": {
      "ovos-audio-lang-server-plugin": {}
    }
  },
  "audio_transformers": {
    "ovos-audio-lang-server-plugin": {
      "urls": ["http://192.168.1.50:8080/lang_detect"]
    }
  }
}
```

To turn the transformer off, set `"active": false` in the section that enables it.

## Keys

| Key | Default | Effect |
|---|---|---|
| `urls` | none | A `/lang_detect` URL, or a list of URLs that the plugin tries in order. |
| `verify_ssl` | `true` | The plugin checks the TLS certificate of the server. |
| `user_agent` | the `requests` user agent | The `User-Agent` header of each request. |
| `timeout` | `5` | The `timeout` value of each `requests` call, in seconds. |

The detector reads `urls` only, not `url`.
The `urls` of the STT section do not apply to the detector.

With no `urls`, the plugin sends the audio to one public server:

- `https://stt.smartgic.io/fasterwhisper/lang_detect`

The notes on [public servers](configuration.md#public-servers) apply to it too.

## What it does

The valid languages are the global `lang` and the `secondary_langs`.
With one valid language, the plugin returns that language with confidence `1.0` and sends no request.

With two or more, the plugin posts the audio with the query parameter `valid_langs`.
The server answers with a JSON object that has the keys `lang` and `conf`.
When every server fails, the plugin returns the global `lang` with confidence `0.0`.

As a transformer, it adds `stt_lang` and `lang_probability` to the context of the utterance.
The listener compares the primary language subtags, for example `pt` in `pt-PT`.
It uses `stt_lang` when the subtag is that of a language in `secondary_langs` and not that of the global `lang`.
In other cases, the listener uses the global `lang`.
The priority of the transformer is `10`.

The server must be able to detect languages.
The prerelease of `ovos-stt-http-server` uses the plugin that you name with `--lang-engine`, or the STT engine.
When neither one detects languages, that server answers with status `501`.

## With the STT plugin

The STT plugin makes its own detector for a call of `transcribe` with `lang="auto"`.
That detector reads the same top-level `audio_transformers` section.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](self-hosting.md)
