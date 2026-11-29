"""Wake-on-LAN support for Eversolo devices."""

from __future__ import annotations

import asyncio
import re

from .const import WOL_BROADCAST, WOL_PORT

_MAC_RE = re.compile(r"^[0-9a-f]{12}$")


def normalize_mac(mac: str) -> bytes:
    """Return the 6 raw bytes of ``mac``.

    Accepts ``aa:bb:cc:dd:ee:ff``, ``aa-bb-cc-dd-ee-ff`` or ``aabbccddeeff`` (any case).

    Raises:
        ValueError: if ``mac`` is not a valid 48-bit MAC address.
    """
    cleaned = mac.strip().lower().replace(":", "").replace("-", "")
    if not _MAC_RE.match(cleaned):
        raise ValueError(f"Invalid MAC address: {mac!r}")
    return bytes.fromhex(cleaned)


def build_magic_packet(mac: str) -> bytes:
    """Build a Wake-on-LAN magic packet: 6x ``0xFF`` followed by the MAC 16 times."""
    return b"\xff" * 6 + normalize_mac(mac) * 16


async def send_magic_packet(
    mac: str,
    *,
    broadcast: str = WOL_BROADCAST,
    port: int = WOL_PORT,
) -> None:
    """Send a Wake-on-LAN magic packet for ``mac`` via UDP broadcast.

    Eversolo/Zidoo devices listen on UDP port 9517. Use ``broadcast`` to target a
    subnet broadcast address (e.g. ``192.168.1.255``) where the global broadcast
    address is not routed.

    Raises:
        ValueError: if ``mac`` is malformed (nothing is sent).
        OSError: if the datagram cannot be sent.
    """
    packet = build_magic_packet(mac)
    loop = asyncio.get_running_loop()
    transport, _ = await loop.create_datagram_endpoint(
        asyncio.DatagramProtocol,
        remote_addr=(broadcast, port),
        allow_broadcast=True,
    )
    try:
        transport.sendto(packet)
    finally:
        transport.close()
