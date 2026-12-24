# Configuration

<!-- agent-hint
covers: the keys of the STT plugin, server selection, public servers, failures and TLS
source: ovos_stt_plugin_server/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: language-detection.md, self-hosting.md
-->

This page gives each setting of the STT plugin and tells you how the plugin selects a server.
The settings are in `mycroft.conf`, in the section `stt.ovos-stt-plugin-server`.

## Example

This block uses two servers of your own and gives each one 10 seconds.

```json
{
  "stt": {
    "module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": [
        "http://192.168.1.50:8080/stt",
        "http://192.168.1.51:8080/stt"
      ],
      "timeout": 10
    }
  }
}
```

## Keys

| Key | Default | Effect |
|---|---|---|
| `urls` | none | A server URL, or a list of URLs. |
| `url` | none | Same use as `urls`. When this key is present, the plugin ignores `urls`. |
| `verify_ssl` | `true` | The plugin checks the TLS certificate of the server. |
| `user_agent` | the `requests` user agent | The `User-Agent` header of each request. |
| `timeout` | `5` | The `timeout` value of each `requests` call, in seconds. It is not a total for the list. |
| `lang` | the global `lang` | The language of a call that gives no language. |

The plugin sends the language of the call to the server.
A call with no language uses `lang` from this section, then `lang` from the `stt` section, then the global `lang`.
This order applies when a program builds the engine with `OVOSSTTFactory`.
The plugin has no list of languages: the server and its engine decide which languages work.

`ovos-dinkum-listener` gives a language with each call, so set the global `lang` for the listener.
In this section and in the `stt` section, do not set a `lang` that differs from the global `lang`.
A different value in the `stt` section stops the listener at startup.
A different value in this section stops this plugin from loading as the fallback ([ovos-dinkum-listener issue 293](https://github.com/OpenVoiceOS/ovos-dinkum-listener/issues/293)).

The audio language detector has its own keys in a different section.
See [Audio language detection](language-detection.md).

## Server selection

With `urls` or `url`, the plugin tries the servers in the order that you give.
It returns the answer of the first server that succeeds.

With no URL, the plugin puts these two public servers in random order for each call:

- `https://stt.openvoiceos.pt/stt`
- `https://stt.smartgic.io/fasterwhisper/stt`

A request succeeds when the HTTP status is below 400.
The plugin uses the whole response body as the text.
For this reason, a URL must point to an endpoint that answers in plain text.
On `ovos-stt-http-server`, that endpoint is `/stt`, not `/stt/json`.

A request fails on an HTTP status of 400 or more, a connection error or a timeout.
The plugin logs the error and tries the next server.
When every server fails, `execute` returns `None`.

## Server failure and `fallback_module`

To have a second server ready, put more than one URL in `urls`.

`fallback_module` of the `stt` section does not cover a failure of this plugin's servers ([issue #61](https://github.com/OpenVoiceOS/ovos-stt-server-plugin/issues/61)).
`ovos-dinkum-listener` starts the fallback engine when the primary engine raises an error or returns an empty list.
When every server fails, this plugin does not raise, and its `transcribe` method returns a list with one empty entry.
The listener then finds no text and sends `recognizer_loop:speech.recognition.unknown`.
In continuous listening mode, the listener ignores the empty result.

You can use this plugin as the fallback of a local engine.
The listener then calls it when the local engine raises an error or returns an empty list.

```json
{
  "stt": {
    "module": "ovos-stt-plugin-vosk",
    "fallback_module": "ovos-stt-plugin-server",
    "ovos-stt-plugin-server": {
      "urls": ["http://192.168.1.50:8080/stt"]
    }
  }
}
```

## Public servers

The public servers are a community courtesy, not a service.
They let you try OpenVoiceOS before you set up a server.
They have no guarantee of uptime, speed, accuracy, privacy or continued existence.
They can change or stop without notice.

Use them for demos and tests, not for production.
The audio goes to hardware that you do not control, so do not send audio that must stay private.
For all other use, [run your own server](self-hosting.md).

## TLS

With `verify_ssl` set to `false`, the plugin accepts any certificate and logs a warning.
Use this value only on a test system.
On other systems, use a private CA or a certificate from [Let's Encrypt](https://letsencrypt.org/).

---
[Home](index.md) · [Next →](language-detection.md)
