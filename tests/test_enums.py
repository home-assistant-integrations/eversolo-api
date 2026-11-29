"""Tests for enumerations."""

from __future__ import annotations

import re
from pathlib import Path

from eversolo_api import Key, LoopMode, PlaybackState, PowerAction

API_DOC = Path(__file__).parents[1] / "docs" / "dev" / "eversolo-api.md"


def _documented_keys() -> set[str]:
    text = API_DOC.read_text(encoding="utf-8")
    section = text.split("**Key names**", 1)[1].split("\n---\n", 1)[0]
    keys = set(re.findall(r"`(Key\.[^`]+)`", section))
    if "Key.Number_0" in keys and "Key.Number_9" in keys:
        keys |= {f"Key.Number_{n}" for n in range(10)}
    return keys


def test_key_enum_covers_documented_table() -> None:
    documented = _documented_keys()
    assert len(documented) > 40
    assert documented == {key.value for key in Key}


def test_key_wire_values() -> None:
    assert Key.MEDIA_STOP.value == "Key.MediaStop"
    assert Key.MEDIA_PLAY_PAUSE.value == "Key.MediaPlay.Pause"
    assert Key.LEFT.value == "Key.Left"
    assert Key.POWER_STANDBY.value == "Key.PowerOn.Standby"
    assert str(Key.VOLUME_UP) == "Key.VolumeUp"


def test_loop_mode_values() -> None:
    assert [m.value for m in LoopMode] == [0, 1, 2, 3]
    assert LoopMode.SHUFFLE.value == 2


def test_playback_state_unknown_fallback() -> None:
    assert PlaybackState(3) is PlaybackState.PLAYING
    assert PlaybackState(4) is PlaybackState.PAUSED
    assert PlaybackState(0) is PlaybackState.UNKNOWN
    assert PlaybackState(99) is PlaybackState.UNKNOWN


def test_power_action_values() -> None:
    assert PowerAction.POWER_OFF.value == "poweroff"
    assert PowerAction.TIMED_SHUTDOWN.value == "timeshutdown"
