"""Async client for the Eversolo / Zidoo network control API."""

from __future__ import annotations

import json
import logging
from collections.abc import Mapping
from types import TracebackType
from typing import Any, Self

import aiohttp

from . import const
from .enums import Key, LoopMode, PowerAction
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
    MusicState,
    PlayQueue,
    PowerOption,
    SubtitleList,
    VideoPlaylist,
    VideoStatus,
)
from .wol import send_magic_packet

_LOGGER = logging.getLogger(__name__)

type _Params = Mapping[str, str | int]


class EversoloClient:
    """Async client for an Eversolo DMP streamer.

    Example::

        async with EversoloClient("192.168.1.50") as client:
            info = await client.get_device_info()
            state = await client.get_music_state()

    Pass ``session`` to share an existing :class:`aiohttp.ClientSession` (e.g. Home
    Assistant's); the client never closes a session it did not create.
    """

    def __init__(
        self,
        host: str,
        port: int = const.DEFAULT_PORT,
        *,
        session: aiohttp.ClientSession | None = None,
        timeout: float = const.DEFAULT_TIMEOUT,
    ) -> None:
        self._host = host
        self._port = port
        self._timeout = aiohttp.ClientTimeout(total=timeout)
        self._session = session
        self._owns_session = session is None
        self._mac: str | None = None
        url_host = f"[{host}]" if ":" in host and not host.startswith("[") else host
        self._base_url = f"http://{url_host}:{port}"

    # ------------------------------------------------------------------ lifecycle

    @property
    def host(self) -> str:
        return self._host

    @property
    def port(self) -> int:
        return self._port

    @property
    def base_url(self) -> str:
        return self._base_url

    async def close(self) -> None:
        """Close the HTTP session if this client created it."""
        if self._owns_session and self._session is not None:
            await self._session.close()
            self._session = None

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.close()

    def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or (self._owns_session and self._session.closed):
            self._session = aiohttp.ClientSession()
            self._owns_session = True
        return self._session

    # ------------------------------------------------------------------ transport

    async def _request(self, path: str, params: _Params | None = None) -> dict[str, Any]:
        """Send ``GET path`` and return the decoded JSON object.

        The body is decoded as JSON regardless of ``Content-Type`` because the device
        answers some endpoints with ``text/plain``.
        """
        url = f"{self._base_url}{path}"
        query = {key: str(value) for key, value in (params or {}).items()}
        _LOGGER.debug("GET %s %s", url, query)
        try:
            async with self._get_session().get(
                url, params=query, timeout=self._timeout
            ) as response:
                text = await response.text()
                http_status = response.status
        except TimeoutError as err:
            raise EversoloTimeoutError(f"Timeout talking to {self._base_url}") from err
        except aiohttp.ClientError as err:
            raise EversoloConnectionError(f"Cannot reach {self._base_url}: {err}") from err

        _LOGGER.debug("Response %s %s: %s", http_status, path, text)
        if not 200 <= http_status < 300:
            raise EversoloResponseError(
                f"HTTP {http_status} for {path}", http_status=http_status, body=text
            )
        if not text.strip():
            return {}
        try:
            data = json.loads(text)
        except ValueError as err:
            raise EversoloResponseError(
                f"Invalid JSON from {path}", http_status=http_status, body=text
            ) from err
        if not isinstance(data, dict):
            raise EversoloResponseError(
                f"Unexpected JSON payload from {path}", http_status=http_status, body=text
            )
        if "status" in data and data["status"] != 200:
            device_status = data["status"] if isinstance(data["status"], int) else None
            device_message = data.get("msg") if isinstance(data.get("msg"), str) else None
            detail = f": {device_message}" if device_message else ""
            # e.g. 801 "The application element is not registered" when the video
            # player is not active.
            raise EversoloResponseError(
                f"Device returned status {data['status']} for {path}{detail}",
                http_status=http_status,
                device_status=device_status,
                device_message=device_message,
                body=text,
            )
        return data

    # ------------------------------------------------------------------ device info

    async def get_device_info(self) -> DeviceInfo:
        """Return device identity and capability flags (``getModel``)."""
        info = DeviceInfo.from_dict(await self._request(const.PATH_GET_MODEL))
        if info.net_mac:
            self._mac = info.net_mac
        return info

    # ------------------------------------------------------------------ keys / power

    async def send_key(self, key: Key | str) -> None:
        """Send a remote-control key (``sendkey``)."""
        await self._request(const.PATH_SEND_KEY, {"key": str(key)})

    async def volume_up(self) -> None:
        await self.send_key(Key.VOLUME_UP)

    async def volume_down(self) -> None:
        await self.send_key(Key.VOLUME_DOWN)

    async def toggle_mute(self) -> None:
        await self.send_key(Key.MUTE)

    async def get_power_options(self) -> list[PowerOption]:
        """Return the power actions the device supports (``getPowerOption``)."""
        data = await self._request(const.PATH_GET_POWER_OPTION)
        items = data.get("data")
        if not isinstance(items, list):
            return []
        return [PowerOption.from_dict(item) for item in items if isinstance(item, Mapping)]

    async def set_power_option(self, tag: PowerAction | str) -> None:
        """Run a power action by tag (``setPowerOption``)."""
        await self._request(const.PATH_SET_POWER_OPTION, {"tag": str(tag)})

    async def power_off(self) -> None:
        await self.set_power_option(PowerAction.POWER_OFF)

    async def reboot(self) -> None:
        await self.set_power_option(PowerAction.REBOOT)

    async def standby(self) -> None:
        """Send the ``standby`` tag. Not offered by every model (the DMP-A6 lacks it);
        check :meth:`get_power_options` first."""
        await self.set_power_option(PowerAction.STANDBY)

    async def wake(
        self,
        mac: str | None = None,
        *,
        broadcast: str = const.WOL_BROADCAST,
        port: int = const.WOL_PORT,
    ) -> None:
        """Wake the device via Wake-on-LAN.

        Uses ``mac`` or, if omitted, ``net_mac`` from the last :meth:`get_device_info`.
        """
        target = mac or self._mac
        if target is None:
            raise EversoloError("No MAC address known; pass mac= or call get_device_info() first")
        await send_magic_packet(target, broadcast=broadcast, port=port)

    # ------------------------------------------------------------------ music

    async def get_music_state(self) -> MusicState:
        """Return music playback state, track, volume and output info (``getState``)."""
        return MusicState.from_dict(await self._request(const.PATH_MUSIC_STATE))

    async def get_play_queue(self) -> PlayQueue:
        """Return the current music play queue (``getPlayQueue``)."""
        return PlayQueue.from_dict(await self._request(const.PATH_PLAY_QUEUE))

    async def play_from_queue(
        self,
        music_id: int,
        *,
        music_type: int = 1,
        seek_ms: int = -1,
        play_mode: int = -1,
    ) -> None:
        """Play a track from the play queue by its ``id`` (``playMusic``)."""
        await self._request(
            const.PATH_PLAY_MUSIC,
            {
                "type": 0,
                "id": -1,
                "musicId": music_id,
                "musicType": music_type,
                "trackIndex": -1,
                "seekTime": seek_ms,
                "dsfIndex": -1,
                "sort": 0,
                "isSkipPlay": 0,
                "playMode": play_mode,
                "artistId": -1,
            },
        )

    async def next_track(self) -> None:
        await self._request(const.PATH_PLAY_NEXT)

    async def previous_track(self) -> None:
        await self._request(const.PATH_PLAY_PREVIOUS)

    async def play_pause(self) -> None:
        """Toggle music play/pause (``playOrPause``)."""
        await self._request(const.PATH_PLAY_OR_PAUSE)

    async def seek_music(self, position_ms: int) -> None:
        """Seek within the current track to ``position_ms`` (``seekTo?time=``)."""
        if position_ms < 0:
            raise ValueError("position_ms must be >= 0")
        await self._request(const.PATH_MUSIC_SEEK, {"time": position_ms})

    async def set_loop_mode(self, mode: LoopMode | int) -> None:
        await self._request(const.PATH_SET_LOOP_MODE, {"loop": int(mode)})

    # ------------------------------------------------------------------ video

    async def get_video_status(self) -> VideoStatus:
        return VideoStatus.from_dict(await self._request(const.PATH_VIDEO_STATUS))

    async def get_subtitles(self) -> SubtitleList:
        return SubtitleList.from_dict(await self._request(const.PATH_SUBTITLE_LIST))

    async def set_subtitle(self, index: int) -> None:
        await self._request(const.PATH_SET_SUBTITLE, {"index": index})

    async def get_video_playlist(self) -> VideoPlaylist:
        return VideoPlaylist.from_dict(await self._request(const.PATH_VIDEO_PLAYLIST))

    async def play_video(self, index: int) -> None:
        """Play the video playlist entry at ``index`` (``playVideo``)."""
        await self._request(const.PATH_PLAY_VIDEO, {"index": index})

    async def seek_video(self, position_ms: int) -> None:
        """Seek the current video to ``position_ms``."""
        if position_ms < 0:
            raise ValueError("position_ms must be >= 0")
        # The device expects the misspelled parameter name "positon".
        await self._request(const.PATH_VIDEO_SEEK, {"positon": position_ms})

    async def change_video(self, type_: int, tag: int) -> None:
        """Low-level ``changevideo`` call (``type``: 0 = video, 1 = chapter; ``tag`` 1 = next)."""
        await self._request(const.PATH_CHANGE_VIDEO, {"type": type_, "tag": tag})

    async def next_chapter(self) -> None:
        await self.change_video(const.CHANGE_VIDEO_TYPE_CHAPTER, const.CHANGE_VIDEO_TAG_NEXT)

    async def next_video(self) -> None:
        await self.change_video(const.CHANGE_VIDEO_TYPE_VIDEO, const.CHANGE_VIDEO_TAG_NEXT)

    async def set_video_status(self, status: int) -> None:
        """Low-level ``changeStatus`` call."""
        await self._request(const.PATH_CHANGE_STATUS, {"status": status})

    async def pause_video(self) -> None:
        """Pause video playback (``changeStatus?status=0``; value assumed, not documented)."""
        await self.set_video_status(const.VIDEO_STATUS_PAUSE)

    async def resume_video(self) -> None:
        """Resume video playback (``changeStatus?status=1``; value assumed, not documented)."""
        await self.set_video_status(const.VIDEO_STATUS_PLAY)

    async def stop_video(self) -> None:
        """Stop playback (sent as ``Key.MediaStop``)."""
        await self.send_key(Key.MEDIA_STOP)

    # ------------------------------------------------------------------ audio routing

    async def get_audio_io(self) -> AudioIOState:
        """Return audio inputs/outputs and the current selection."""
        return AudioIOState.from_dict(await self._request(const.PATH_IO_LIST))

    async def set_input(self, source: str | AudioInput) -> AudioIOState:
        """Select the input source by tag (``setInputList``)."""
        data = await self._request(const.PATH_SET_INPUT, {"tag": _tag(source)})
        return AudioIOState.from_dict(data)

    async def set_output(self, port: str | AudioOutput) -> AudioIOState:
        """Select the output port by tag (``setOutInputList``)."""
        data = await self._request(const.PATH_SET_OUTPUT, {"tag": _tag(port)})
        return AudioIOState.from_dict(data)


def _tag(value: str | AudioInput | AudioOutput) -> str:
    if isinstance(value, str):
        return value
    if value.tag is None:
        raise ValueError(f"{type(value).__name__} has no tag")
    return value.tag
