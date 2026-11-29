"""Constants for the Eversolo / Zidoo network control API."""

from __future__ import annotations

from typing import Final

DEFAULT_PORT: Final = 9529
DEFAULT_TIMEOUT: Final = 10.0

WOL_BROADCAST: Final = "255.255.255.255"
WOL_PORT: Final = 9517

# Device control
PATH_GET_MODEL: Final = "/ZidooControlCenter/getModel"
PATH_SEND_KEY: Final = "/ZidooControlCenter/RemoteControl/sendkey"
PATH_GET_POWER_OPTION: Final = "/ZidooMusicControl/v2/getPowerOption"
PATH_SET_POWER_OPTION: Final = "/ZidooMusicControl/v2/setPowerOption"

# Music control
PATH_MUSIC_STATE: Final = "/ZidooMusicControl/v2/getState"
PATH_PLAY_QUEUE: Final = "/ZidooMusicControl/v2/getPlayQueue"
PATH_PLAY_MUSIC: Final = "/ZidooMusicControl/v2/playMusic"
PATH_PLAY_NEXT: Final = "/ZidooMusicControl/v2/playNext"
PATH_PLAY_PREVIOUS: Final = "/ZidooMusicControl/v2/playLast"
PATH_PLAY_OR_PAUSE: Final = "/ZidooMusicControl/v2/playOrPause"
PATH_MUSIC_SEEK: Final = "/ZidooMusicControl/v2/seekTo"
PATH_SET_LOOP_MODE: Final = "/ZidooMusicControl/v2/setLoopMode"

# Video control
PATH_VIDEO_STATUS: Final = "/ZidooVideoPlay/getPlayStatus"
PATH_SUBTITLE_LIST: Final = "/ZidooVideoPlay/getSubtitleList"
PATH_SET_SUBTITLE: Final = "/ZidooVideoPlay/setSubtitle"
PATH_VIDEO_PLAYLIST: Final = "/ZidooVideoPlay/getPlaylist"
PATH_PLAY_VIDEO: Final = "/ZidooVideoPlay/playVideo"
PATH_VIDEO_SEEK: Final = "/ZidooVideoPlay/seekTo"
PATH_CHANGE_VIDEO: Final = "/ZidooVideoPlay/changevideo"
PATH_CHANGE_STATUS: Final = "/ZidooVideoPlay/changeStatus"

# Audio routing
PATH_IO_LIST: Final = "/ZidooMusicControl/v2/getInputAndOutputList"
PATH_SET_INPUT: Final = "/ZidooMusicControl/v2/setInputList"
PATH_SET_OUTPUT: Final = "/ZidooMusicControl/v2/setOutInputList"

# changevideo "type" values
CHANGE_VIDEO_TYPE_VIDEO: Final = 0
CHANGE_VIDEO_TYPE_CHAPTER: Final = 1
CHANGE_VIDEO_TAG_NEXT: Final = 1

# changeStatus values (assumed, see design.md)
VIDEO_STATUS_PAUSE: Final = 0
VIDEO_STATUS_PLAY: Final = 1
