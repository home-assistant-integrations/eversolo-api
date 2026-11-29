"""Tests for response model parsing."""

from __future__ import annotations

import dataclasses

import pytest

from eversolo_api import (
    AudioInput,
    AudioIOState,
    AudioOutput,
    DeviceInfo,
    LoopMode,
    MusicState,
    PlaybackState,
    PlayQueue,
    SubtitleList,
    VideoPlaylist,
    VideoStatus,
    VolumeInfo,
)

from .conftest import load_fixture


def test_device_info_sample() -> None:
    info = DeviceInfo.from_dict(load_fixture("get_model.json"))
    assert info.model == "UHD8000"
    assert info.net_mac == "80:0a:80:5d:5e:fe"
    assert info.wifi_mac == "54:f2:9f:e9:d8:d6"
    assert info.firmware == "v1.2.22"
    assert info.android_version == "11"
    assert info.able_remote_reboot is True
    assert info.able_remote_sleep is False
    assert info.has_source_in_setting is True
    assert info.raw["nationcode"] == "156"


def test_device_info_missing_flag_defaults_false() -> None:
    data = load_fixture("get_model.json")
    del data["hasMultroom"]
    del data["firmware"]
    info = DeviceInfo.from_dict(data)
    assert info.has_multiroom is False
    assert info.firmware is None


def test_raw_excluded_from_repr_and_eq() -> None:
    a = DeviceInfo.from_dict({"model": "A6", "x": 1})
    b = DeviceInfo.from_dict({"model": "A6", "x": 2})
    assert a == b
    assert "raw" not in repr(a)


def test_models_are_frozen() -> None:
    info = DeviceInfo.from_dict({"model": "A6"})
    with pytest.raises(dataclasses.FrozenInstanceError):
        info.model = "A8"  # type: ignore[misc]


def test_music_state_sample() -> None:
    state = MusicState.from_dict(load_fixture("get_state.json"))
    assert state.state is PlaybackState.PLAYING
    assert state.is_playing
    assert state.state_code == 3
    assert state.position_ms == 135978
    assert state.duration_ms == 284791
    assert state.loop_mode is LoopMode.SEQUENTIAL
    assert state.output is not None
    assert state.output.decoder == "PCM"
    assert state.output.sample_rate_hz == 192000


def test_music_track_sample() -> None:
    track = MusicState.from_dict(load_fixture("get_state.json")).track
    assert track is not None
    assert track.title == "张震岳-爱我別走"
    assert track.extension == "flac"
    assert track.sample_rate == "192 kHz"
    assert track.sample_rate_hz == 192000
    assert track.bits == 24
    assert track.bitrate == "5.10 Mbps"
    assert track.file_size == "172.99 MB"
    assert track.favorite is False


def test_music_state_unknown_code_and_no_track() -> None:
    state = MusicState.from_dict({"state": 0, "loopModel": 9})
    assert state.state is PlaybackState.UNKNOWN
    assert state.state_code == 0
    assert state.track is None
    assert state.volume is None
    assert state.loop_mode is None


def test_music_state_empty_payload() -> None:
    state = MusicState.from_dict({})
    assert state.state is PlaybackState.UNKNOWN
    assert state.state_code is None


def test_volume_typo_normalized() -> None:
    volume = MusicState.from_dict(load_fixture("get_state.json")).volume
    assert volume is not None
    assert volume.current == 140
    assert volume.min == 0
    assert volume.max == 200
    assert volume.level == 0.7
    assert volume.display == "-30.0 dB"
    assert volume.volume_tag == "XLR"
    assert volume.is_muted is False
    assert volume.is_enabled is True


def test_volume_level_degenerate() -> None:
    assert VolumeInfo.from_dict({"currenttVolume": 5, "minVolume": 5, "maxVolume": 5}).level is None
    assert VolumeInfo.from_dict({}).level is None


def test_non_numeric_sample_rate() -> None:
    track = MusicState.from_dict({"playingMusic": {"sampleRateNumber": "n/a"}}).track
    assert track is not None
    assert track.sample_rate_hz is None


def test_play_queue_sample() -> None:
    queue = PlayQueue.from_dict(load_fixture("get_play_queue.json"))
    assert queue.total == 23
    first = queue.tracks[0]
    assert first.id == 7
    assert first.database_id == 7
    assert first.artist == "Angelica"
    assert first.album_artist == "Angelica"
    assert first.sample_rate_hz == 192000
    assert first.bits == 64
    assert first.duration_ms == 257485
    assert first.active is True


def test_play_queue_missing_array() -> None:
    assert PlayQueue.from_dict({"total": 0}).tracks == ()


def test_video_status_sample() -> None:
    status = VideoStatus.from_dict(load_fixture("get_play_status.json"))
    assert status.video is not None
    assert status.video.format == "H264"
    assert status.video.width == 1920
    assert status.video.height == 1080
    assert status.video.duration_ms == 9024932
    assert status.video.position_ms == 3494
    assert status.video.fps == pytest.approx(23.976, rel=1e-4)
    assert status.subtitle is not None
    assert status.subtitle.index == 1
    assert status.zoom is not None
    assert status.zoom.information == "Fit"
    assert status.is_3d_mvc is False


def test_video_status_without_video() -> None:
    status = VideoStatus.from_dict({"status": 200})
    assert status.video is None
    assert status.subtitle is None


def test_subtitle_list_sample() -> None:
    subs = SubtitleList.from_dict(load_fixture("get_subtitle_list.json"))
    assert subs.current_index == 1
    assert subs.subtitles[1].language == "en"
    assert subs.subtitles[0].is_off is True
    assert subs.subtitles[1].is_off is False
    assert subs.subtitles[2].format == 3


def test_video_playlist_sample() -> None:
    playlist = VideoPlaylist.from_dict(load_fixture("get_playlist.json"))
    assert playlist.current_index == 2
    assert [item.index for item in playlist.items] == [0, 1, 2]


def test_audio_io_sample() -> None:
    state = AudioIOState.from_dict(load_fixture("get_input_and_output_list.json"))
    assert state.inputs[0].tag == "XMOS"
    assert state.inputs[0].original_name == "Internal player"
    assert len(state.outputs) == 7
    assert state.outputs[6].enabled is False
    assert state.output_index == 3
    assert state.output_info is not None
    assert state.output_info.title == "HDMI main port"
    assert state.output_info.is_connected is True
    assert state.current_output is not None
    assert state.current_output.tag == "HDMI"
    assert state.current_input is not None
    assert state.current_input.tag == "XMOS"


def test_current_input_matches_index_field() -> None:
    state = AudioIOState(
        inputs=(AudioInput(tag="USB", index=1), AudioInput(tag="XMOS", index=0)),
        input_index=1,
    )
    assert state.current_input is not None
    assert state.current_input.tag == "USB"


def test_current_input_falls_back_to_position() -> None:
    state = AudioIOState(
        inputs=(AudioInput(tag="XMOS"), AudioInput(tag="USB")),
        input_index=1,
    )
    assert state.current_input is not None
    assert state.current_input.tag == "USB"


@pytest.mark.parametrize("index", [-1, 5, None])
def test_current_selection_out_of_range(index: int | None) -> None:
    state = AudioIOState(
        inputs=(AudioInput(tag="XMOS", index=0),),
        outputs=(AudioOutput(tag="XLR"),),
        input_index=index,
        output_index=index,
    )
    assert state.current_input is None
    assert state.current_output is None


def test_audio_io_missing_arrays() -> None:
    state = AudioIOState.from_dict({"status": 200})
    assert state.inputs == ()
    assert state.outputs == ()
    assert state.output_info is None
