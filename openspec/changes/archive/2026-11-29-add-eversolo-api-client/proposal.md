## Why

Eversolo DMP streamers (DMP-A6, DMP-A8, …) run Zidoo firmware and expose an unauthenticated HTTP control API on port `9529` (documented in `docs/dev/eversolo-api.md`). There is no maintained, typed Python wrapper for it, so every consumer (a Home Assistant integration, MQTT bridge, scripts) would have to hand-roll URL building, parse inconsistent responses (`text/plain` bodies containing JSON, typo'd field names such as `currenttVolume`, `formt`, `laungaue`, `positon`), and reimplement Wake-on-LAN. A small, async, fully typed library gives one tested place for that logic.

## What Changes

- Turn the empty `eversolo_api` package into an installable async client library (`EversoloClient`) built on `aiohttp`, with an optional injected `aiohttp.ClientSession` so it can run inside Home Assistant.
- Wrap every documented HTTP endpoint of the Zidoo/Eversolo Open API v1.0.1:
  - device info (`getModel`) and remote-key sending (`sendkey`) with a `Key` enum
  - power options (`getPowerOption`, `setPowerOption`) and Wake-on-LAN magic packet (UDP `9517`)
  - music playback: state, play queue, play-from-queue, next/previous, play/pause, seek, loop mode
  - video playback: status, subtitles, playlist, play-from-playlist, seek, chapter/video switching, play/pause, stop
  - audio routing: list inputs/outputs, set input source, set output port
- Return typed, immutable dataclass models with Pythonic field names (typos normalized), plus access to the raw JSON for fields not modelled.
- Provide a typed exception hierarchy (connection, timeout, response/status errors).
- Exclude the two upstream-defective audio-track endpoints (they duplicate the subtitle paths); document why.
- Replace the placeholder `main()` console script with a small diagnostic CLI (`eversolo-api <host> info|state|…`).
- Add a test suite (pytest + pytest-asyncio + local fake-device HTTP server) covering request URLs, parameter spelling, and response parsing using the sample payloads from the API doc.

## Capabilities

### New Capabilities
- `device-client`: client lifecycle, HTTP transport, base URL/port/timeout configuration, response parsing, error hierarchy, and device identity/capability info (`getModel`).
- `device-power`: remote-key sending (`Key` enum), power option discovery and execution, and Wake-on-LAN wake-up.
- `music-control`: music playback state (incl. volume and output info), play queue, and transport commands (play from queue, next, previous, play/pause, seek, loop mode).
- `video-control`: video playback status, subtitle list/selection, video playlist and play-from-playlist, seek, chapter/video navigation, play/pause, stop.
- `audio-routing`: listing audio inputs/outputs with current selection, switching input source and output port.

### Modified Capabilities
<!-- none: no existing specs in openspec/specs/ -->

## Impact

- **Code:** new modules under `src/eversolo_api/` (client, models, enums, exceptions, wol, cli); `src/main.py` placeholder removed.
- **Dependencies:** runtime `aiohttp`; dev `pytest`, `pytest-asyncio`, `ruff`, `mypy` (HTTP tests use aiohttp's built-in test server).
- **Packaging:** `pyproject.toml` description, dependencies, `py.typed` marker, console script target updated.
- **Consumers:** intended for a Home Assistant integration / MQTT accessory; no existing consumers break.
