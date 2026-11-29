# video-control Specification

## Purpose

Video playback status, subtitles, the video playlist, seeking, chapter/video navigation, and play/pause/stop.

## Requirements

### Requirement: Video playback status
The client SHALL provide `get_video_status()` calling `GET /ZidooVideoPlay/getPlayStatus` and returning an immutable `VideoStatus` model with `video` (`VideoInfo` or `None`), `subtitle`, `audio`, `play_mode`, `zoom` (each an `IndexedInfo(index, information)` or `None`) and `is_3d_mvc`. `VideoInfo` SHALL expose `status`, `title`, `path`, `position_ms` (from `currentPosition`), `duration_ms`, `width`, `height`, `fps`, `format` (from the device field `formt`), `output`, `subtitle_info` and `audio_info`.

#### Scenario: Parse documented sample
- **WHEN** `getPlayStatus` returns the documented sample
- **THEN** `video.format == "H264"`, `video.width == 1920`, `video.duration_ms == 9024932`, `subtitle.index == 1` and `zoom.information == "Fit"`

#### Scenario: No video playing
- **WHEN** the payload contains no `video` object
- **THEN** `video is None` and no exception is raised

### Requirement: Subtitle list and selection
The client SHALL provide `get_subtitles()` calling `GET /ZidooVideoPlay/getSubtitleList` and returning a `SubtitleList` with `current_index` and `subtitles` (list of `Subtitle` with `index`, `title`, `language` (from the device field `laungaue`), `format`, `is_external`, `is_off` (from `isClose`)). The client SHALL provide `set_subtitle(index)` calling `GET /ZidooVideoPlay/setSubtitle?index=<index>`.

#### Scenario: Parse subtitle sample
- **WHEN** the documented subtitle sample is returned
- **THEN** `current_index == 1`, `subtitles[1].language == "en"` and `subtitles[0].is_off is True`

#### Scenario: Select subtitle
- **WHEN** `set_subtitle(2)` is called
- **THEN** the request query is `index=2`

### Requirement: Audio-track endpoints excluded
The library SHALL NOT expose audio-track list/select methods, because the upstream documentation maps them to the subtitle endpoints (a known source-doc defect). Audio-track switching SHALL remain possible through `send_key(Key.AUDIO)`.

#### Scenario: No audio-track method
- **WHEN** the public API of `EversoloClient` is inspected
- **THEN** no method wraps `getSubtitleList`/`setSubtitle` under an audio-track name

### Requirement: Video playlist
The client SHALL provide `get_video_playlist()` calling `GET /ZidooVideoPlay/getPlaylist` and returning a `VideoPlaylist` with `current_index` and `items` (list of `PlaylistItem(index, title)`), and `play_video(index)` calling `GET /ZidooVideoPlay/playVideo?index=<index>`.

#### Scenario: Play playlist entry
- **WHEN** `play_video(5)` is called
- **THEN** the request query is `index=5`

### Requirement: Video seek
The client SHALL provide `seek_video(position_ms)` calling `GET /ZidooVideoPlay/seekTo` with the query parameter spelled exactly `positon` (device typo), and SHALL raise `ValueError` for negative positions.

#### Scenario: Typo'd parameter name
- **WHEN** `seek_video(100000)` is called
- **THEN** the request query is `positon=100000`

### Requirement: Chapter and video navigation
The client SHALL provide `change_video(type_, tag)` calling `GET /ZidooVideoPlay/changevideo?type=<type_>&tag=<tag>`, plus the conveniences `next_chapter()` (`type=1&tag=1`) and `next_video()` (`type=0&tag=1`). The library SHALL NOT provide "previous" conveniences, because the API document defines only `tag=1` (next) and the meaning of any other `tag` value is unverified.

#### Scenario: No previous helpers
- **WHEN** the public API of `EversoloClient` is inspected
- **THEN** no `previous_chapter` or `previous_video` method exists

#### Scenario: Next chapter
- **WHEN** `next_chapter()` is called
- **THEN** the request query is `type=1&tag=1`

#### Scenario: Next video
- **WHEN** `next_video()` is called
- **THEN** the request query is `type=0&tag=1`

### Requirement: Video play/pause and stop
The client SHALL provide `set_video_status(status)` calling `GET /ZidooVideoPlay/changeStatus?status=<status>`, the conveniences `pause_video()` (`status=0`) and `resume_video()` (`status=1`), and `stop_video()` implemented as `send_key(Key.MEDIA_STOP)`.

#### Scenario: Change status
- **WHEN** `set_video_status(0)` is called
- **THEN** the request query is `status=0`

#### Scenario: Pause video
- **WHEN** `pause_video()` is called
- **THEN** `GET /ZidooVideoPlay/changeStatus?status=0` is requested

#### Scenario: Resume video
- **WHEN** `resume_video()` is called
- **THEN** `GET /ZidooVideoPlay/changeStatus?status=1` is requested

#### Scenario: Stop via key
- **WHEN** `stop_video()` is called
- **THEN** `GET /ZidooControlCenter/RemoteControl/sendkey?key=Key.MediaStop` is requested
