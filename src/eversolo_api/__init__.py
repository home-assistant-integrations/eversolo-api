"""Async Python client for the Eversolo / Zidoo network control API."""

from __future__ import annotations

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
    "send_magic_packet",
]
