"""Async Python client for the Eversolo / Zidoo network control API."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

from .client import EversoloClient
from .const import DEFAULT_PORT, DEFAULT_TIMEOUT
from .enums import Key, LoopMode, PlaybackState, PowerAction
from .exceptions import (
    EversoloConnectionError,
    EversoloError,
    EversoloResponseError,
    EversoloTimeoutError,
)
from .models import (
    AudioInput,
    AudioIOState,
    AudioOutput,
    DeviceInfo,
    IndexedInfo,
    MusicState,
    MusicTrack,
    OutputPortInfo,
    PlaybackOutputInfo,
    PlaylistItem,
    PlayQueue,
    PowerOption,
    QueueTrack,
    Subtitle,
    SubtitleList,
    VideoInfo,
    VideoPlaylist,
    VideoStatus,
    VolumeInfo,
)
from .wol import send_magic_packet

try:
    __version__ = version("eversolo-api")
except PackageNotFoundError:  # pragma: no cover - running from an uninstalled tree
    __version__ = "0.0.0"

__all__ = [
    "DEFAULT_PORT",
    "DEFAULT_TIMEOUT",
    "AudioIOState",
    "AudioInput",
    "AudioOutput",
    "DeviceInfo",
    "EversoloClient",
    "EversoloConnectionError",
    "EversoloError",
    "EversoloResponseError",
    "EversoloTimeoutError",
    "IndexedInfo",
    "Key",
    "LoopMode",
    "MusicState",
    "MusicTrack",
    "OutputPortInfo",
    "PlayQueue",
    "PlaybackOutputInfo",
    "PlaybackState",
    "PlaylistItem",
    "PowerAction",
    "PowerOption",
    "QueueTrack",
    "Subtitle",
    "SubtitleList",
    "VideoInfo",
    "VideoPlaylist",
    "VideoStatus",
    "VolumeInfo",
    "__version__",
    "send_magic_packet",
]
