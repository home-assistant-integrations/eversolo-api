# Eversolo / Zidoo Network Open API

English translation of the official **Zidoo Network Open API** documentation
(`https://apidoc.zidoo.tv`, originally Chinese). Eversolo audio devices run Zidoo
firmware and expose this same HTTP control protocol.

- **Source:** <https://apidoc.zidoo.tv> ("Zidoo 网络开放 API")
- **Protocol version:** v1.0.1 (editor: Bob)
- **Captured / translated:** 2026-06-04 (source last modified 2025-07-09)

> Translation note: descriptions, table text, and inline JSON comments are translated to
> English. Endpoint paths, parameter names, JSON field names, and example values are kept
> **verbatim** from the source. Two source-doc defects are preserved and flagged inline (see
> [Known source-doc issues](#known-source-doc-issues)).

---

## Overview

- **Control protocol:** HTTP (plain `GET` requests; responses are JSON or `text/plain`)
- **Fixed port:** `9529`
- **Base URL:** `http://<device-ip>:9529`
- **Authentication:** none
- Example device-info call: `http://192.168.11.25:9529/ZidooControlCenter/getModel`

All endpoint paths below are relative to the base URL. A typical successful response is
`{"status": 200}`; data-returning endpoints embed their payload alongside `status`.

### Path prefixes

| Prefix | Used by |
| --- | --- |
| `/ZidooControlCenter/...` | key/remote control, device model |
| `/ZidooMusicControl/v2/...` | music playback, power, audio input/output |
| `/ZidooVideoPlay/...` | video playback |

### Endpoint index

**Device Control**
- [Send Key](#send-key) — `GET /ZidooControlCenter/RemoteControl/sendkey`
- [Wake Device (Wake-on-LAN)](#wake-device-wake-on-lan) — UDP magic packet (not HTTP)
- [Get Power Control Options](#get-power-control-options) — `GET /ZidooMusicControl/v2/getPowerOption`
- [Control Device Power](#control-device-power) — `GET /ZidooMusicControl/v2/setPowerOption`

**Music Control**
- [Get Currently Playing Music Info](#get-currently-playing-music-info) — `GET /ZidooMusicControl/v2/getState`
- [Get Current Play Queue](#get-current-play-queue) — `GET /ZidooMusicControl/v2/getPlayQueue`
- [Play Music from Queue](#play-music-from-queue) — `GET /ZidooMusicControl/v2/playMusic`
- [Play Next](#play-next) — `GET /ZidooMusicControl/v2/playNext`
- [Play Previous](#play-previous) — `GET /ZidooMusicControl/v2/playLast`
- [Play or Pause](#play-or-pause) — `GET /ZidooMusicControl/v2/playOrPause`
- [Seek (Music)](#seek-music) — `GET /ZidooMusicControl/v2/seekTo`
- [Set Play / Loop Mode](#set-play--loop-mode) — `GET /ZidooMusicControl/v2/setLoopMode`

**Video Control**
- [Get Currently Playing Video Info](#get-currently-playing-video-info) — `GET /ZidooVideoPlay/getPlayStatus`
- [Get Subtitle List](#get-subtitle-list) — `GET /ZidooVideoPlay/getSubtitleList`
- [Set Subtitle](#set-subtitle) — `GET /ZidooVideoPlay/setSubtitle`
- [Get Audio Track List](#get-audio-track-list) — `GET /ZidooVideoPlay/getSubtitleList` ⚠️
- [Set Audio Track](#set-audio-track) — `GET /ZidooVideoPlay/setSubtitle` ⚠️
- [Get Playlist](#get-playlist) — `GET /ZidooVideoPlay/getPlaylist`
- [Play Video from Playlist](#play-video-from-playlist) — `GET /ZidooVideoPlay/playVideo`
- [Seek (Video)](#seek-video) — `GET /ZidooVideoPlay/seekTo`
- [Switch Chapter](#switch-chapter) — `GET /ZidooVideoPlay/changevideo`
- [Previous / Next Video](#previous--next-video) — `GET /ZidooVideoPlay/changevideo`
- [Play / Pause Video](#play--pause-video) — `GET /ZidooVideoPlay/changeStatus`
- [Stop Playback](#stop-playback) — `GET /ZidooControlCenter/RemoteControl/sendkey`

**Input / Output**
- [Get Device Audio Input/Output](#get-device-audio-inputoutput) — `GET /ZidooMusicControl/v2/getInputAndOutputList`
- [Set Device Input Source](#set-device-input-source) — `GET /ZidooMusicControl/v2/setInputList`
- [Set Device Output Port](#set-device-output-port) — `GET /ZidooMusicControl/v2/setOutInputList`

**Documentation**
- [Get Device Model / Info](#get-device-model--info) — `GET /ZidooControlCenter/getModel`

---

## Device Control

### Send Key

`GET /ZidooControlCenter/RemoteControl/sendkey`

Send a remote-control key event to the device.

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `key` | string | yes | `Key.Left` | Key name (see table below) |

**Example**

```bash
curl --location '/ZidooControlCenter/RemoteControl/sendkey?key=Key.Left'
```

**Response** (`text/plain`)

```json
{ "status": 200 }
```

**Key names**

| Key name | `key` value |
| --- | --- |
| Back | `Key.Back` |
| Cancel | `Key.Cancel` |
| Home | `Key.Home` |
| Up | `Key.Up` |
| Down | `Key.Down` |
| Left | `Key.Left` |
| Right | `Key.Right` |
| OK (center) | `Key.Ok` |
| Select | `Key.Select` |
| Delete / Backspace | `Key.Dash` |
| Menu | `Key.Menu` |
| Play | `Key.MediaPlay` |
| Play / Pause | `Key.MediaPlay.Pause` |
| Stop | `Key.MediaStop` |
| Pause | `Key.MediaPause` |
| Next track / skip forward | `Key.MediaNext` |
| Previous track / skip back | `Key.MediaPrev` |
| Rewind | `Key.MediaBackward` |
| Fast forward | `Key.MediaForward` |
| Mute | `Key.Mute` |
| Volume up | `Key.VolumeUp` |
| Volume down | `Key.VolumeDown` |
| Number 0–9 | `Key.Number_0` … `Key.Number_9` |
| Red function key | `Key.UserDefine_A` |
| Green function key | `Key.UserDefine_B` |
| Yellow function key | `Key.UserDefine_C` |
| Blue function key | `Key.UserDefine_D` |
| Page up | `Key.PageUP` |
| Page down | `Key.PageDown` |
| Subtitle toggle | `Key.Subtitle` |
| Audio track toggle | `Key.Audio` |
| Repeat | `Key.Repeat` |
| Mouse-mode toggle | `Key.Mouse` |
| Pop-up menu | `Key.PopMenu` |
| Movie shortcut | `Key.movie` |
| Music shortcut | `Key.music` |
| Photo shortcut | `Key.photo` |
| File shortcut | `Key.file` |
| Backlight / light control | `Key.light` |
| Resolution switch | `Key.Resolution` |
| Power: reboot | `Key.PowerOn.Reboot` |
| Power: power off | `Key.PowerOn.Poweroff` |
| Power: standby | `Key.PowerOn.Standby` |
| Screenshot | `Key.Screenshot` |
| App switch | `Key.APP.Switch` |
| 3D mode | `Key.APP.3D` |
| HDMI input switch | `Key.APP.HdmiIn` |

---

### Wake Device (Wake-on-LAN)

**Not an HTTP endpoint.** Zidoo devices support remote wake via **Wake-on-LAN (WOL)**.
Because the device is asleep, you send a WOL *magic packet* over UDP instead of an HTTP call.

| Setting | Value |
| --- | --- |
| Target | device **wired NIC MAC address** (e.g. `80:0a:80:5d:5e:fe`) |
| Broadcast port | `9517` |
| Broadcast address | `255.255.255.255` |

The MAC address is obtainable from [`getModel`](#get-device-model--info) (`net_mac` field)
while the device is awake. The source doc provides a Java thread example (not reproduced here);
any standard WOL magic-packet implementation works — build the packet (6× `0xFF` + 16× MAC) and
UDP-broadcast it to `255.255.255.255:9517`.

---

### Get Power Control Options

`GET /ZidooMusicControl/v2/getPowerOption`

Get the power-control actions the device currently supports (e.g. standby, power off, reboot).

**Query parameters:** none

**Example**

```bash
curl --location '/ZidooMusicControl/v2/getPowerOption'
```

**Response** (`application/json`)

```json
{
  "status": 200,
  "data": [
    { "name": "Power off",       "tag": "poweroff" },
    { "name": "Reboot",          "tag": "reboot" },
    { "name": "Timed shutdown",  "tag": "timeshutdown" }
  ]
}
```

`name` is the display label (key); `tag` is the value passed to
[Control Device Power](#control-device-power).

---

### Control Device Power

`GET /ZidooMusicControl/v2/setPowerOption`

Perform a power action using a `tag` returned by [`getPowerOption`](#get-power-control-options)
(e.g. `standby`, `reboot`, `poweroff`).

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `tag` | string | yes | `reboot` | Power-action tag from `getPowerOption` |

**Example**

```bash
curl --location '/ZidooMusicControl/v2/setPowerOption?tag=reboot'
```

**Response**

```json
{ }
```

---

## Music Control

### Get Currently Playing Music Info

`GET /ZidooMusicControl/v2/getState`

**Query parameters:** none

**Example**

```bash
curl --location '/ZidooMusicControl/v2/getState'
```

**Response** (`application/json`, abridged real sample)

```jsonc
{
  "state": 3,                 // 3: playing, 4: paused
  "updateQueue": 0,
  "position": 135978,         // current position (ms)
  "duration": 284791,         // total duration (ms)
  "trackIndex": -1,
  "appcode": 7878,
  "loopModel": 3,
  "mqaMode": 0,
  "currentOutput": -1,
  "isSeeAlbumAndArtist": true,
  "functionFlag": 1,
  "playQueueChangedTime": 1752030908460,
  "neteaseLoginState": false,
  "hasFavor": true,
  "hasPlayMode": true,
  "hasPlayQueue": true,
  "playingMusic": {           // currently playing audio info
    "id": 1,
    "type": 1,
    "replayGain": "",
    "title": "张震岳-爱我別走",
    "album": "24bit 192KHZ 真母带级资源 MQS",
    "extension": "flac",
    "favor": false,
    "audioType": 0,
    "artistIds": "1",
    "albumId": 1,
    "channels": 2,
    "sampleRate": "192 kHz",
    "sampleRateNumber": "192000",
    "bitrate": "5.10 Mbps",
    "bits": "24",
    "fileSize": "172.99 MB"
  },
  "playType": 5,
  "vuDisplayMode": 0,
  "spDisplayMode": 0,
  "hasDspSetting": false,
  "dspActive": false,
  "hasEQSetting": true,
  "eqActive": false,
  "everSoloPlayInfo": {
    "currentPosition": 135978,
    "duration": 284791,
    "everSoloPlayAudioInfo": { "audioBitsPerSample": 0, "audioChannels": 0, "audioSampleRate": 0 },
    "everSoloPlayOutputInfo": {
      "outPutBits": 0, "outPutChannels": 0, "outPutDecodec": "PCM",
      "outPutMqaType": 0, "outPutSampleRate": 192000
    },
    "iShowAlbumIcon": true, "iShowCurrentPosition": true, "iShowDuration": true, "iShowVu": true,
    "isCanChangePlayStatus": true, "isCanLastPlay": true, "isCanNextPlay": true,
    "isCanSeek": true, "isCanShowSeekBar": true,
    "isHasDSP": false, "isHasSpectrum": false, "isLMS": false, "isOpenApp": false,
    "isOutInfoEnabel": true, "isVuMode": false,
    "outType": 0, "playStatus": 1, "playType": 5, "playTypeSub": 0,
    "playTypeSubtitle": "LOCAL", "souceType": -1
  },
  "volumeData": {             // current volume info
    "maxVolume": 200,
    "currenttVolume": 140,
    "minVolume": 0,
    "mMargin": 1,
    "isMute": false,
    "type": 0,
    "volumeTag": "XLR",
    "volumeType": 1,
    "sacdArea": 1,
    "display": "-30.0 dB",
    "version": "v1.2.22",
    "language": "en",
    "isDsdOut": false,
    "isLock": false,
    "isVolumeEnable": true
  }
}
```

Key fields: `state` (3 = playing, 4 = paused), `position`/`duration` in ms, `loopModel`
(see [Set Play / Loop Mode](#set-play--loop-mode)), `playingMusic` track metadata, and
`volumeData` (note the field is spelled `currenttVolume`).

---

### Get Current Play Queue

`GET /ZidooMusicControl/v2/getPlayQueue`

**Query parameters:** none

**Example**

```bash
curl --location '/ZidooMusicControl/v2/getPlayQueue'
```

**Response** (`application/json`, one queue entry shown)

```json
{
  "id": 0,
  "start": 0,
  "count": -1,
  "total": 23,
  "array": [
    {
      "MQAReplayGain": "none",
      "MQAUiState": 0,
      "SampleRate": 192000,
      "addedTime": 1752030895516,
      "album": "64bit 192Khz",
      "albumArtist": "Angelica",
      "albumId": 3,
      "artist": "Angelica",
      "artistIdList": ["3"],
      "artistIds": "3",
      "audioType": 0,
      "bitrate": 24576006,
      "bits": 64,
      "channels": 2,
      "duration": 257485,
      "exist": true,
      "extension": "wav",
      "favor": false,
      "fileName": "原声母带-Angelica (Featuring Rodrigo Y Gabriela)",
      "hashcode": -1079429328,
      "id": 7,
      "isLossless": false,
      "isMQA": false,
      "isShowQueue": true,
      "sampleRate": 192000,
      "sources": "1",
      "state": 2,
      "tag": 1,
      "title": "原声母带-Angelica (Featuring Rodrigo Y Gabriela)",
      "uri": "/Music/009_Music/001_192K/64bit 192Khz/原声母带-Angelica (Featuring Rodrigo Y Gabriela).wav",
      "type": 1,
      "databaseId": 7,
      "active": true
    }
    // … further entries, total = 23
  ]
}
```

`total` is the queue length; `array` holds the track objects. Each entry's `id` /
`databaseId` is what you pass as `musicId` to [Play Music from Queue](#play-music-from-queue).
(Some redundant pinyin/scan fields from the raw sample are omitted above.)

---

### Play Music from Queue

`GET /ZidooMusicControl/v2/playMusic`

Start playback of a track in the queue.

**Query parameters** (from the documented example)

| Name | Example | Description |
| --- | --- | --- |
| `type` | `0` | playback type |
| `id` | `-1` | list/context id (`-1` = default) |
| `musicId` | `18` | track id from the play queue (`array[].id`) |
| `musicType` | `1` | track type |
| `trackIndex` | `-1` | track index within file (CUE etc.; `-1` = none) |
| `seekTime` | `-1` | start offset in ms (`-1` = from start) |
| `dsfIndex` | `-1` | DSF index (`-1` = none) |
| `sort` | `0` | sort order |
| `isSkipPlay` | `0` | skip-play flag |
| `playMode` | `-1` | play/loop mode (`-1` = keep current) |
| `artistId` | `-1` | artist id (`-1` = none) |

> The source documents only the example values above; semantic descriptions are inferred from
> field names. `musicId` is the primary selector.

**Example**

```bash
curl --location '/ZidooMusicControl/v2/playMusic?type=0&id=-1&musicId=18&musicType=1&trackIndex=-1&seekTime=-1&dsfIndex=-1&sort=0&isSkipPlay=0&playMode=-1&artistId=-1'
```

**Response**

```json
{ "status": 200 }
```

---

### Play Next

`GET /ZidooMusicControl/v2/playNext`

**Query parameters:** none

```bash
curl --location '/ZidooMusicControl/v2/playNext'
```

```json
{ "status": 200 }
```

---

### Play Previous

`GET /ZidooMusicControl/v2/playLast`

**Query parameters:** none

```bash
curl --location '/ZidooMusicControl/v2/playLast'
```

```json
{ "status": 200 }
```

---

### Play or Pause

`GET /ZidooMusicControl/v2/playOrPause`

Toggle play/pause for music playback.

**Query parameters:** none

```bash
curl --location '/ZidooMusicControl/v2/playOrPause'
```

```json
{ "status": 200 }
```

---

### Seek (Music)

`GET /ZidooMusicControl/v2/seekTo`

Seek within the current track.

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `time` | int | yes | `100` | target position (ms) |

```bash
curl --location '/ZidooMusicControl/v2/seekTo?time=100'
```

```json
{ "status": 200 }
```

> Note: music seek uses `time`; video seek uses `positon` (see [Seek (Video)](#seek-video)).

---

### Set Play / Loop Mode

`GET /ZidooMusicControl/v2/setLoopMode`

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `loop` | int | yes | `0` | loop mode (see table) |

| `loop` | Mode | Description |
| --- | --- | --- |
| `0` | List loop | Play the whole list, then restart from the beginning |
| `1` | Single-track loop | Repeat the current track when it finishes |
| `2` | Shuffle | Play list tracks in random order |
| `3` | Sequential | Play in list order, stop at the end |

```bash
curl --location '/ZidooMusicControl/v2/setLoopMode?loop=0'
```

```json
{ "status": 200 }
```

---

## Video Control

### Get Currently Playing Video Info

`GET /ZidooVideoPlay/getPlayStatus`

**Query parameters:** none

```bash
curl --location '/ZidooVideoPlay/getPlayStatus'
```

**Response** (`application/json`)

```jsonc
{
  "status": 200,
  "video": {                  // video info
    "status": 1,
    "title": "变形金刚2.+Transformers Revenge of the Fallen 2009 IMAX Edition BluRay 1080p AVC DTS-HDMA5.1-greyfeeling@CHDBits",
    "path": "/mnt/nfs/192.168.11.113#share1/Movie/原盘2D/变形金刚2.+Transformers ...",
    "currentPosition": 3494,
    "duration": 9024932,
    "width": 1920,
    "height": 1080,
    "fps": 23.97599983215332,
    "formt": "H264",
    "filesize": "",
    "bitrate": "",
    "output": "1920X1080P @ 23.976Hz YUV444 10Bits SDR",
    "subtitleInfo": "English PGS (1/7)",
    "audioInfo": "English DTS-HD MA 2.0 48.0KHz (1/4)"
  },
  "subtitle": {               // subtitle info
    "index": 1,
    "information": "English PGS (1/7)"
  },
  "audio": {                  // audio info
    "index": 0,
    "information": "English DTS-HD MA 2.0 48.0KHz (1/4)"
  },
  "playMode": {               // play mode
    "index": 0,
    "information": "Off"
  },
  "zoom": {                   // zoom ratio
    "index": 1,
    "information": "Fit"
  },
  "3D": {                     // 3D info
    "index": -1,
    "information": "",
    "isMvc3D": false
  }
}
```

> Note: the video-info object spells the format field `formt` (not `format`).

---

### Get Subtitle List

`GET /ZidooVideoPlay/getSubtitleList`

**Query parameters:** none

```bash
curl --location '/ZidooVideoPlay/getSubtitleList'
```

**Response** (`application/json`)

```json
{
  "status": 200,
  "currentIndex": 1,
  "size": 8,
  "subtitles": [
    { "title": "Off",         "laungaue": "",   "subtitleFormat": -1, "isExternal": false, "isClose": true,  "index": 0 },
    { "title": "English PGS", "laungaue": "en", "subtitleFormat": 3,  "isExternal": false, "isClose": false, "index": 1 },
    { "title": "French PGS",  "laungaue": "fr", "subtitleFormat": 3,  "isExternal": false, "isClose": false, "index": 2 },
    { "title": "Chinese PGS", "laungaue": "zh", "subtitleFormat": 3,  "isExternal": false, "isClose": false, "index": 3 }
    // … size = 8 total
  ]
}
```

`currentIndex` = active subtitle; pass an entry's `index` to [Set Subtitle](#set-subtitle).
(The field is spelled `laungaue` in the source — i.e. "language".)

---

### Set Subtitle

`GET /ZidooVideoPlay/setSubtitle`

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `index` | int | yes | `2` | subtitle index from `getSubtitleList` |

```bash
curl --location '/ZidooVideoPlay/setSubtitle?index=2'
```

```json
{ "status": 200 }
```

---

### Get Audio Track List

`GET /ZidooVideoPlay/getSubtitleList` ⚠️

> ⚠️ **Source-doc defect.** The "Get Audio Track List" page documents the path
> `/ZidooVideoPlay/getSubtitleList` and returns a `subtitles` array — identical to
> [Get Subtitle List](#get-subtitle-list). This is almost certainly a copy-paste error in the
> upstream documentation; the real audio-track endpoint path is not specified here. Verify
> against firmware before relying on it. See [Known source-doc issues](#known-source-doc-issues).

**Query parameters:** none

```bash
curl --location '/ZidooVideoPlay/getSubtitleList'
```

Response structure as documented is identical to [Get Subtitle List](#get-subtitle-list)
(`status`, `currentIndex`, `size`, `subtitles[]`), with `currentIndex: 2` in the sample.

---

### Set Audio Track

`GET /ZidooVideoPlay/setSubtitle` ⚠️

> ⚠️ **Source-doc defect.** Same copy-paste issue as above — the "Set Audio Track" page
> documents `/ZidooVideoPlay/setSubtitle`, identical to [Set Subtitle](#set-subtitle). Treat the
> real audio-track path as unconfirmed.

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `index` | int | yes | `3` | track index |

```bash
curl --location '/ZidooVideoPlay/setSubtitle?index=3'
```

```json
{ "status": 200 }
```

---

### Get Playlist

`GET /ZidooVideoPlay/getPlaylist`

**Query parameters:** none

```bash
curl --location '/ZidooVideoPlay/getPlaylist'
```

**Response** (`application/json`, abridged)

```json
{
  "status": 200,
  "size": 28,
  "currentIndex": 2,
  "playlist": [
    { "title": "Baahubali The Beginning 2015 1080p Blu-ray AVC TrueHD 7.1 -Thor@HDSky", "index": 0 },
    { "title": "…", "index": 1 },
    { "title": "变形金刚2.+Transformers Revenge of the Fallen 2009 IMAX Edition …", "index": 2 }
    // … size = 28 total
  ]
}
```

`currentIndex` = currently playing item; pass an entry's `index` to
[Play Video from Playlist](#play-video-from-playlist).

---

### Play Video from Playlist

`GET /ZidooVideoPlay/playVideo`

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `index` | int | yes | `5` | playlist index from `getPlaylist` |

```bash
curl --location '/ZidooVideoPlay/playVideo?index=5'
```

```json
{ "status": 200 }
```

---

### Seek (Video)

`GET /ZidooVideoPlay/seekTo`

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `positon` | int | yes | `100000` | target position in ms |

> ⚠️ The parameter is spelled **`positon`** (missing "i") in the API. Use it exactly as shown.

```bash
curl --location '/ZidooVideoPlay/seekTo?positon=100000'
```

```json
{ "status": 200 }
```

---

### Switch Chapter

`GET /ZidooVideoPlay/changevideo`

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `type` | int | yes | `1` | `1` = chapter switch |
| `tag` | int | yes | `1` | direction/target (`1` = next) |

```bash
curl --location '/ZidooVideoPlay/changevideo?type=1&tag=1'
```

```json
{ "status": 200 }
```

---

### Previous / Next Video

`GET /ZidooVideoPlay/changevideo`

Same endpoint as [Switch Chapter](#switch-chapter), with `type=0` to move between videos
(rather than chapters).

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `type` | int | yes | `0` | `0` = previous/next video |
| `tag` | int | yes | `1` | direction (`1` = next) |

```bash
curl --location '/ZidooVideoPlay/changevideo?type=0&tag=1'
```

```json
{ "status": 200 }
```

---

### Play / Pause Video

`GET /ZidooVideoPlay/changeStatus`

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `status` | int | yes | `0` | playback status to set |

```bash
curl --location '/ZidooVideoPlay/changeStatus?status=0'
```

```json
{ "status": 200 }
```

---

### Stop Playback

`GET /ZidooControlCenter/RemoteControl/sendkey`

Video "stop" is implemented as a remote-key event (`Key.MediaStop`) via the
[Send Key](#send-key) endpoint rather than a dedicated path.

```bash
curl --location '/ZidooControlCenter/RemoteControl/sendkey?key=Key.MediaStop'
```

```json
{ "status": 200 }
```

---

## Input / Output

### Get Device Audio Input/Output

`GET /ZidooMusicControl/v2/getInputAndOutputList`

Get the device's supported inputs and outputs plus current selection. Response shape:

```json
{ "inputData": [ ... ], "outputData": [ ... ], "outputInfo": { ... } }
```

**`inputData[]` fields**

| Field | Description |
| --- | --- |
| `name` | input source name |
| `historyName` | original/base name |
| `tag` | unique identifier |
| `isEdit` | whether it is editable |
| `index` | sort index |
| `icon` | default icon path |
| `selecticon` | selected-state icon path |

**`outputData[]` fields**

| Field | Description |
| --- | --- |
| `name` | output port name |
| `tag` | unique identifier |
| `enable` | whether the port is available |
| `icon` | default icon path |
| `selecticon` | selected-state icon path |

**Query parameters:** none

```bash
curl --location '/ZidooMusicControl/v2/getInputAndOutputList'
```

**Response** (`application/json`, real sample)

```jsonc
{
  "status": 200,
  "inputData": [
    { "name": "Internal player", "historyName": "Internal player", "tag": "XMOS", "isEdit": false, "index": 0,
      "icon": "/SystemSettings/getItemSettingIcon?iconName=XMOS.png",
      "selecticon": "/SystemSettings/getItemSettingIcon?iconName=XMOS_select.png" },
    { "name": "USB audio in", "historyName": "USB audio in", "tag": "USB", "isEdit": false, "index": 1,
      "icon": "/SystemSettings/getItemSettingIcon?iconName=USBB.png",
      "selecticon": "/SystemSettings/getItemSettingIcon?iconName=USBB_select.png" }
  ],
  "inputIndex": 0,            // current input source index
  "outputData": [
    { "name": "BAL-XLR",          "tag": "XLR",    "enable": true,  "icon": "…out_XLR.png",     "selecticon": "…out_XLR_select.png" },
    { "name": "Analog-RCA",       "tag": "RCA",    "enable": true,  "icon": "…out_RCA0.png",    "selecticon": "…out_RCA0_select.png" },
    { "name": "XLR/RCA",          "tag": "XLRRCA", "enable": true,  "icon": "…out_XLR_RCA.png", "selecticon": "…out_XLR_RCA_select.png" },
    { "name": "HDMI main port",   "tag": "HDMI",   "enable": true,  "icon": "…out_HDMI.png",    "selecticon": "…out_HDMI_select.png" },
    { "name": "HDMI audio port",  "tag": "HDMI2",  "enable": true,  "icon": "…out_HDMI.png",    "selecticon": "…out_HDMI_select.png" },
    { "name": "OPT/COAX",         "tag": "SPDIF",  "enable": true,  "icon": "…out_SPDIF.png",   "selecticon": "…out_SPDIF_select.png" },
    { "name": "USB audio output", "tag": "USB",    "enable": false, "icon": "…out_USB.png",     "selecticon": "…out_USB_select.png" }
  ],
  "outputInfo": {
    "vidPid": "",
    "name": "",
    "format": "MAT: 8 ch,48kHz\nDolby_Digital+/ATMOS: 8 ch,48kHz\nDTS: 6 ch,48kHz\nAC-3: 6 ch,48kHz\nPCM: 6 ch,24bit,192kHz\n",
    "sampleRate": "",
    "infolist": [ { "title": "Format:", "value": "MAT: 8 ch,48kHz\n…\n" } ],
    "isConnect": true,
    "setUrl": "/SystemSettings/audioSettings/getHDMIOutputOption",
    "title": "HDMI main port",
    "option": 3
  },
  "outputIndex": 3            // current output port index
}
```

`inputIndex` / `outputIndex` mark the active selections; `outputInfo` describes the active
output port's capabilities.

---

### Set Device Input Source

`GET /ZidooMusicControl/v2/setInputList`

Set the active input source. `tag` comes from `inputData[].tag` in
[`getInputAndOutputList`](#get-device-audio-inputoutput). On success the device returns its
current input/output state — same structure as `getInputAndOutputList`.

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `tag` | string | yes | `XMOS` | input-source tag from `inputData[].tag` |

```bash
curl --location '/ZidooMusicControl/v2/setInputList?tag=XMOS'
```

**Response:** same structure as [`getInputAndOutputList`](#get-device-audio-inputoutput)
(`status`, `inputData`, `inputIndex`, `outputData`, `outputInfo`, `outputIndex`).

---

### Set Device Output Port

`GET /ZidooMusicControl/v2/setOutInputList`

Set the active output port. `tag` comes from the output list in
[`getInputAndOutputList`](#get-device-audio-inputoutput) (`outputData[].tag` /
`outputInfo.tag`). On success the device returns its current input/output state — same
structure as `getInputAndOutputList`.

**Query parameters**

| Name | Type | Required | Example | Description |
| --- | --- | --- | --- | --- |
| `tag` | string | yes | `XLR` | output-port tag |

```bash
curl --location '/ZidooMusicControl/v2/setOutInputList?tag=XLR'
```

**Response:** same structure as [`getInputAndOutputList`](#get-device-audio-inputoutput).
In the sample, after switching to `XLR` the `outputInfo` reports `"format": "PCM 32bit,DSD512"`,
`"sampleRate": "768000 Hz"`, `"title": "XLR/RCA output"`, `"outputIndex": 0`.

---

## Documentation

### Get Device Model / Info

`GET /ZidooControlCenter/getModel`

Returns device identity and capability flags. Useful for discovery and for reading `net_mac`
(needed for [Wake-on-LAN](#wake-device-wake-on-lan)).

**Query parameters:** none

```bash
curl --location '/ZidooControlCenter/getModel'
```

**Response** (`application/json`)

```json
{
  "status": 200,
  "model": "UHD8000",
  "disModel": "UHD8000",
  "deviceName": "UHD8000",
  "ip": "192.168.11.25",
  "net_mac": "80:0a:80:5d:5e:fe",
  "dType": 0,
  "duuid": "80:0a:80:5d:5e:fe",
  "firmware": "v1.2.22",
  "ram": " 8.0G",
  "flash": " 64.0G",
  "androidversion": "11",
  "wif_mac": "54:f2:9f:e9:d8:d6",
  "language": "en",
  "ableRemoteBoot": true,
  "ableRemoteShutdown": true,
  "ableRemoteReboot": true,
  "ableRemoteSleep": false,
  "ableMusicService": true,
  "ableMusicTest": false,
  "hasDspSetting": false,
  "hasDrcSetting": false,
  "hasMultroom": false,
  "hasSouceInSetting": true,
  "hasEqSetting": true,
  "appcode": 7878,
  "isNewphone": true,
  "nationcode": "156"
}
```

Capability flags (`ableRemoteBoot`, `ableRemoteShutdown`, `ableRemoteReboot`, `ableRemoteSleep`,
`ableMusicService`, `hasEqSetting`, `hasMultroom`, etc.) tell you which control features the
device supports before you call them. `net_mac` is the wired MAC for Wake-on-LAN.

---

## Known source-doc issues

These are defects in the **upstream** documentation, reproduced faithfully above; confirm against real firmware before depending on them.

1. **Audio-track endpoints reuse subtitle paths.** "Get Audio Track List" documents
   `/ZidooVideoPlay/getSubtitleList` and "Set Audio Track" documents `/ZidooVideoPlay/setSubtitle`
   — identical to the subtitle endpoints. Almost certainly a copy-paste error; the genuine
   audio-track paths (likely a `getAudioList` / `setAudio` variant) are not given.
2. **Video seek parameter typo.** `/ZidooVideoPlay/seekTo` takes `positon` (not `position`).
3. **Field-name typos in responses** (use exactly as returned): `formt` (video format),
   `laungaue` (subtitle language), `currenttVolume` (current volume).
4. **`changevideo` overloads.** Both "Switch Chapter" (`type=1`) and "Previous/Next Video"
   (`type=0`) use the same `/ZidooVideoPlay/changevideo` path, distinguished by `type`.

## Notes for the eversolo-accessory implementation

- Single host, fixed port `9529`, no auth — a thin HTTP client (e.g. `requests` / `httpx`) is
  sufficient; no vendor SDK needed. This is the device-control layer that the accessory's MQTT
  handlers will call.
- Discover/identify a device with `getModel`; gate features on its `able*` / `has*` flags.
- Wake-on-LAN is out-of-band (UDP magic packet to `255.255.255.255:9517`, target `net_mac`),
  not an HTTP call.
