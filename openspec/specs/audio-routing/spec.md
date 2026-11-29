# audio-routing Specification

## Purpose

Listing audio inputs and outputs with the current selection, and switching the input source and output port.

## Requirements

### Requirement: List audio inputs and outputs
The client SHALL provide `get_audio_io()` calling `GET /ZidooMusicControl/v2/getInputAndOutputList` and returning an immutable `AudioIOState` model with `inputs` (list of `AudioInput(name, original_name, tag, index, editable, icon, selected_icon)`), `outputs` (list of `AudioOutput(name, tag, enabled, icon, selected_icon)`), `input_index`, `output_index` and `output_info` (`OutputPortInfo` or `None` with `title`, `format`, `sample_rate`, `is_connected`, `option`). Missing arrays SHALL yield empty lists.

#### Scenario: Parse documented sample
- **WHEN** the documented sample is returned
- **THEN** `inputs[0].tag == "XMOS"`, `len(outputs) == 7`, `outputs[6].enabled is False`, `output_index == 3` and `output_info.title == "HDMI main port"`

### Requirement: Current input and output resolution
`AudioIOState` SHALL provide a `current_input` property that returns the input whose `index` field equals `input_index`, falling back to the entry at list position `input_index` when no input has a matching `index` field. It SHALL provide a `current_output` property that returns the entry at list position `output_index`, because output entries have no `index` field. Both SHALL return `None` when nothing matches or the index is negative.

#### Scenario: Resolve current input by index field
- **WHEN** `input_index == 1` and `inputs` is `[AudioInput(tag="USB", index=1), AudioInput(tag="XMOS", index=0)]`
- **THEN** `current_input.tag == "USB"`

#### Scenario: Fall back to list position
- **WHEN** `input_index == 1` and no input has `index == 1`, but `inputs[1].tag == "USB"`
- **THEN** `current_input.tag == "USB"`

#### Scenario: Resolve current output
- **WHEN** `output_index == 3` and `outputs[3].tag == "HDMI"`
- **THEN** `current_output.tag == "HDMI"`

#### Scenario: Out-of-range index
- **WHEN** `input_index == -1`
- **THEN** `current_input is None`

### Requirement: Set input source
The client SHALL provide `set_input(tag)` calling `GET /ZidooMusicControl/v2/setInputList?tag=<tag>` and returning the `AudioIOState` parsed from the response.

#### Scenario: Select internal player
- **WHEN** `set_input("XMOS")` is called
- **THEN** the request query is `tag=XMOS` and an `AudioIOState` is returned

### Requirement: Set output port
The client SHALL provide `set_output(tag)` calling `GET /ZidooMusicControl/v2/setOutInputList?tag=<tag>` and returning the `AudioIOState` parsed from the response.

#### Scenario: Select XLR output
- **WHEN** `set_output("XLR")` is called
- **THEN** the request path is `/ZidooMusicControl/v2/setOutInputList`, the query is `tag=XLR`, and the returned state is parsed from the response body

### Requirement: Accept model or tag
`set_input` and `set_output` SHALL accept either a tag string or the corresponding `AudioInput` / `AudioOutput` model (using its `tag`).

#### Scenario: Pass output model
- **WHEN** `set_output(state.outputs[1])` is called where `outputs[1].tag == "RCA"`
- **THEN** the request query is `tag=RCA`
