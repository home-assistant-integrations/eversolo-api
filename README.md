# eversolo-api

[![CI](https://github.com/home-assistant-integrations/eversolo-api/actions/workflows/ci.yml/badge.svg)](https://github.com/home-assistant-integrations/eversolo-api/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
![Typed](https://img.shields.io/badge/typing-mypy%20strict-blue)
![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green)
![Status: alpha](https://img.shields.io/badge/status-alpha-orange)

> **Status:** alpha (`0.1.0`). The API may still change between minor versions; see the
> [changelog](CHANGELOG.md).

Async, fully typed Python client for the network control API of **Eversolo DMP streamers**
(DMP-A6, DMP-A8, …). Eversolo devices run Zidoo firmware and expose the *Zidoo Network Open
API* over plain HTTP on port `9529` without authentication. The full endpoint reference is in
[`docs/dev/eversolo-api.md`](docs/dev/eversolo-api.md).

- `asyncio` + `aiohttp`, works with an injected session (e.g. Home Assistant's)
- Immutable dataclass models with Pythonic names; the original payload stays on `.raw`
- Clear exceptions: connection, timeout, and device/response errors
- Wake-on-LAN helper
- Small diagnostic CLI

Requires Python 3.12+.

## Installation

From PyPI (once a release is published):

```bash
uv add eversolo-api              # or: pip install eversolo-api
```

From GitHub, pinned to a release tag:

```bash
uv add "eversolo-api @ git+https://github.com/home-assistant-integrations/eversolo-api@v0.1.0"
# or: pip install "git+https://github.com/home-assistant-integrations/eversolo-api@v0.1.0"
```

In a Home Assistant integration, list it in `manifest.json`:

```json
"requirements": ["eversolo-api==0.1.0"]
```

The only runtime dependency is `aiohttp>=3.9`.

## Usage

```python
import asyncio

from eversolo_api import EversoloClient, Key, LoopMode


async def main() -> None:
    async with EversoloClient("192.168.1.50") as client:
        info = await client.get_device_info()
        print(info.model, info.firmware)

        state = await client.get_music_state()
        if state.track:
            print(state.state.name, state.track.title, state.track.sample_rate)
        if state.volume:
            print("volume", state.volume.display, state.volume.level)

        await client.set_loop_mode(LoopMode.SHUFFLE)
        await client.send_key(Key.VOLUME_UP)

        io = await client.get_audio_io()
        print("output:", io.current_output.name if io.current_output else None)
        await client.set_output("XLR")


asyncio.run(main())
```

### Sharing a session (Home Assistant)

```python
from homeassistant.helpers.aiohttp_client import async_get_clientsession

client = EversoloClient(host, session=async_get_clientsession(hass))
```

The client never closes a session it did not create. Without `session=` it creates its own
and closes it in `close()` / when leaving `async with`.

### Errors

| Exception | Raised when |
| --- | --- |
| `EversoloConnectionError` | device unreachable / connection failed |
| `EversoloTimeoutError` | no answer within `timeout` (default 10 s) |
| `EversoloResponseError` | non-2xx HTTP, invalid JSON, or a body `status` other than `200` (`.http_status`, `.device_status`, `.device_message`, `.body`) |

All inherit from `EversoloError`.

Video endpoints answer `status` `801` ("The application element is not registered") when no
video player is active; this surfaces as `EversoloResponseError` with `device_status == 801`.

### Wake-on-LAN

```python
from eversolo_api import send_magic_packet

await send_magic_packet("80:0a:80:5d:5e:fe")  # 255.255.255.255:9517
await send_magic_packet("80:0a:80:5d:5e:fe", broadcast="192.168.1.255")

# or via the client, using net_mac from the last get_device_info():
await client.wake()
```

## API coverage

| Area | Methods |
| --- | --- |
| Device | `get_device_info`, `send_key`, `volume_up`, `volume_down`, `toggle_mute` |
| Power | `get_power_options`, `set_power_option`, `power_off`, `reboot`, `standby`, `wake` |
| Music | `get_music_state`, `get_play_queue`, `play_from_queue`, `next_track`, `previous_track`, `play_pause`, `seek_music`, `set_loop_mode` |
| Video | `get_video_status`, `get_subtitles`, `set_subtitle`, `get_video_playlist`, `play_video`, `seek_video`, `change_video`, `next_chapter`, `next_video`, `set_video_status`, `pause_video`, `resume_video`, `stop_video` |
| Audio routing | `get_audio_io`, `set_input`, `set_output` |

### Device quirks handled for you

- Some endpoints answer JSON with `Content-Type: text/plain`; `setPowerOption` answers `{}`.
- Typo'd device fields are renamed: `currenttVolume` → `VolumeInfo.current`,
  `formt` → `VideoInfo.format`, `laungaue` → `Subtitle.language`.
- Video seek sends the device's misspelled `positon` parameter.
- Unknown playback state codes map to `PlaybackState.UNKNOWN` (`state_code` keeps the raw value).

### Deliberately not included

- **Absolute volume:** the device API has none. Use the volume keys.
- **Video audio-track list/select:** the upstream documentation maps these to the subtitle
  endpoints (a copy-paste defect). Use `send_key(Key.AUDIO)` to cycle audio tracks.
- **Previous chapter/video:** only `tag=1` (next) is documented for `changevideo`.
  `change_video(type_, tag)` is available for experiments.
- `pause_video()` / `resume_video()` assume `changeStatus` `0` = pause and `1` = play;
  this is not documented upstream.

## Tested devices

| Device | Firmware | Verified | Notes |
| --- | --- | --- | --- |
| DMP-A6 | v1.6.40 | Read-only endpoints (device info, music state, play queue, audio I/O, power options) | Offers power tag `screen`, no `standby`. Video endpoints answer status `801` when no video player is active. Queue entries carry the sample rate in `SampleRate`. |

Commands that change the device's state (keys, power, input/output switching, video
play/pause) are covered by tests against a fake device only. Other Eversolo / Zidoo-firmware
models (DMP-A8, …) are expected to work, since they share the same API. Reports are welcome,
see [Contributing](#contributing).

## CLI

```bash
eversolo-api 192.168.1.50 info
eversolo-api 192.168.1.50 state
eversolo-api 192.168.1.50 --raw queue        # raw device JSON
eversolo-api 192.168.1.50 io
eversolo-api 192.168.1.50 power-options
eversolo-api 192.168.1.50 key VOLUME_UP      # enum name or wire value (Key.VolumeUp)
eversolo-api 192.168.1.50 wake 80:0a:80:5d:5e:fe
```

`python -m eversolo_api …` works too.

## Troubleshooting

**`No route to host` on macOS although `curl` works:** macOS Local Network privacy blocks
non-Apple binaries (such as a uv-managed Python) from reaching LAN addresses. Grant the app
that launches Python (Terminal, IDE, …) access under *System Settings → Privacy & Security →
Local Network*.

## Development

```bash
uv sync
uv run pytest
uv run ruff check . && uv run ruff format --check .
uv run mypy src
```

Tests run against a local `aiohttp.web` fake device serving the sample payloads from the API
document (`tests/fixtures/`), so no hardware is needed.

### Releasing

1. Bump `version` in `pyproject.toml` (`uv version --bump minor`) and move the
   `[Unreleased]` entries in `CHANGELOG.md` under the new version.
2. Commit, then tag and push: `git tag v<version> && git push origin main v<version>`.
3. The `Publish to PyPI` workflow checks that the tag matches the version, runs the tests,
   builds, and publishes via PyPI trusted publishing.

## Contributing

Issues and pull requests are welcome.

- **Bug reports:** include the device model, the firmware version (`eversolo-api <host> info`),
  and the raw response of the failing endpoint (`eversolo-api <host> --raw <command>`).
- **New devices or firmware:** capture raw responses with `--raw`, anonymize the MAC and IP
  addresses, add them to `tests/fixtures/`, and write a regression test (see
  `tests/test_dmp_a6.py`). Then add the device to [Tested devices](#tested-devices).
- **Before opening a PR:** run the checks from [Development](#development). Ruff,
  `mypy --strict` and pytest must all pass.
- **Spec changes:** behavior is specified in `openspec/specs/`. Larger changes go through an
  OpenSpec change (`/opsx:propose`).

## Disclaimer

This is an independent project. It is not affiliated with, endorsed by, or supported by
Eversolo or Zidoo. "Eversolo", "Zidoo" and product names are trademarks of their respective
owners. The library uses the publicly documented Zidoo Network Open API. Use it at your own
risk: power, reboot and input/output commands act on your device directly.

## License

Copyright 2026 Thomas Bonk

Licensed under the [Apache License, Version 2.0](LICENSE).
