"""Shared test fixtures.

Tests talk to a real local ``aiohttp.web`` server (``FakeDevice``) that serves canned
responses per path and records every request, so the exact wire path and query can
be asserted.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from aiohttp import web
from aiohttp.test_utils import BaseTestServer, TestServer
from yarl import URL

from eversolo_api import EversoloClient

FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
    return data


@dataclass
class _Response:
    body: str
    status: int
    content_type: str
    delay: float


class FakeDevice:
    """Minimal stand-in for an Eversolo device's HTTP API."""

    def __init__(self) -> None:
        self.responses: dict[str, _Response] = {}
        self.requests: list[URL] = []
        self.app = web.Application()
        self.app.router.add_route("GET", "/{tail:.*}", self._handle)

    async def _handle(self, request: web.Request) -> web.Response:
        self.requests.append(request.rel_url)
        response = self.responses.get(request.path)
        if response is None:
            return web.Response(status=404, text="not stubbed")
        if response.delay:
            await asyncio.sleep(response.delay)
        return web.Response(
            text=response.body, status=response.status, content_type=response.content_type
        )


type Stub = Callable[..., None]


@pytest.fixture
async def server() -> AsyncIterator[tuple[FakeDevice, BaseTestServer]]:
    device = FakeDevice()
    async with TestServer(device.app, host="127.0.0.1") as test_server:
        yield device, test_server


@pytest.fixture
def device(server: tuple[FakeDevice, BaseTestServer]) -> FakeDevice:
    return server[0]


@pytest.fixture
async def client(server: tuple[FakeDevice, BaseTestServer]) -> AsyncIterator[EversoloClient]:
    _, test_server = server
    assert test_server.port is not None
    async with EversoloClient("127.0.0.1", port=test_server.port) as eversolo:
        yield eversolo


@pytest.fixture
def stub(device: FakeDevice) -> Stub:
    """Serve ``payload`` (or ``body``) for GET ``path`` with any query."""

    def _stub(
        path: str,
        payload: Any = None,
        *,
        body: str | None = None,
        status: int = 200,
        content_type: str = "application/json",
        delay: float = 0.0,
    ) -> None:
        if body is None:
            body = json.dumps({"status": 200} if payload is None else payload)
        device.responses[path] = _Response(body, status, content_type, delay)

    return _stub


def requested_urls(device: FakeDevice) -> list[URL]:
    return list(device.requests)


def last_url(device: FakeDevice) -> URL:
    assert device.requests, "no request was sent"
    return device.requests[-1]


def last_query(device: FakeDevice) -> dict[str, str]:
    return dict(last_url(device).query)
