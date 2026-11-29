"""Regression tests against payloads captured from a real DMP-A6 (firmware v1.6.40).

Captured with ``curl`` from the device; MAC and IP are anonymized and the play queue
is trimmed to two entries.
"""

from __future__ import annotations

import pytest

from eversolo_api import (
    AudioIOState,
    DeviceInfo,
    EversoloClient,
    EversoloResponseError,
    LoopMode,
    MusicState,
    PlaybackState,
    PlayQueue,
    PowerAction,
)
from eversolo_api.const import PATH_GET_POWER_OPTION, PATH_VIDEO_STATUS

from .conftest import Stub, load_fixture


def test_device_info() -> None:
    info = DeviceInfo.from_dict(load_fixture("dmp_a6_get_model.json"))
    assert info.model == "DMP-A6"
    assert info.firmware == "v1.6.40"
    assert info.net_mac == "80:0a:80:00:00:01"
    assert info.able_remote_boot is False
    assert info.able_remote_shutdown is True
    assert info.has_eq_setting is True
    assert info.has_source_in_setting is False


def test_music_state_from_optical_input() -> None:
    state = MusicState.from_dict(load_fixture("dmp_a6_get_state.json"))
    assert state.state is PlaybackState.PLAYING
    assert state.loop_mode is LoopMode.SEQUENTIAL
    assert state.track is not None
    assert state.track.artist == "Kraftwerk"
    assert state.track.sample_rate_hz == 44100
    assert state.track.bits == 16
    assert state.track.bitrate == "1,42 Mbps"  # localized decimal comma kept verbatim
    assert state.volume is not None
    assert state.volume.current == 200
    assert state.volume.level == 1.0
    assert state.volume.volume_tag == "XLRRCA"
    assert state.volume.is_locked is True
    assert state.output is not None
    assert state.output.sample_rate_hz == 48000
    assert state.output.channels == 2


def test_queue_sample_rate_from_capitalized_field() -> None:
    # v1.6.40 omits "sampleRate" from queue entries; the value is in "SampleRate".
    queue = PlayQueue.from_dict(load_fixture("dmp_a6_get_play_queue.json"))
    assert queue.total == 22
    assert len(queue.tracks) == 2
    first = queue.tracks[0]
    assert "sampleRate" not in first.raw
    assert first.sample_rate_hz == 44100
    assert first.id == first.database_id == 19716
    assert first.title == "Radioactivity"


def test_audio_io() -> None:
    io = AudioIOState.from_dict(load_fixture("dmp_a6_get_input_and_output_list.json"))
    assert [i.tag for i in io.inputs] == ["XMOS", "BT", "USB", "SPDIF", "RCA"]
    assert [o.tag for o in io.outputs] == ["XLR", "RCA", "XLRRCA"]
    assert io.current_input is not None
    assert io.current_input.tag == "SPDIF"
    assert io.current_output is not None
    assert io.current_output.tag == "XLRRCA"
    assert io.output_info is not None
    assert io.output_info.sample_rate == "192000 Hz"


async def test_power_options_include_screen(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_GET_POWER_OPTION, load_fixture("dmp_a6_get_power_option.json"))
    tags = [o.tag for o in await client.get_power_options()]
    assert tags == ["poweroff", "reboot", "screen", "timeshutdown"]
    assert PowerAction.SCREEN.value in tags
    assert PowerAction.STANDBY.value not in tags


async def test_video_endpoint_without_active_player(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_VIDEO_STATUS, load_fixture("dmp_a6_video_not_registered.json"), content_type="")
    with pytest.raises(EversoloResponseError) as exc_info:
        await client.get_video_status()
    err = exc_info.value
    assert err.device_status == 801
    assert err.device_message == "The application element is not registered"
    assert "not registered" in str(err)
