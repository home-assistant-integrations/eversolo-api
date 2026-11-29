"""Typed response models for the Eversolo / Zidoo network control API.

All models are immutable and built leniently: missing or mistyped fields become
``None`` (or ``False`` for flags) instead of raising, because payloads differ
between firmware versions. The undecoded payload is always available as ``raw``.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Self

from .enums import LoopMode, PlaybackState

type JsonDict = Mapping[str, Any]

_EMPTY: JsonDict = {}


# --------------------------------------------------------------------------- helpers


def _int(value: Any) -> int | None:
    """Coerce ``value`` to ``int``; accepts ints, integral floats and numeric strings."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value) if value.is_integer() else None
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            return None
    return None


def _float(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip())
        except ValueError:
            return None
    return None


def _str(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    if isinstance(value, int | float) and not isinstance(value, bool):
        return str(value)
    return None


def _bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value != 0
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in ("true", "1", "yes"):
            return True
        if lowered in ("false", "0", "no"):
            return False
    return default


def _first_int(data: JsonDict, *keys: str) -> int | None:
    """First of ``keys`` whose value coerces to ``int`` (firmware versions differ)."""
    for key in keys:
        value = _int(data.get(key))
        if value is not None:
            return value
    return None


def _map(data: JsonDict, key: str) -> JsonDict | None:
    value = data.get(key)
    return value if isinstance(value, Mapping) else None


def _maps(data: JsonDict, key: str) -> list[JsonDict]:
    value = data.get(key)
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, Mapping)]


# --------------------------------------------------------------------------- device


