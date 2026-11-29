"""Tests for client construction, session handling and transport."""

from __future__ import annotations

import socket

import aiohttp
import pytest
from aiohttp.test_utils import BaseTestServer

from eversolo_api import (
    EversoloClient,
    EversoloConnectionError,
    EversoloResponseError,
    EversoloTimeoutError,
)
from eversolo_api.const import PATH_GET_MODEL, PATH_SEND_KEY, PATH_SET_POWER_OPTION

from .conftest import FakeDevice, Stub, last_url

HOST = "192.168.1.50"


def test_default_base_url() -> None:
    assert EversoloClient(HOST).base_url == "http://192.168.1.50:9529"


def test_custom_port() -> None:
    assert EversoloClient(HOST, port=8080).base_url == "http://192.168.1.50:8080"


def test_ipv6_host_is_bracketed() -> None:
    assert EversoloClient("fe80::1").base_url == "http://[fe80::1]:9529"
    assert EversoloClient("[fe80::1]").base_url == "http://[fe80::1]:9529"


async def test_request_targets_base_url_and_path(
    client: EversoloClient, stub: Stub, device: FakeDevice
) -> None:
    stub(PATH_GET_MODEL)
    await client.get_device_info()
    assert last_url(device).path == PATH_GET_MODEL


async def test_injected_session_is_not_closed() -> None:
    async with aiohttp.ClientSession() as session:
        client = EversoloClient(HOST, session=session)
        await client.close()
        assert not session.closed


async def test_injected_session_is_used(
    server: tuple[FakeDevice, BaseTestServer], stub: Stub
) -> None:
    device, test_server = server
    stub(PATH_GET_MODEL)
    async with aiohttp.ClientSession() as session:
        async with EversoloClient("127.0.0.1", test_server.port or 0, session=session) as client:
            await client.get_device_info()
            assert client._get_session() is session
        assert not session.closed
    assert len(device.requests) == 1


async def test_owned_session_is_closed(
    server: tuple[FakeDevice, BaseTestServer], stub: Stub
) -> None:
    _, test_server = server
    stub(PATH_GET_MODEL)
    async with EversoloClient("127.0.0.1", test_server.port or 0) as client:
        await client.get_device_info()
        session = client._get_session()
        assert not session.closed
    assert session.closed


async def test_text_plain_json_body(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_SEND_KEY, body='{"status": 200}', content_type="text/plain")
    await client.send_key("Key.Left")


async def test_empty_object_response(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_SET_POWER_OPTION, body="{}")
    await client.set_power_option("reboot")


async def test_empty_body_response(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_SET_POWER_OPTION, body="", content_type="text/plain")
    await client.set_power_option("reboot")


async def test_connection_refused() -> None:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    async with EversoloClient("127.0.0.1", port=port, timeout=2) as client:
        with pytest.raises(EversoloConnectionError):
            await client.get_device_info()


async def test_timeout(server: tuple[FakeDevice, BaseTestServer], stub: Stub) -> None:
    _, test_server = server
    stub(PATH_GET_MODEL, delay=1.0)
    async with EversoloClient("127.0.0.1", test_server.port or 0, timeout=0.1) as client:
        with pytest.raises(EversoloTimeoutError):
            await client.get_device_info()


async def test_device_failure_status(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_GET_MODEL, {"status": 500})
    with pytest.raises(EversoloResponseError) as exc_info:
        await client.get_device_info()
    assert exc_info.value.device_status == 500
    assert exc_info.value.http_status == 200


async def test_http_error_status(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_GET_MODEL, body="nope", status=404, content_type="text/plain")
    with pytest.raises(EversoloResponseError) as exc_info:
        await client.get_device_info()
    assert exc_info.value.http_status == 404


async def test_invalid_json(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_GET_MODEL, body="<html>error</html>", content_type="text/html")
    with pytest.raises(EversoloResponseError) as exc_info:
        await client.get_device_info()
    assert exc_info.value.body == "<html>error</html>"


async def test_non_object_json(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_GET_MODEL, body="[1, 2]")
    with pytest.raises(EversoloResponseError):
        await client.get_device_info()
