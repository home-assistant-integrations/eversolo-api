## Context

The repository is a fresh `uv` project (`src/eversolo_api/__init__.py` with a placeholder `main()`, Python ≥ 3.13, `uv_build` backend, no dependencies). The only input is `docs/dev/eversolo-api.md`, an English translation of the Zidoo Network Open API v1.0.1, which Eversolo DMP streamers implement on port `9529` without authentication.

Relevant traits of the device API:
- Plain HTTP `GET` with query parameters; responses are JSON, but some are served as `text/plain`, and `setPowerOption` returns `{}` without `status`.
- Success is signalled by `"status": 200` in most bodies; data endpoints such as `getState` and `getPlayQueue` contain no `status` at all.
- Field and parameter typos must be used verbatim on the wire: `currenttVolume`, `formt`, `laungaue`, `positon`.
- The audio-track get/set pages duplicate the subtitle paths (upstream defect).
- Wake-on-LAN is out-of-band UDP (`255.255.255.255:9517`).

The primary consumer is expected to be a Home Assistant integration (the project lives under `HomeAssistant/`), which imposes asyncio, a shared `aiohttp` session, and no blocking I/O.

## Goals / Non-Goals

**Goals:**
- Async, fully typed client covering every correctly documented endpoint.
- Clean Python models that hide wire quirks (typos, string/number mixing) but keep `raw` access.
- A predictable exception hierarchy so callers can tell "offline" from "bad request".
- High unit-test coverage without needing a real device.

**Non-Goals:**
- Synchronous API (callers can use `asyncio.run`).
- Device discovery (mDNS/SSDP); not described in the API doc.
- Absolute volume setting (the device API has none; volume is relative via keys only), library browsing, or other undocumented endpoints.
- "Previous" chapter/video helpers: only `tag=1` (next) is documented for `changevideo`.
- Polling/push subscriptions, retries, or caching of state; left to consumers (e.g. an HA `DataUpdateCoordinator`).
- Audio-track endpoints (defective in source doc).

## Decisions

### D1: `aiohttp` async client with optional injected session
`EversoloClient(host, port=9529, *, session=None, timeout=10.0)`. If `session` is given, use it and never close it; otherwise create one lazily and close it in `close()` / `__aexit__`.
- *Why:* Home Assistant requires sharing its `aiohttp` session (`async_get_clientsession`), and `aiohttp` is already in HA's dependency set, so no extra install.
- *Alternatives:* `httpx` (sync+async in one, but an extra dependency for HA and not its idiomatic choice); `requests` (blocking, unusable in HA event loop).

### D2: Single private transport method
All endpoints go through `async def _request(path, params=None) -> dict[str, Any]`:
1. `GET` with `aiohttp.ClientTimeout(total=timeout)`; query values converted to `str`.
2. Map `asyncio.TimeoutError` → `EversoloTimeoutError`, `aiohttp.ClientError` → `EversoloConnectionError`.
3. Non-2xx HTTP → `EversoloResponseError(http_status=…)`.
4. Read body as text and `json.loads` it (ignore Content-Type); empty body → `{}`; decode failure or non-object → `EversoloResponseError`.
5. If `"status"` key present and `!= 200` → `EversoloResponseError(device_status=…)`.
- *Why:* One choke point for quirks, logging (`logging.getLogger(__name__)` at DEBUG), and tests. Using `resp.json()` would fail on `text/plain`.

### D3: Frozen dataclasses with `from_dict` and `raw`
Models are `@dataclass(frozen=True, slots=True, kw_only=True)` with a `@classmethod from_dict(cls, data: Mapping[str, Any])` and a `raw: Mapping[str, Any]` field (excluded from `repr`/`eq`). Helper coercers (`_int`, `_str`, `_bool`, `_int_from_str`) tolerate missing/mistyped values and return `None`/defaults.
- *Why:* Zero extra dependencies, immutable, hashable-friendly, and HA entities can consume them directly. Lenient parsing because firmware versions differ.
- *Alternatives:* `pydantic` (heavy dependency, version conflicts with HA historically); `mashumaro` (extra dependency, less transparent with typo mapping); `TypedDict` (no normalization of names).

