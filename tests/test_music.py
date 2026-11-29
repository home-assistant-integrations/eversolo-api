"""Tests for music control endpoints."""

from __future__ import annotations

import pytest

from eversolo_api import EversoloClient, LoopMode, PlaybackState
from eversolo_api.const import (
    PATH_MUSIC_SEEK,
    PATH_MUSIC_STATE,
    PATH_PLAY_MUSIC,
    PATH_PLAY_NEXT,
    PATH_PLAY_OR_PAUSE,
    PATH_PLAY_PREVIOUS,
    PATH_PLAY_QUEUE,
    PATH_SET_LOOP_MODE,
)

from .conftest import FakeDevice, Stub, last_query, last_url, load_fixture, requested_urls


async def test_get_music_state(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_MUSIC_STATE, load_fixture("get_state.json"))
    state = await client.get_music_state()
    assert state.state is PlaybackState.PLAYING
    assert state.volume is not None
    assert state.volume.current == 140


async def test_get_play_queue(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_PLAY_QUEUE, load_fixture("get_play_queue.json"))
    queue = await client.get_play_queue()
    assert queue.total == 23
    assert queue.tracks[0].id == 7


async def test_play_from_queue_defaults(
    client: EversoloClient, stub: Stub, device: FakeDevice
) -> None:
    stub(PATH_PLAY_MUSIC)
    await client.play_from_queue(18)
    assert last_url(device).path == PATH_PLAY_MUSIC
    assert last_query(device) == {
        "type": "0",
        "id": "-1",
        "musicId": "18",
        "musicType": "1",
        "trackIndex": "-1",
        "seekTime": "-1",
        "dsfIndex": "-1",
        "sort": "0",
        "isSkipPlay": "0",
        "playMode": "-1",
        "artistId": "-1",
    }


async def test_play_from_queue_overrides(
    client: EversoloClient, stub: Stub, device: FakeDevice
) -> None:
    stub(PATH_PLAY_MUSIC)
    await client.play_from_queue(7, music_type=2, seek_ms=5000, play_mode=LoopMode.SHUFFLE)
    query = last_query(device)
    assert (query["musicId"], query["musicType"], query["seekTime"], query["playMode"]) == (
        "7",
        "2",
        "5000",
        "2",
    )


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("next_track", PATH_PLAY_NEXT),
        ("previous_track", PATH_PLAY_PREVIOUS),
        ("play_pause", PATH_PLAY_OR_PAUSE),
    ],
)
async def test_transport_commands(
    client: EversoloClient, stub: Stub, device: FakeDevice, method: str, path: str
) -> None:
    stub(path)
    await getattr(client, method)()
    assert last_url(device).path == path
    assert last_query(device) == {}


def test_previous_uses_play_last() -> None:
    assert PATH_PLAY_PREVIOUS == "/ZidooMusicControl/v2/playLast"


async def test_seek_music(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_MUSIC_SEEK)
    await client.seek_music(100)
    assert last_url(device).path == PATH_MUSIC_SEEK
    assert last_query(device) == {"time": "100"}


async def test_seek_music_negative(client: EversoloClient, device: FakeDevice) -> None:
    with pytest.raises(ValueError, match=">= 0"):
        await client.seek_music(-5)
    assert requested_urls(device) == []


async def test_set_loop_mode(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_SET_LOOP_MODE)
    await client.set_loop_mode(LoopMode.SHUFFLE)
    assert last_query(device) == {"loop": "2"}
