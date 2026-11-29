"""Tests for video control endpoints."""

from __future__ import annotations

import pytest

from eversolo_api import EversoloClient
from eversolo_api.const import (
    PATH_CHANGE_STATUS,
    PATH_CHANGE_VIDEO,
    PATH_PLAY_VIDEO,
    PATH_SEND_KEY,
    PATH_SET_SUBTITLE,
    PATH_SUBTITLE_LIST,
    PATH_VIDEO_PLAYLIST,
    PATH_VIDEO_SEEK,
    PATH_VIDEO_STATUS,
)

from .conftest import FakeDevice, Stub, last_query, last_url, load_fixture, requested_urls


async def test_get_video_status(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_VIDEO_STATUS, load_fixture("get_play_status.json"))
    status = await client.get_video_status()
    assert status.video is not None
    assert status.video.format == "H264"


async def test_get_subtitles(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_SUBTITLE_LIST, load_fixture("get_subtitle_list.json"))
    subs = await client.get_subtitles()
    assert subs.current_index == 1
    assert subs.subtitles[1].language == "en"


async def test_set_subtitle(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_SET_SUBTITLE)
    await client.set_subtitle(2)
    assert last_url(device).path == PATH_SET_SUBTITLE
    assert last_query(device) == {"index": "2"}


async def test_get_video_playlist(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_VIDEO_PLAYLIST, load_fixture("get_playlist.json"))
    playlist = await client.get_video_playlist()
    assert playlist.current_index == 2
    assert len(playlist.items) == 3


async def test_play_video(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_PLAY_VIDEO)
    await client.play_video(5)
    assert last_url(device).path == PATH_PLAY_VIDEO
    assert last_query(device) == {"index": "5"}


async def test_seek_video_uses_typo_parameter(
    client: EversoloClient, stub: Stub, device: FakeDevice
) -> None:
    stub(PATH_VIDEO_SEEK)
    await client.seek_video(100000)
    assert last_url(device).path == PATH_VIDEO_SEEK
    assert last_query(device) == {"positon": "100000"}


async def test_seek_video_negative(client: EversoloClient, device: FakeDevice) -> None:
    with pytest.raises(ValueError, match=">= 0"):
        await client.seek_video(-1)
    assert requested_urls(device) == []


@pytest.mark.parametrize(
    ("method", "query"),
    [
        ("next_chapter", {"type": "1", "tag": "1"}),
        ("next_video", {"type": "0", "tag": "1"}),
    ],
)
async def test_navigation(
    client: EversoloClient,
    stub: Stub,
    device: FakeDevice,
    method: str,
    query: dict[str, str],
) -> None:
    stub(PATH_CHANGE_VIDEO)
    await getattr(client, method)()
    assert last_url(device).path == PATH_CHANGE_VIDEO
    assert last_query(device) == query


async def test_change_video_raw(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_CHANGE_VIDEO)
    await client.change_video(1, 0)
    assert last_query(device) == {"type": "1", "tag": "0"}


@pytest.mark.parametrize(
    ("method", "args", "status"),
    [
        ("set_video_status", (0,), "0"),
        ("pause_video", (), "0"),
        ("resume_video", (), "1"),
    ],
)
async def test_change_status(
    client: EversoloClient,
    stub: Stub,
    device: FakeDevice,
    method: str,
    args: tuple[int, ...],
    status: str,
) -> None:
    stub(PATH_CHANGE_STATUS)
    await getattr(client, method)(*args)
    assert last_url(device).path == PATH_CHANGE_STATUS
    assert last_query(device) == {"status": status}


async def test_stop_video_sends_key(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_SEND_KEY)
    await client.stop_video()
    assert last_url(device).path == PATH_SEND_KEY
    assert last_query(device) == {"key": "Key.MediaStop"}


def test_no_previous_navigation_helpers() -> None:
    assert not hasattr(EversoloClient, "previous_chapter")
    assert not hasattr(EversoloClient, "previous_video")


def test_no_audio_track_wrappers() -> None:
    public = [name for name in dir(EversoloClient) if not name.startswith("_")]
    assert not [name for name in public if "audio_track" in name or "audiotrack" in name]
    assert not hasattr(EversoloClient, "get_audio_tracks")
    assert not hasattr(EversoloClient, "set_audio_track")
