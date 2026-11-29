"""Small diagnostic command-line interface for Eversolo devices."""

from __future__ import annotations

import argparse
import asyncio
import dataclasses
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from enum import Enum
from typing import Any

from .client import EversoloClient
from .const import DEFAULT_PORT, DEFAULT_TIMEOUT
from .enums import Key
from .exceptions import EversoloError

type ClientFactory = Callable[..., EversoloClient]

COMMANDS = ("info", "state", "queue", "io", "power-options", "key", "wake")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="eversolo-api", description="Query and control an Eversolo DMP streamer."
    )
    parser.add_argument("host", help="device IP address or hostname")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="HTTP port (default 9529)")
    parser.add_argument(
        "--timeout", type=float, default=DEFAULT_TIMEOUT, help="request timeout (s)"
    )
    parser.add_argument("--raw", action="store_true", help="print the raw device JSON")

    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("info", help="device model, firmware and capabilities")
    sub.add_parser("state", help="music playback state")
    sub.add_parser("queue", help="music play queue")
    sub.add_parser("io", help="audio inputs and outputs")
    sub.add_parser("power-options", help="supported power actions")
    key = sub.add_parser("key", help="send a remote key (e.g. VOLUME_UP or Key.VolumeUp)")
    key.add_argument("key")
    wake = sub.add_parser("wake", help="send a Wake-on-LAN packet")
    wake.add_argument("mac")
    return parser


def parse_key(value: str) -> Key | str:
    """Resolve a key given as enum name (``VOLUME_UP``) or wire value (``Key.VolumeUp``)."""
    try:
        return Key[value.upper()]
    except KeyError:
        pass
    try:
        return Key(value)
    except ValueError:
        return value


def to_jsonable(value: Any, *, raw: bool = False) -> Any:
    """Convert models to JSON-compatible data; ``raw=True`` returns device payloads."""
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        if raw:
            return dict(getattr(value, "raw", {}))
        return {
            f.name: to_jsonable(getattr(value, f.name))
            for f in dataclasses.fields(value)
            if f.name != "raw"
        }
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, list | tuple):
        return [to_jsonable(item, raw=raw) for item in value]
    if isinstance(value, Mapping):
        return {str(k): to_jsonable(v, raw=raw) for k, v in value.items()}
    return value


async def run(args: argparse.Namespace, client_factory: ClientFactory = EversoloClient) -> Any:
    """Execute the parsed command and return the JSON-compatible result."""
    async with client_factory(args.host, args.port, timeout=args.timeout) as client:
        result: Any
        match args.command:
            case "info":
                result = await client.get_device_info()
            case "state":
                result = await client.get_music_state()
            case "queue":
                result = await client.get_play_queue()
            case "io":
                result = await client.get_audio_io()
            case "power-options":
                result = await client.get_power_options()
            case "key":
                await client.send_key(parse_key(args.key))
                result = {"sent": str(parse_key(args.key))}
            case "wake":
                await client.wake(args.mac)
                result = {"woken": args.mac}
            case _:  # pragma: no cover - argparse rejects unknown commands
                raise ValueError(args.command)
    return to_jsonable(result, raw=args.raw)


def main(argv: Sequence[str] | None = None, client_factory: ClientFactory = EversoloClient) -> int:
    args = build_parser().parse_args(argv)
    try:
        output = asyncio.run(run(args, client_factory))
    except (EversoloError, ValueError, OSError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
