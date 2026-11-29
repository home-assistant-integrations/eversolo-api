"""Tests for the diagnostic CLI."""

from __future__ import annotations

import json
from types import TracebackType
from typing import Any, Self

import pytest

from eversolo_api import DeviceInfo, EversoloConnectionError, Key, MusicState, PowerOption, cli

from .conftest import load_fixture


class FakeClient:
    """Stand-in for EversoloClient that records calls."""

    instances: list[FakeClient] = []  # noqa: RUF012

    def __init__(self, host: str, port: int, *, timeout: float) -> None:
        self.host, self.port, self.timeout = host, port, timeout
        self.calls: list[tuple[str, Any]] = []
        FakeClient.instances.append(self)

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.calls.append(("close", None))

    async def get_device_info(self) -> DeviceInfo:
        return DeviceInfo.from_dict(load_fixture("get_model.json"))

    async def get_music_state(self) -> MusicState:
        return MusicState.from_dict(load_fixture("get_state.json"))

    async def get_power_options(self) -> list[PowerOption]:
        return [PowerOption(name="Reboot", tag="reboot", raw={"name": "Reboot", "tag": "reboot"})]

    async def send_key(self, key: Key | str) -> None:
        self.calls.append(("send_key", key))

    async def wake(self, mac: str) -> None:
        self.calls.append(("wake", mac))


@pytest.fixture(autouse=True)
def _reset_fake() -> None:
    FakeClient.instances.clear()


async def _run(argv: list[str]) -> Any:
    args = cli.build_parser().parse_args(argv)
    return await cli.run(args, client_factory=FakeClient)  # type: ignore[arg-type]


def test_parser_defaults() -> None:
    args = cli.build_parser().parse_args(["10.0.0.5", "info"])
    assert (args.host, args.port, args.timeout, args.raw, args.command) == (
        "10.0.0.5",
        9529,
        10.0,
        False,
        "info",
    )


def test_parser_requires_command() -> None:
    with pytest.raises(SystemExit):
        cli.build_parser().parse_args(["10.0.0.5"])


async def test_info_command() -> None:
    result = await _run(["10.0.0.5", "--port", "8080", "info"])
    assert result["model"] == "UHD8000"
    assert "raw" not in result
    client = FakeClient.instances[0]
    assert (client.host, client.port) == ("10.0.0.5", 8080)
    assert client.calls == [("close", None)]


async def test_state_command_serializes_nested_enums() -> None:
    result = await _run(["h", "state"])
    assert result["state"] == 3
    assert result["loop_mode"] == 3
    assert result["volume"]["current"] == 140
    json.dumps(result)


async def test_raw_flag_returns_device_payload() -> None:
    result = await _run(["h", "--raw", "info"])
    assert result["nationcode"] == "156"


async def test_power_options_list() -> None:
    assert await _run(["h", "power-options"]) == [{"name": "Reboot", "tag": "reboot"}]


@pytest.mark.parametrize(
    ("value", "expected"),
    [("VOLUME_UP", Key.VOLUME_UP), ("volume_up", Key.VOLUME_UP), ("Key.Mute", Key.MUTE)],
)
def test_parse_key(value: str, expected: Key) -> None:
    assert cli.parse_key(value) is expected


def test_parse_unknown_key_passthrough() -> None:
    assert cli.parse_key("Key.Unlisted") == "Key.Unlisted"


async def test_key_command() -> None:
    result = await _run(["h", "key", "MUTE"])
    assert result == {"sent": "Key.Mute"}
    assert ("send_key", Key.MUTE) in FakeClient.instances[0].calls


async def test_wake_command() -> None:
    result = await _run(["h", "wake", "aa:bb:cc:dd:ee:ff"])
    assert result == {"woken": "aa:bb:cc:dd:ee:ff"}


def test_main_prints_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["h", "info"], client_factory=FakeClient) == 0  # type: ignore[arg-type]
    assert json.loads(capsys.readouterr().out)["model"] == "UHD8000"


def test_main_reports_errors(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    async def failing(*_: Any, **__: Any) -> Any:
        raise EversoloConnectionError("Cannot reach h")

    monkeypatch.setattr(cli, "run", failing)
    assert cli.main(["h", "info"]) == 1
    assert "Cannot reach h" in capsys.readouterr().err
