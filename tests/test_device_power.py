"""Tests for device info, remote keys, power control and Wake-on-LAN."""

from __future__ import annotations

import socket
from unittest.mock import AsyncMock

import pytest

from eversolo_api import EversoloClient, EversoloError, Key, PowerAction, send_magic_packet
from eversolo_api import client as client_module
from eversolo_api.const import (
    PATH_GET_MODEL,
    PATH_GET_POWER_OPTION,
    PATH_SEND_KEY,
    PATH_SET_POWER_OPTION,
)
from eversolo_api.wol import build_magic_packet

from .conftest import FakeDevice, Stub, last_query, last_url, load_fixture

MAC = "80:0a:80:5d:5e:fe"


async def test_get_device_info(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_GET_MODEL, load_fixture("get_model.json"))
    info = await client.get_device_info()
    assert info.model == "UHD8000"
    assert last_url(device).path == PATH_GET_MODEL


async def test_send_enum_key(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_SEND_KEY, content_type="text/plain")
    await client.send_key(Key.VOLUME_DOWN)
    assert last_url(device).path == PATH_SEND_KEY
    assert last_query(device) == {"key": "Key.VolumeDown"}


async def test_send_raw_key(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_SEND_KEY)
    await client.send_key("Key.Custom")
    assert last_query(device) == {"key": "Key.Custom"}


@pytest.mark.parametrize(
    ("method", "key"),
    [("volume_up", "Key.VolumeUp"), ("volume_down", "Key.VolumeDown"), ("toggle_mute", "Key.Mute")],
)
async def test_volume_helpers(
    client: EversoloClient, stub: Stub, device: FakeDevice, method: str, key: str
) -> None:
    stub(PATH_SEND_KEY)
    await getattr(client, method)()
    assert last_query(device) == {"key": key}


def test_no_absolute_volume_method() -> None:
    assert not hasattr(EversoloClient, "set_volume")


async def test_get_power_options(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_GET_POWER_OPTION, load_fixture("get_power_option.json"))
    options = await client.get_power_options()
    assert [o.tag for o in options] == ["poweroff", "reboot", "timeshutdown"]
    assert options[0].name == "Power off"


async def test_get_power_options_missing_data(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_GET_POWER_OPTION, {"status": 200})
    assert await client.get_power_options() == []


@pytest.mark.parametrize(
    ("method", "tag"),
    [("power_off", "poweroff"), ("reboot", "reboot"), ("standby", "standby")],
)
async def test_power_helpers(
    client: EversoloClient, stub: Stub, device: FakeDevice, method: str, tag: str
) -> None:
    stub(PATH_SET_POWER_OPTION, body="{}")
    await getattr(client, method)()
    assert last_url(device).path == PATH_SET_POWER_OPTION
    assert last_query(device) == {"tag": tag}


async def test_set_power_option_enum_and_raw(
    client: EversoloClient, stub: Stub, device: FakeDevice
) -> None:
    stub(PATH_SET_POWER_OPTION, body="{}")
    await client.set_power_option(PowerAction.TIMED_SHUTDOWN)
    assert last_query(device) == {"tag": "timeshutdown"}
    await client.set_power_option("custom")
    assert last_query(device) == {"tag": "custom"}


# --------------------------------------------------------------------------- Wake-on-LAN


def test_magic_packet_layout() -> None:
    packet = build_magic_packet(MAC)
    assert len(packet) == 102
    assert packet[:6] == b"\xff" * 6
    assert packet[6:] == bytes.fromhex("800a805d5efe") * 16


@pytest.mark.parametrize("mac", ["80-0A-80-5D-5E-FE", "800a805d5efe", " 80:0A:80:5d:5e:FE "])
def test_mac_formats_accepted(mac: str) -> None:
    assert build_magic_packet(mac) == build_magic_packet(MAC)


@pytest.mark.parametrize("mac", ["not-a-mac", "80:0a:80:5d:5e", "80:0a:80:5d:5e:fe:00", ""])
async def test_malformed_mac(mac: str) -> None:
    with pytest.raises(ValueError, match="Invalid MAC"):
        await send_magic_packet(mac)


async def test_send_magic_packet_over_udp() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(2)
        port = receiver.getsockname()[1]
        await send_magic_packet(MAC, broadcast="127.0.0.1", port=port)
        data, _ = receiver.recvfrom(1024)
    assert data == b"\xff" * 6 + bytes.fromhex("800a805d5efe") * 16


async def test_wake_uses_cached_mac(
    client: EversoloClient, stub: Stub, monkeypatch: pytest.MonkeyPatch
) -> None:
    sender = AsyncMock()
    monkeypatch.setattr(client_module, "send_magic_packet", sender)
    stub(PATH_GET_MODEL, load_fixture("get_model.json"))
    await client.get_device_info()
    await client.wake()
    sender.assert_awaited_once_with(MAC, broadcast="255.255.255.255", port=9517)


async def test_wake_with_explicit_mac(
    client: EversoloClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    sender = AsyncMock()
    monkeypatch.setattr(client_module, "send_magic_packet", sender)
    await client.wake("aa:bb:cc:dd:ee:ff", broadcast="192.168.1.255")
    sender.assert_awaited_once_with("aa:bb:cc:dd:ee:ff", broadcast="192.168.1.255", port=9517)


async def test_wake_without_known_mac(client: EversoloClient) -> None:
    with pytest.raises(EversoloError, match="No MAC"):
        await client.wake()
