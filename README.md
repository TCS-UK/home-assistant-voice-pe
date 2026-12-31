# Voice PE firmware with the Alexa wake word

Upstream's [Home Assistant Voice PE](https://github.com/esphome/home-assistant-voice-pe) firmware with "Alexa" added.
Okay Nabu, Hey Jarvis and Hey Mycroft are still there. This is an unofficial personal build, not from Nabu Casa,
ESPHome or Amazon.

## How it works

| When (UTC) | Workflow | What it does |
|---|---|---|
| 07:00 daily | [Sync from upstream](.github/workflows/upstream-sync.yml) | Copies upstream's `dev` branch, its tags, and the models and audio chip firmware it uses into this fork |
| After each sync, and 08:00 daily | [Alexa firmware](.github/workflows/alexa-firmware.yml) | Builds any new stable or beta release from this fork, checks it, and publishes it |

The Voice PE looks for updates at <https://tcs-uk.github.io/home-assistant-voice-pe/>, and Home Assistant shows them as
normal updates. With the device's **Beta firmware** switch on, it gets the newest release including betas, also with Alexa.
If a build or a check fails, nothing new is published.

## Branches

- `alexa` (default): the files on this page. `upstream/` is written by the sync.
- `dev`: an exact copy of upstream. Don't commit to it, or the sync stops.

## Changing something

- **Sensitivity:** the three levels are in [alexa/home-assistant-voice.alexa.yaml](alexa/home-assistant-voice.alexa.yaml).
- **Building again after a change:** run *Alexa firmware* from the Actions tab with *rebuild* ticked. The number after
  `-alexa.` goes up, so Home Assistant offers it as an update.

The wake word models are by Kevin Ahrendt (Apache 2.0, see [alexa/model](alexa/model)).
