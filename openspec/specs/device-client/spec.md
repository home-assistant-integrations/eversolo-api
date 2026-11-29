# device-client Specification

## Purpose

Async client for the Eversolo / Zidoo network control API: construction, HTTP transport, session lifecycle, response parsing, error hierarchy, device identity, and the typed public package surface.

## Requirements

### Requirement: Client construction and base URL
The library SHALL provide an `EversoloClient` class constructed with a `host` (IP address or hostname), an optional `port` defaulting to `9529`, an optional request `timeout` in seconds defaulting to `10`, and an optional externally owned `aiohttp.ClientSession`. All requests SHALL be sent as HTTP `GET` to `http://<host>:<port><path>`.

#### Scenario: Default port
- **WHEN** a client is created with `EversoloClient("192.168.1.50")` and any endpoint method is called
- **THEN** the request is sent to `http://192.168.1.50:9529/<endpoint path>`

#### Scenario: Custom port
- **WHEN** a client is created with `port=8080`
- **THEN** requests are sent to `http://<host>:8080/<endpoint path>`

#### Scenario: IPv6 host
- **WHEN** a client is created with host `fe80::1`
- **THEN** the base URL brackets the address as `http://[fe80::1]:9529`

### Requirement: Session ownership and lifecycle
The client SHALL use an injected `aiohttp.ClientSession` when provided and SHALL NOT close it. When no session is provided, the client SHALL lazily create its own session and SHALL close it on `close()`. The client SHALL support `async with` usage, closing its owned session on exit.

#### Scenario: Injected session is not closed
- **WHEN** a client created with an external session is closed
- **THEN** the external session remains open

#### Scenario: Owned session is closed
- **WHEN** a client created without a session is used inside `async with EversoloClient(host) as client:` and the block exits
- **THEN** the internally created session is closed

### Requirement: Response parsing
The client SHALL parse every response body as JSON regardless of its `Content-Type` (the device returns JSON with `text/plain` for some endpoints). An empty body or `{}` SHALL be treated as a successful empty result.

#### Scenario: JSON body served as text/plain
- **WHEN** the device answers `sendkey` with `Content-Type: text/plain` and body `{"status": 200}`
- **THEN** the call succeeds without raising

#### Scenario: No Content-Type header
- **WHEN** the device answers without any `Content-Type` header (observed on DMP-A6 firmware v1.6.40)
- **THEN** the body is still parsed as JSON

#### Scenario: Empty object response
- **WHEN** the device answers `setPowerOption` with body `{}`
- **THEN** the call succeeds without raising

### Requirement: Error hierarchy
The library SHALL define `EversoloError` as the base exception and the subclasses `EversoloConnectionError` (network/connection failures), `EversoloTimeoutError` (request exceeded the timeout), and `EversoloResponseError` (non-2xx HTTP status, body that is not valid JSON, or a JSON `status` field present and not equal to `200`). `EversoloResponseError` SHALL expose the HTTP status, the device `status` value, the device `msg` text (as `device_message`, also included in the exception message) and the raw body when available. No `aiohttp` or `asyncio` exception SHALL escape a public client method.

#### Scenario: Device unreachable
- **WHEN** the host refuses the connection
- **THEN** `EversoloConnectionError` is raised

#### Scenario: Request timeout
- **WHEN** the device does not answer within the configured timeout
- **THEN** `EversoloTimeoutError` is raised

#### Scenario: Device reports failure status
- **WHEN** a response body contains `{"status": 500}`
- **THEN** `EversoloResponseError` is raised with `device_status == 500`

#### Scenario: Device failure with message
- **WHEN** a video endpoint answers `{"status": 801, "msg": "The application element is not registered"}` (no video player active)
- **THEN** `EversoloResponseError` is raised with `device_status == 801`, `device_message == "The application element is not registered"`, and the message text appears in `str(error)`

#### Scenario: Invalid JSON
- **WHEN** a response body is `<html>error</html>`
- **THEN** `EversoloResponseError` is raised

### Requirement: Device information
The client SHALL provide `get_device_info()` calling `GET /ZidooControlCenter/getModel` and returning an immutable `DeviceInfo` model with at least: `model`, `display_model`, `device_name`, `ip`, `net_mac`, `wifi_mac`, `firmware`, `android_version`, `language`, and the capability flags `able_remote_boot`, `able_remote_shutdown`, `able_remote_reboot`, `able_remote_sleep`, `able_music_service`, `has_dsp_setting`, `has_eq_setting`, `has_multiroom`, `has_source_in_setting`. Missing fields SHALL default to `None` (strings) or `False` (flags) instead of raising.

#### Scenario: Parse documented sample
- **WHEN** `getModel` returns the sample payload from the API document
- **THEN** `DeviceInfo.model == "UHD8000"`, `net_mac == "80:0a:80:5d:5e:fe"`, `firmware == "v1.2.22"` and `able_remote_reboot is True`

#### Scenario: Missing capability flag
- **WHEN** `getModel` returns a payload without `hasMultroom`
- **THEN** `DeviceInfo.has_multiroom is False`

### Requirement: Raw payload access
Every response model SHALL expose the original decoded JSON mapping as a `raw` attribute so callers can read fields the library does not model.

#### Scenario: Unmodelled field
- **WHEN** `getModel` returns `"nationcode": "156"`
- **THEN** `device_info.raw["nationcode"] == "156"`

### Requirement: Typed public API
The package SHALL ship a `py.typed` marker and fully annotated public API, and SHALL re-export the client, models, enums, exceptions and Wake-on-LAN helper from `eversolo_api`.

#### Scenario: Top-level imports
- **WHEN** a consumer runs `from eversolo_api import EversoloClient, DeviceInfo, Key, LoopMode, EversoloError`
- **THEN** the import succeeds