@dataclass(frozen=True, slots=True, kw_only=True)
class DeviceInfo:
    """Device identity and capability flags (``getModel``)."""

    model: str | None = None
    display_model: str | None = None
    device_name: str | None = None
    ip: str | None = None
    net_mac: str | None = None
    wifi_mac: str | None = None
    firmware: str | None = None
    android_version: str | None = None
    language: str | None = None
    able_remote_boot: bool = False
    able_remote_shutdown: bool = False
    able_remote_reboot: bool = False
    able_remote_sleep: bool = False
    able_music_service: bool = False
    has_dsp_setting: bool = False
    has_eq_setting: bool = False
    has_multiroom: bool = False
    has_source_in_setting: bool = False
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            model=_str(data.get("model")),
            display_model=_str(data.get("disModel")),
            device_name=_str(data.get("deviceName")),
            ip=_str(data.get("ip")),
            net_mac=_str(data.get("net_mac")),
            wifi_mac=_str(data.get("wif_mac")),
            firmware=_str(data.get("firmware")),
            android_version=_str(data.get("androidversion")),
            language=_str(data.get("language")),
            able_remote_boot=_bool(data.get("ableRemoteBoot")),
            able_remote_shutdown=_bool(data.get("ableRemoteShutdown")),
            able_remote_reboot=_bool(data.get("ableRemoteReboot")),
            able_remote_sleep=_bool(data.get("ableRemoteSleep")),
            able_music_service=_bool(data.get("ableMusicService")),
            has_dsp_setting=_bool(data.get("hasDspSetting")),
            has_eq_setting=_bool(data.get("hasEqSetting")),
            has_multiroom=_bool(data.get("hasMultroom")),
            has_source_in_setting=_bool(data.get("hasSouceInSetting")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class PowerOption:
    """A power action supported by the device (``getPowerOption``)."""

    name: str | None = None
    tag: str | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(name=_str(data.get("name")), tag=_str(data.get("tag")), raw=data)


# --------------------------------------------------------------------------- music


@dataclass(frozen=True, slots=True, kw_only=True)
class MusicTrack:
    """The currently playing track (``getState`` → ``playingMusic``)."""

    id: int | None = None
    title: str | None = None
    album: str | None = None
    artist: str | None = None
    extension: str | None = None
    channels: int | None = None
    sample_rate: str | None = None
    sample_rate_hz: int | None = None
    bitrate: str | None = None
    bits: int | None = None
    file_size: str | None = None
    favorite: bool = False
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            id=_int(data.get("id")),
            title=_str(data.get("title")),
            album=_str(data.get("album")),
            artist=_str(data.get("artist")),
            extension=_str(data.get("extension")),
            channels=_int(data.get("channels")),
            sample_rate=_str(data.get("sampleRate")),
            sample_rate_hz=_int(data.get("sampleRateNumber")),
            bitrate=_str(data.get("bitrate")),
            bits=_int(data.get("bits")),
            file_size=_str(data.get("fileSize")),
            favorite=_bool(data.get("favor")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class VolumeInfo:
    """Volume information (``getState`` → ``volumeData``)."""

    current: int | None = None
    min: int | None = None
    max: int | None = None
    is_muted: bool = False
    display: str | None = None
    volume_tag: str | None = None
    is_locked: bool = False
    is_enabled: bool = False
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @property
    def level(self) -> float | None:
        """Volume as a fraction in ``[0, 1]``, or ``None`` if it cannot be computed."""
        if self.current is None or self.min is None or self.max is None:
            return None
        if self.max == self.min:
            return None
        level = (self.current - self.min) / (self.max - self.min)
        return min(1.0, max(0.0, level))

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            current=_int(data.get("currenttVolume")),  # sic: device typo
            min=_int(data.get("minVolume")),
            max=_int(data.get("maxVolume")),
            is_muted=_bool(data.get("isMute")),
            display=_str(data.get("display")),
            volume_tag=_str(data.get("volumeTag")),
            is_locked=_bool(data.get("isLock")),
            is_enabled=_bool(data.get("isVolumeEnable")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class PlaybackOutputInfo:
    """Output stream format (``everSoloPlayInfo.everSoloPlayOutputInfo``)."""

    bits: int | None = None
    channels: int | None = None
    decoder: str | None = None
    mqa_type: int | None = None
    sample_rate_hz: int | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            bits=_int(data.get("outPutBits")),
            channels=_int(data.get("outPutChannels")),
            decoder=_str(data.get("outPutDecodec")),
            mqa_type=_int(data.get("outPutMqaType")),
            sample_rate_hz=_int(data.get("outPutSampleRate")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class MusicState:
    """Music playback state (``getState``)."""

    state: PlaybackState = PlaybackState.UNKNOWN
    state_code: int | None = None
    position_ms: int | None = None
    duration_ms: int | None = None
    loop_mode: LoopMode | None = None
    track: MusicTrack | None = None
    volume: VolumeInfo | None = None
    output: PlaybackOutputInfo | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @property
    def is_playing(self) -> bool:
        return self.state is PlaybackState.PLAYING

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        state_code = _int(data.get("state"))
        loop_code = _int(data.get("loopModel"))
        track = _map(data, "playingMusic")
        volume = _map(data, "volumeData")
        play_info = _map(data, "everSoloPlayInfo") or _EMPTY
        output = _map(play_info, "everSoloPlayOutputInfo")
        return cls(
            state=PlaybackState(state_code) if state_code is not None else PlaybackState.UNKNOWN,
            state_code=state_code,
            position_ms=_int(data.get("position")),
            duration_ms=_int(data.get("duration")),
            loop_mode=_loop_mode(loop_code),
            track=MusicTrack.from_dict(track) if track is not None else None,
            volume=VolumeInfo.from_dict(volume) if volume is not None else None,
            output=PlaybackOutputInfo.from_dict(output) if output is not None else None,
            raw=data,
        )


def _loop_mode(code: int | None) -> LoopMode | None:
    if code is None:
        return None
    try:
        return LoopMode(code)
    except ValueError:
        return None


@dataclass(frozen=True, slots=True, kw_only=True)
class QueueTrack:
    """A track in the music play queue (``getPlayQueue`` → ``array[]``)."""

    id: int | None = None
    database_id: int | None = None
    title: str | None = None
    artist: str | None = None
    album: str | None = None
    album_artist: str | None = None
    duration_ms: int | None = None
    extension: str | None = None
    sample_rate_hz: int | None = None
    bits: int | None = None
    uri: str | None = None
    active: bool = False
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            id=_int(data.get("id")),
            database_id=_int(data.get("databaseId")),
            title=_str(data.get("title")),
            artist=_str(data.get("artist")),
            album=_str(data.get("album")),
            album_artist=_str(data.get("albumArtist")),
            duration_ms=_int(data.get("duration")),
            extension=_str(data.get("extension")),
            sample_rate_hz=_first_int(data, "sampleRate", "SampleRate", "sampleRateNumber"),
            bits=_int(data.get("bits")),
            uri=_str(data.get("uri")),
            active=_bool(data.get("active")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class PlayQueue:
    """The current music play queue (``getPlayQueue``)."""

    total: int | None = None
    tracks: tuple[QueueTrack, ...] = ()
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            total=_int(data.get("total")),
            tracks=tuple(QueueTrack.from_dict(item) for item in _maps(data, "array")),
            raw=data,
        )


# --------------------------------------------------------------------------- video


@dataclass(frozen=True, slots=True, kw_only=True)
class IndexedInfo:
    """An ``{index, information}`` pair used in ``getPlayStatus``."""

    index: int | None = None
    information: str | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            index=_int(data.get("index")), information=_str(data.get("information")), raw=data
        )


def _indexed(data: JsonDict, key: str) -> IndexedInfo | None:
    value = _map(data, key)
    return IndexedInfo.from_dict(value) if value is not None else None


@dataclass(frozen=True, slots=True, kw_only=True)
class VideoInfo:
    """The currently playing video (``getPlayStatus`` → ``video``)."""

    status: int | None = None
    title: str | None = None
    path: str | None = None
    position_ms: int | None = None
    duration_ms: int | None = None
    width: int | None = None
    height: int | None = None
    fps: float | None = None
    format: str | None = None
    output: str | None = None
    subtitle_info: str | None = None
    audio_info: str | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            status=_int(data.get("status")),
            title=_str(data.get("title")),
            path=_str(data.get("path")),
            position_ms=_int(data.get("currentPosition")),
            duration_ms=_int(data.get("duration")),
            width=_int(data.get("width")),
            height=_int(data.get("height")),
            fps=_float(data.get("fps")),
            format=_str(data.get("formt")),  # sic: device typo
            output=_str(data.get("output")),
            subtitle_info=_str(data.get("subtitleInfo")),
            audio_info=_str(data.get("audioInfo")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class VideoStatus:
    """Video playback status (``getPlayStatus``)."""

    video: VideoInfo | None = None
    subtitle: IndexedInfo | None = None
    audio: IndexedInfo | None = None
    play_mode: IndexedInfo | None = None
    zoom: IndexedInfo | None = None
    is_3d_mvc: bool = False
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        video = _map(data, "video")
        three_d = _map(data, "3D") or _EMPTY
        return cls(
            video=VideoInfo.from_dict(video) if video is not None else None,
            subtitle=_indexed(data, "subtitle"),
            audio=_indexed(data, "audio"),
            play_mode=_indexed(data, "playMode"),
            zoom=_indexed(data, "zoom"),
            is_3d_mvc=_bool(three_d.get("isMvc3D")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class Subtitle:
    """A subtitle track (``getSubtitleList`` → ``subtitles[]``)."""

    index: int | None = None
    title: str | None = None
    language: str | None = None
    format: int | None = None
    is_external: bool = False
    is_off: bool = False
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            index=_int(data.get("index")),
            title=_str(data.get("title")),
            language=_str(data.get("laungaue")),  # sic: device typo
            format=_int(data.get("subtitleFormat")),
            is_external=_bool(data.get("isExternal")),
            is_off=_bool(data.get("isClose")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class SubtitleList:
    """Available subtitles and the active one (``getSubtitleList``)."""

    current_index: int | None = None
    subtitles: tuple[Subtitle, ...] = ()
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            current_index=_int(data.get("currentIndex")),
            subtitles=tuple(Subtitle.from_dict(item) for item in _maps(data, "subtitles")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class PlaylistItem:
    """A video playlist entry (``getPlaylist`` → ``playlist[]``)."""

    index: int | None = None
    title: str | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(index=_int(data.get("index")), title=_str(data.get("title")), raw=data)


@dataclass(frozen=True, slots=True, kw_only=True)
class VideoPlaylist:
    """The video playlist (``getPlaylist``)."""

    current_index: int | None = None
    items: tuple[PlaylistItem, ...] = ()
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            current_index=_int(data.get("currentIndex")),
            items=tuple(PlaylistItem.from_dict(item) for item in _maps(data, "playlist")),
            raw=data,
        )


# --------------------------------------------------------------------------- audio routing


@dataclass(frozen=True, slots=True, kw_only=True)
class AudioInput:
    """An audio input source (``inputData[]``)."""

    name: str | None = None
    original_name: str | None = None
    tag: str | None = None
    index: int | None = None
    editable: bool = False
    icon: str | None = None
    selected_icon: str | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            name=_str(data.get("name")),
            original_name=_str(data.get("historyName")),
            tag=_str(data.get("tag")),
            index=_int(data.get("index")),
            editable=_bool(data.get("isEdit")),
            icon=_str(data.get("icon")),
            selected_icon=_str(data.get("selecticon")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class AudioOutput:
    """An audio output port (``outputData[]``)."""

    name: str | None = None
    tag: str | None = None
    enabled: bool = False
    icon: str | None = None
    selected_icon: str | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            name=_str(data.get("name")),
            tag=_str(data.get("tag")),
            enabled=_bool(data.get("enable")),
            icon=_str(data.get("icon")),
            selected_icon=_str(data.get("selecticon")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class OutputPortInfo:
    """Capabilities of the active output port (``outputInfo``)."""

    title: str | None = None
    format: str | None = None
    sample_rate: str | None = None
    is_connected: bool = False
    option: int | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        return cls(
            title=_str(data.get("title")),
            format=_str(data.get("format")),
            sample_rate=_str(data.get("sampleRate")),
            is_connected=_bool(data.get("isConnect")),
            option=_int(data.get("option")),
            raw=data,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class AudioIOState:
    """Audio inputs/outputs and the current selection (``getInputAndOutputList``)."""

    inputs: tuple[AudioInput, ...] = ()
    outputs: tuple[AudioOutput, ...] = ()
    input_index: int | None = None
    output_index: int | None = None
    output_info: OutputPortInfo | None = None
    raw: JsonDict = field(default_factory=dict, repr=False, compare=False)

    @property
    def current_input(self) -> AudioInput | None:
        """Active input: matched by its ``index`` field, else by list position."""
        if self.input_index is None or self.input_index < 0:
            return None
        for item in self.inputs:
            if item.index == self.input_index:
                return item
        if self.input_index < len(self.inputs):
            return self.inputs[self.input_index]
        return None

    @property
    def current_output(self) -> AudioOutput | None:
        """Active output, by list position (outputs carry no ``index`` field)."""
        if self.output_index is None or not 0 <= self.output_index < len(self.outputs):
            return None
        return self.outputs[self.output_index]

    @classmethod
    def from_dict(cls, data: JsonDict) -> Self:
        output_info = _map(data, "outputInfo")
        return cls(
            inputs=tuple(AudioInput.from_dict(item) for item in _maps(data, "inputData")),
            outputs=tuple(AudioOutput.from_dict(item) for item in _maps(data, "outputData")),
            input_index=_int(data.get("inputIndex")),
            output_index=_int(data.get("outputIndex")),
            output_info=OutputPortInfo.from_dict(output_info) if output_info is not None else None,
            raw=data,
        )
