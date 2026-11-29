# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). Before 1.0.0, minor versions may
contain breaking changes.

## [Unreleased]

## [0.1.0] - 2026-11-29

### Added

- `EversoloClient`: async `aiohttp` client for the Eversolo / Zidoo network control API
  (port `9529`). Accepts an injected session, for example Home Assistant's.
- Typed, immutable response models with Pythonic names for typo'd device fields; the original
  payload stays available as `.raw`.
- Exceptions: `EversoloConnectionError`, `EversoloTimeoutError`, `EversoloResponseError`
  (with `http_status`, `device_status`, `device_message`, `body`).
- Device info, remote keys (`Key` enum), power options and actions, Wake-on-LAN.
- Music: state, play queue, play from queue, next/previous, play/pause, seek, loop mode.
- Video: status, subtitles, playlist, seek, next chapter/video, pause/resume/stop.
- Audio routing: list inputs/outputs, set input source, set output port.
- Diagnostic CLI `eversolo-api <host> info|state|queue|io|power-options|key|wake`.
- `eversolo_api.__version__`.
- Verified against a DMP-A6 on firmware v1.6.40 (read-only endpoints).

[Unreleased]: https://github.com/home-assistant-integrations/eversolo-api/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/home-assistant-integrations/eversolo-api/releases/tag/v0.1.0
