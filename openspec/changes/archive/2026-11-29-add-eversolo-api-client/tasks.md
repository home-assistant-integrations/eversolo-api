## 1. Project Setup

- [x] 1.1 Update `pyproject.toml`: description, `aiohttp` runtime dependency, console script `eversolo-api = "eversolo_api.cli:main"`
- [x] 1.2 Add dev dependencies via `uv add --dev pytest pytest-asyncio ruff mypy`; configure pytest (`asyncio_mode = "auto"`, `testpaths = ["tests"]`), ruff and `mypy --strict` in `pyproject.toml`
- [x] 1.3 Delete placeholder `src/main.py` and the placeholder `main()` in `src/eversolo_api/__init__.py`; add `src/eversolo_api/py.typed`
- [x] 1.4 Create `tests/` with `conftest.py` and `tests/fixtures/` JSON files copied from the API doc samples (getModel, getPowerOption, getState, getPlayQueue, getPlayStatus, getSubtitleList, getPlaylist, getInputAndOutputList)

## 2. Core Foundations

- [x] 2.1 Create `const.py` with `DEFAULT_PORT = 9529`, `DEFAULT_TIMEOUT = 10.0`, WOL defaults, and all endpoint path constants
- [x] 2.2 Create `exceptions.py` with `EversoloError`, `EversoloConnectionError`, `EversoloTimeoutError`, `EversoloResponseError(http_status, device_status, body)`
- [x] 2.3 Create `enums.py` with `Key` (full documented key table), `LoopMode`, `PlaybackState` (incl. `UNKNOWN`), `PowerAction`
- [x] 2.4 Test: `Key` contains every value from the API doc key table; enum wire values match exactly

## 3. Client Transport

- [x] 3.1 Implement `EversoloClient.__init__` (host, port, session, timeout), base URL building incl. IPv6 bracketing
- [x] 3.2 Implement session ownership: lazy owned session, `close()`, `__aenter__`/`__aexit__`, never close injected session
- [x] 3.3 Implement `_request(path, params)`: text→JSON parsing ignoring Content-Type, empty body → `{}`, exception mapping, HTTP status check, device `status != 200` check, DEBUG logging
- [x] 3.4 Tests: default/custom port, IPv6 URL, session ownership, `text/plain` JSON, `{}` body, connection refused, timeout, `{"status": 500}`, invalid JSON

## 4. Models

- [x] 4.1 Implement coercion helpers (`_int`, `_float`, `_str`, `_bool`, `_int_from_str`) tolerant of missing/mistyped values
- [x] 4.2 Implement `DeviceInfo` and `PowerOption` with `from_dict` and `raw`
- [x] 4.3 Implement `MusicState`, `MusicTrack`, `VolumeInfo` (incl. `currenttVolume` mapping and `level`), `PlaybackOutputInfo`
- [x] 4.4 Implement `PlayQueue` and `QueueTrack`
- [x] 4.5 Implement `VideoStatus`, `VideoInfo` (`formt` → `format`), `IndexedInfo`, `SubtitleList`, `Subtitle` (`laungaue` → `language`, `isClose` → `is_off`), `VideoPlaylist`, `PlaylistItem`
- [x] 4.6 Implement `AudioIOState`, `AudioInput`, `AudioOutput`, `OutputPortInfo` with `current_input` (match `index` field, fall back to list position) and `current_output` (list position) properties
- [x] 4.7 Tests: parse every fixture and assert the values listed in the spec scenarios; missing-field and unknown-code cases

## 5. Device Info & Power

- [x] 5.1 Implement `get_device_info()` (caches `net_mac` for `wake()`)
- [x] 5.2 Implement `send_key(key: Key | str)`, `volume_up()`, `volume_down()`, `toggle_mute()`
- [x] 5.3 Implement `get_power_options()`, `set_power_option(tag: PowerAction | str)`, `power_off()`, `reboot()`, `standby()`
- [x] 5.4 Implement `wol.py` `send_magic_packet(mac, *, broadcast, port)` with MAC validation/normalization
- [x] 5.5 Implement `EversoloClient.wake(mac=None)` using cached MAC or raising `EversoloError`
- [x] 5.6 Tests: request paths/queries for each method; WOL packet layout via local UDP socket; malformed MAC; wake with/without cached MAC

## 6. Music Control

- [x] 6.1 Implement `get_music_state()` and `get_play_queue()`
- [x] 6.2 Implement `play_from_queue(music_id, *, music_type, seek_ms, play_mode)` with all documented default parameters
- [x] 6.3 Implement `next_track()` (`playNext`), `previous_track()` (`playLast`), `play_pause()` (`playOrPause`)
- [x] 6.4 Implement `seek_music(position_ms)` (`time=`, reject negatives) and `set_loop_mode(mode)`
- [x] 6.5 Tests: exact paths and query parameters for every music method; negative seek raises without request

## 7. Video Control

- [x] 7.1 Implement `get_video_status()`, `get_subtitles()`, `set_subtitle(index)`
- [x] 7.2 Implement `get_video_playlist()`, `play_video(index)`
- [x] 7.3 Implement `seek_video(position_ms)` using the `positon` parameter (reject negatives)
- [x] 7.4 Implement `change_video(type_, tag)`, `next_chapter()`, `next_video()` (no "previous" helpers)
- [x] 7.5 Implement `set_video_status(status)`, `pause_video()` (`status=0`), `resume_video()` (`status=1`) and `stop_video()` (via `Key.MEDIA_STOP`); document the assumed status values in docstrings
- [x] 7.6 Tests: exact paths/queries incl. `positon` and `changeStatus` values; assert no audio-track wrapper and no `previous_chapter`/`previous_video` methods exist

## 8. Audio Routing

- [x] 8.1 Implement `get_audio_io()`
- [x] 8.2 Implement `set_input(tag | AudioInput)` (`setInputList`) and `set_output(tag | AudioOutput)` (`setOutInputList`) returning parsed `AudioIOState`
- [x] 8.3 Tests: paths/queries, model-or-tag argument, response parsed into `AudioIOState`, `current_input` by `index` field and by list-position fallback, out-of-range current index → `None`

## 9. Public API, CLI & Docs

- [x] 9.1 Populate `__init__.py` re-exports and `__all__`; test top-level imports
- [x] 9.2 Implement `cli.py` (`argparse` + `asyncio.run`): `info`, `state`, `queue`, `io`, `power-options`, `key <KEY>`, `wake <MAC>`, `--port`, `--raw`; add `__main__.py`
- [x] 9.3 Test CLI argument parsing and JSON output with a mocked client
- [x] 9.4 Write `README.md`: install, async usage example, HA session injection, API quirks, excluded endpoints, CLI usage

## 10. Verification

- [x] 10.1 `uv run ruff check . && uv run ruff format --check .` pass
- [x] 10.2 `uv run mypy --strict src` passes
- [x] 10.3 `uv run pytest` passes
- [x] 10.4 `uv build` produces wheel and sdist containing `py.typed`
- [x] 10.5 (Optional, needs hardware) Smoke-test CLI against a real DMP streamer; capture any payload differences as new fixtures
  - Verified on DMP-A6 fw v1.6.40 (read-only endpoints, payloads fetched via `curl` because macOS Local Network privacy blocked the uv Python binary). Fixes: queue sample rate from `SampleRate`, `device_message` on errors, `PowerAction.SCREEN`. Fixtures `tests/fixtures/dmp_a6_*.json`.
