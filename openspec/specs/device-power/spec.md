# device-power Specification

## Purpose

Remote-key sending, power-action discovery and execution, and Wake-on-LAN wake-up for Eversolo devices.

## Requirements

### Requirement: Remote key enum
The library SHALL provide a `Key` string enum containing every key value listed in the API document's "Key names" table (e.g. `Key.LEFT = "Key.Left"`, `Key.MEDIA_PLAY_PAUSE = "Key.MediaPlay.Pause"`, `Key.VOLUME_UP = "Key.VolumeUp"`, `Key.NUMBER_0` … `Key.NUMBER_9`, `Key.POWER_STANDBY = "Key.PowerOn.Standby"`), with values matching the device strings exactly.

#### Scenario: Enum value matches wire value
- **WHEN** `Key.MEDIA_STOP` is used
- **THEN** its value is exactly `"Key.MediaStop"`

#### Scenario: Complete key set
- **WHEN** the enum members are compared against the API document key table
- **THEN** every documented key value is present

### Requirement: Send remote key
The client SHALL provide `send_key(key)` calling `GET /ZidooControlCenter/RemoteControl/sendkey?key=<value>`, accepting a `Key` member or a raw string (to allow undocumented keys).

#### Scenario: Send enum key
- **WHEN** `send_key(Key.VOLUME_DOWN)` is called
- **THEN** the request query is `key=Key.VolumeDown`

#### Scenario: Send raw string key
- **WHEN** `send_key("Key.Custom")` is called
- **THEN** the request query is `key=Key.Custom`

### Requirement: Volume and mute convenience
The client SHALL provide `volume_up()`, `volume_down()` and `toggle_mute()` implemented as `send_key` with `Key.VOLUME_UP`, `Key.VOLUME_DOWN` and `Key.MUTE`. These are the only volume controls: the device API has no endpoint for setting an absolute volume, so the library SHALL NOT provide one.

#### Scenario: Volume up
- **WHEN** `volume_up()` is called
- **THEN** `sendkey?key=Key.VolumeUp` is requested

### Requirement: Power options discovery
The client SHALL provide `get_power_options()` calling `GET /ZidooMusicControl/v2/getPowerOption` and returning a list of immutable `PowerOption(name, tag)` models built from the `data` array. A missing `data` array SHALL yield an empty list.

#### Scenario: Parse documented sample
- **WHEN** the device returns the documented `data` array with `poweroff`, `reboot`, `timeshutdown`
- **THEN** three `PowerOption` entries are returned with tags `["poweroff", "reboot", "timeshutdown"]`

### Requirement: Execute power action
The client SHALL provide `set_power_option(tag)` calling `GET /ZidooMusicControl/v2/setPowerOption?tag=<tag>`, accepting a `PowerAction` string enum (`POWER_OFF="poweroff"`, `REBOOT="reboot"`, `STANDBY="standby"`, `SCREEN="screen"`, `TIMED_SHUTDOWN="timeshutdown"`) or a raw tag string. Supported tags vary by model (the DMP-A6 offers `screen` but not `standby`), so `get_power_options()` is the authoritative list for a given device. Convenience methods `power_off()`, `reboot()` and `standby()` SHALL call it with the matching tag.

#### Scenario: Model-specific tags
- **WHEN** a DMP-A6 returns power options `poweroff`, `reboot`, `screen`, `timeshutdown`
- **THEN** all four are returned as `PowerOption` entries and `PowerAction.SCREEN` matches the `screen` tag

#### Scenario: Reboot
- **WHEN** `reboot()` is called
- **THEN** `setPowerOption?tag=reboot` is requested and the `{}` response is treated as success

### Requirement: Wake-on-LAN
The library SHALL provide an async `send_magic_packet(mac, *, broadcast="255.255.255.255", port=9517)` function that sends a UDP broadcast datagram of 6 bytes `0xFF` followed by the 6-byte MAC repeated 16 times (102 bytes). It SHALL accept MAC strings separated by `:`, `-`, or nothing (case-insensitive) and SHALL raise `ValueError` for malformed MACs. The client SHALL provide `wake(mac=None)` that uses the given MAC or, if omitted, the `net_mac` from the most recent successful `get_device_info()`, raising `EversoloError` if neither is available.

#### Scenario: Packet layout
- **WHEN** `send_magic_packet("80:0a:80:5d:5e:fe")` is called
- **THEN** a 102-byte datagram starting with `ff ff ff ff ff ff` followed by 16 copies of `80 0a 80 5d 5e fe` is sent to `255.255.255.255:9517`

#### Scenario: Malformed MAC
- **WHEN** `send_magic_packet("not-a-mac")` is called
- **THEN** `ValueError` is raised and no datagram is sent

#### Scenario: Wake using cached MAC
- **WHEN** `get_device_info()` previously returned `net_mac="80:0a:80:5d:5e:fe"` and `wake()` is called without arguments
- **THEN** a magic packet for that MAC is sent

#### Scenario: Wake without known MAC
- **WHEN** `wake()` is called on a fresh client without a MAC argument
- **THEN** `EversoloError` is raised
