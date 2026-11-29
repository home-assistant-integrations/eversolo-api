"""Enumerations for the Eversolo / Zidoo network control API."""

from __future__ import annotations

from enum import IntEnum, StrEnum


class Key(StrEnum):
    """Remote-control key values accepted by ``sendkey``."""

    BACK = "Key.Back"
    CANCEL = "Key.Cancel"
    HOME = "Key.Home"
    UP = "Key.Up"
    DOWN = "Key.Down"
    LEFT = "Key.Left"
    RIGHT = "Key.Right"
    OK = "Key.Ok"
    SELECT = "Key.Select"
    DELETE = "Key.Dash"
    MENU = "Key.Menu"
    MEDIA_PLAY = "Key.MediaPlay"
    MEDIA_PLAY_PAUSE = "Key.MediaPlay.Pause"
    MEDIA_STOP = "Key.MediaStop"
    MEDIA_PAUSE = "Key.MediaPause"
    MEDIA_NEXT = "Key.MediaNext"
    MEDIA_PREVIOUS = "Key.MediaPrev"
    MEDIA_REWIND = "Key.MediaBackward"
    MEDIA_FAST_FORWARD = "Key.MediaForward"
    MUTE = "Key.Mute"
    VOLUME_UP = "Key.VolumeUp"
    VOLUME_DOWN = "Key.VolumeDown"
    NUMBER_0 = "Key.Number_0"
    NUMBER_1 = "Key.Number_1"
    NUMBER_2 = "Key.Number_2"
    NUMBER_3 = "Key.Number_3"
    NUMBER_4 = "Key.Number_4"
    NUMBER_5 = "Key.Number_5"
    NUMBER_6 = "Key.Number_6"
    NUMBER_7 = "Key.Number_7"
    NUMBER_8 = "Key.Number_8"
    NUMBER_9 = "Key.Number_9"
    RED = "Key.UserDefine_A"
    GREEN = "Key.UserDefine_B"
    YELLOW = "Key.UserDefine_C"
    BLUE = "Key.UserDefine_D"
    PAGE_UP = "Key.PageUP"
    PAGE_DOWN = "Key.PageDown"
    SUBTITLE = "Key.Subtitle"
    AUDIO = "Key.Audio"
    REPEAT = "Key.Repeat"
    MOUSE = "Key.Mouse"
    POP_MENU = "Key.PopMenu"
    MOVIE = "Key.movie"
    MUSIC = "Key.music"
    PHOTO = "Key.photo"
    FILE = "Key.file"
    LIGHT = "Key.light"
    RESOLUTION = "Key.Resolution"
    POWER_REBOOT = "Key.PowerOn.Reboot"
    POWER_OFF = "Key.PowerOn.Poweroff"
    POWER_STANDBY = "Key.PowerOn.Standby"
    SCREENSHOT = "Key.Screenshot"
    APP_SWITCH = "Key.APP.Switch"
    APP_3D = "Key.APP.3D"
    HDMI_IN = "Key.APP.HdmiIn"


class LoopMode(IntEnum):
    """Music play / loop mode (``loopModel`` / ``setLoopMode?loop=``)."""

    LIST_LOOP = 0
    SINGLE_LOOP = 1
    SHUFFLE = 2
    SEQUENTIAL = 3


class PlaybackState(IntEnum):
    """Music playback state reported by ``getState``."""

    UNKNOWN = -1
    PLAYING = 3
    PAUSED = 4

    @classmethod
    def _missing_(cls, value: object) -> PlaybackState:
        return cls.UNKNOWN


class PowerAction(StrEnum):
    """Known power-action tags for ``setPowerOption``."""

    POWER_OFF = "poweroff"
    REBOOT = "reboot"
    STANDBY = "standby"
    SCREEN = "screen"
    TIMED_SHUTDOWN = "timeshutdown"