### D4: Enums
- `Key(StrEnum)` – full documented key table; methods accept `Key | str`.
- `LoopMode(IntEnum)` – 0–3 per doc.
- `PlaybackState(IntEnum)` – `PLAYING=3`, `PAUSED=4`, `UNKNOWN=-1`; parsing maps unrecognized codes to `UNKNOWN` while `state_code` keeps the raw value.
- `PowerAction(StrEnum)` – `poweroff`, `reboot`, `standby`, `timeshutdown`; methods accept `PowerAction | str` since devices report their own tags.
- *Why:* Python 3.13 has `StrEnum` natively; enums give autocomplete while `| str` keeps forward compatibility with firmware.

### D5: Wake-on-LAN as standalone async function
`send_magic_packet(mac, *, broadcast="255.255.255.255", port=9517)` in `wol.py`, using `loop.create_datagram_endpoint(..., allow_broadcast=True)`. `EversoloClient.wake(mac=None)` falls back to `net_mac` cached from the last `get_device_info()`.
- *Why:* WOL needs no HTTP session and is useful before a client is configured; async avoids blocking the loop.
- *Alternatives:* `wakeonlan` PyPI package (synchronous, extra dependency for ~15 lines of code).

### D6: Module layout
```
src/eversolo_api/
  __init__.py      # public re-exports, __all__
  client.py        # EversoloClient
  models.py        # dataclasses + coercion helpers
  enums.py         # Key, LoopMode, PlaybackState, PowerAction
  exceptions.py    # EversoloError hierarchy
  const.py         # DEFAULT_PORT, DEFAULT_TIMEOUT, endpoint paths
  wol.py           # send_magic_packet
  __main__.py / cli.py  # diagnostic CLI
  py.typed
```
Endpoint paths live in `const.py` so tests assert against the same constants the spec lists. `src/main.py` (placeholder) is deleted.

### D7: Diagnostic CLI
`eversolo-api <host> [--port] <command>` with commands `info`, `state`, `queue`, `io`, `power-options`, `key <KEY>`, `wake <MAC>`; prints model data as JSON (`dataclasses.asdict` minus `raw`, or `--raw`). Built with `argparse` + `asyncio.run`, no extra dependency.
- *Why:* The existing `[project.scripts]` entry already exists; a CLI is the fastest way to validate against real hardware and capture fixtures.

### D8: Testing
`pytest` + `pytest-asyncio` (auto mode) against a local `aiohttp.web` fake device (`aiohttp.test_utils.TestServer`) that serves canned payloads and records request URLs. (`aioresponses` was dropped during implementation: 0.7.9 is incompatible with aiohttp 3.14's `ClientResponse` signature; a real loopback server also exercises Content-Type handling, refused connections and timeouts for real.) Fixtures in `tests/fixtures/*.json` copied from the API document samples. Tests assert exact path and query (including `positon`, `playLast`, `setOutInputList`). WOL tested by binding a UDP socket on `127.0.0.1` and passing `broadcast="127.0.0.1"` and a free port. Tooling: `ruff` (lint+format) and `mypy --strict` as dev dependencies via `uv add --dev`.

## Risks / Trade-offs

- **Doc vs. firmware drift** (fields missing or typed differently on DMP firmware vs. the UHD8000 samples) → lenient coercion, `raw` access, CLI to capture real payloads for new fixtures.
- **Assumed `changeStatus` values** (`0` = pause, `1` = play, used by `pause_video()` / `resume_video()`) → keep `set_video_status(int)` public as an escape hatch, state the assumption in docstrings, verify on hardware.
- **`inputIndex` semantics** → `current_input` matches the input's `index` field first and falls back to list position; `current_output` uses list position (outputs have no `index` field).
- **`status` check could reject valid responses** if a firmware returns non-200 informational codes → only check when key present; exception carries raw body for diagnosis.
- **Broadcast WOL blocked** on some networks/containers → `broadcast` argument lets callers target a subnet broadcast address.
- **No absolute volume** → the device API has no such endpoint; only relative volume via keys. Consumers (e.g. an HA media player) must expose volume step/mute only.

## Migration Plan

Greenfield; nothing to migrate. Release as `0.1.0` once tests pass; rollback = previous (empty) package.

## Open Questions

- Should the CLI stay in the library or move to a separate tool package later?
