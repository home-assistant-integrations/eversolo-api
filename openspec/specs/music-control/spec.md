# music-control Specification

## Purpose

Music playback state (track, volume, output format), the play queue, and music transport commands.

## Requirements

### Requirement: Music playback state
The client SHALL provide `get_music_state()` calling `GET /ZidooMusicControl/v2/getState` and returning an immutable `MusicState` model with: `state` (a `PlaybackState` enum: `PLAYING` for `3`, `PAUSED` for `4`, `UNKNOWN` for any other value), `state_code` (the raw integer), `position_ms`, `duration_ms`, `loop_mode` (`LoopMode` or `None` if unrecognized), `track` (`MusicTrack` or `None`), `volume` (`VolumeInfo` or `None`) and `output` (`PlaybackOutputInfo` or `None`, from `everSoloPlayInfo.everSoloPlayOutputInfo`).

#### Scenario: Parse playing sample
- **WHEN** `getState` returns the documented sample (`state: 3`, `position: 135978`, `duration: 284791`, `loopModel: 3`)
- **THEN** `state is PlaybackState.PLAYING`, `position_ms == 135978`, `duration_ms == 284791` and `loop_mode is LoopMode.SEQUENTIAL`

#### Scenario: Unknown state code
- **WHEN** `getState` returns `state: 0`
- **THEN** `state is PlaybackState.UNKNOWN` and `state_code == 0`

#### Scenario: Nothing playing
- **WHEN** `getState` returns a payload without `playingMusic`
- **THEN** `track is None` and no exception is raised

### Requirement: Track metadata model
`MusicTrack` SHALL expose `id`, `title`, `album`, `artist` (if present), `extension`, `channels`, `sample_rate` (display string, e.g. `"192 kHz"`), `sample_rate_hz` (integer parsed from `sampleRateNumber`, `None` if absent or non-numeric), `bitrate` (display string), `bits` (integer if parseable), `file_size` (display string) and `favorite`.

#### Scenario: Parse track sample
- **WHEN** `playingMusic` is the documented sample
- **THEN** `title == "张震岳-爱我別走"`, `extension == "flac"`, `sample_rate_hz == 192000` and `bits == 24`

### Requirement: Volume model
`VolumeInfo` SHALL expose `current` (from the device field `currenttVolume`), `min`, `max`, `is_muted`, `display` (e.g. `"-30.0 dB"`), `volume_tag`, `is_locked` and `is_enabled`, plus a `level` property returning `(current - min) / (max - min)` as a float in `[0, 1]` (or `None` if `max == min`).

#### Scenario: Normalize typo'd field
- **WHEN** `volumeData` contains `"currenttVolume": 140, "minVolume": 0, "maxVolume": 200`
- **THEN** `volume.current == 140` and `volume.level == 0.7`

### Requirement: Play queue
The client SHALL provide `get_play_queue()` calling `GET /ZidooMusicControl/v2/getPlayQueue` and returning a `PlayQueue` model with `total` and `tracks` (list of `QueueTrack` with at least `id`, `database_id`, `title`, `artist`, `album`, `album_artist`, `duration_ms`, `extension`, `sample_rate_hz`, `bits`, `uri`, `active`). `sample_rate_hz` SHALL be taken from the first numeric value of `sampleRate`, `SampleRate`, `sampleRateNumber` (firmware versions differ). A missing `array` SHALL yield an empty list.

#### Scenario: Parse queue sample
- **WHEN** the documented queue sample is returned
- **THEN** `total == 23`, `tracks[0].id == 7`, `tracks[0].artist == "Angelica"` and `tracks[0].sample_rate_hz == 192000`

#### Scenario: Sample rate from capitalized field
- **WHEN** a queue entry has no `sampleRate` but `"SampleRate": 44100` (DMP-A6 firmware v1.6.40)
- **THEN** `sample_rate_hz == 44100`

### Requirement: Play track from queue
The client SHALL provide `play_from_queue(music_id, *, music_type=1, seek_ms=-1, play_mode=-1)` calling `GET /ZidooMusicControl/v2/playMusic` with all query parameters from the documented example (`type=0`, `id=-1`, `musicId`, `musicType`, `trackIndex=-1`, `seekTime`, `dsfIndex=-1`, `sort=0`, `isSkipPlay=0`, `playMode`, `artistId=-1`).

#### Scenario: Play queued track
- **WHEN** `play_from_queue(18)` is called
- **THEN** the request query equals `type=0&id=-1&musicId=18&musicType=1&trackIndex=-1&seekTime=-1&dsfIndex=-1&sort=0&isSkipPlay=0&playMode=-1&artistId=-1` (parameter order irrelevant)

### Requirement: Music transport commands
The client SHALL provide `next_track()` (`/ZidooMusicControl/v2/playNext`), `previous_track()` (`/ZidooMusicControl/v2/playLast`) and `play_pause()` (`/ZidooMusicControl/v2/playOrPause`).

#### Scenario: Previous uses playLast
- **WHEN** `previous_track()` is called
- **THEN** `GET /ZidooMusicControl/v2/playLast` is requested

#### Scenario: Toggle play/pause
- **WHEN** `play_pause()` is called
- **THEN** `GET /ZidooMusicControl/v2/playOrPause` is requested

### Requirement: Music seek
The client SHALL provide `seek_music(position_ms)` calling `GET /ZidooMusicControl/v2/seekTo?time=<position_ms>` and SHALL raise `ValueError` for negative positions.

#### Scenario: Seek uses time parameter
- **WHEN** `seek_music(100)` is called
- **THEN** the request query is `time=100`

#### Scenario: Negative position rejected
- **WHEN** `seek_music(-5)` is called
- **THEN** `ValueError` is raised and no request is sent

### Requirement: Loop mode
The library SHALL provide a `LoopMode` int enum (`LIST_LOOP=0`, `SINGLE_LOOP=1`, `SHUFFLE=2`, `SEQUENTIAL=3`) and the client SHALL provide `set_loop_mode(mode)` calling `GET /ZidooMusicControl/v2/setLoopMode?loop=<int>`.

#### Scenario: Set shuffle
- **WHEN** `set_loop_mode(LoopMode.SHUFFLE)` is called
- **THEN** the request query is `loop=2`
