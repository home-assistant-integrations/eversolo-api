"""Tests for audio input/output routing endpoints."""

from __future__ import annotations

import pytest

from eversolo_api import AudioInput, AudioOutput, EversoloClient
from eversolo_api.const import PATH_IO_LIST, PATH_SET_INPUT, PATH_SET_OUTPUT

from .conftest import FakeDevice, Stub, last_query, last_url, load_fixture


async def test_get_audio_io(client: EversoloClient, stub: Stub) -> None:
    stub(PATH_IO_LIST, load_fixture("get_input_and_output_list.json"))
    state = await client.get_audio_io()
    assert state.inputs[0].tag == "XMOS"
    assert len(state.outputs) == 7
    assert state.current_output is not None
    assert state.current_output.tag == "HDMI"


async def test_set_input(client: EversoloClient, stub: Stub, device: FakeDevice) -> None:
    stub(PATH_SET_INPUT, load_fixture("get_input_and_output_list.json"))
    state = await client.set_input("XMOS")
    assert last_url(device).path == PATH_SET_INPUT
    assert last_query(device) == {"tag": "XMOS"}
    assert state.inputs[0].tag == "XMOS"


async def test_set_output_parses_response(
    client: EversoloClient, stub: Stub, device: FakeDevice
) -> None:
    payload = load_fixture("get_input_and_output_list.json")
    payload["outputIndex"] = 0
    payload["outputInfo"]["title"] = "XLR/RCA output"
    stub(PATH_SET_OUTPUT, payload)
    state = await client.set_output("XLR")
    assert last_url(device).path == "/ZidooMusicControl/v2/setOutInputList"
    assert last_query(device) == {"tag": "XLR"}
    assert state.output_index == 0
    assert state.current_output is not None
    assert state.current_output.tag == "XLR"
    assert state.output_info is not None
    assert state.output_info.title == "XLR/RCA output"


async def test_set_output_accepts_model(
    client: EversoloClient, stub: Stub, device: FakeDevice
) -> None:
    stub(PATH_IO_LIST, load_fixture("get_input_and_output_list.json"))
    stub(PATH_SET_OUTPUT, load_fixture("get_input_and_output_list.json"))
    state = await client.get_audio_io()
    await client.set_output(state.outputs[1])
    assert last_query(device) == {"tag": "RCA"}


async def test_set_input_accepts_model(
    client: EversoloClient, stub: Stub, device: FakeDevice
) -> None:
    stub(PATH_SET_INPUT, {"status": 200})
    await client.set_input(AudioInput(tag="USB"))
    assert last_query(device) == {"tag": "USB"}


async def test_model_without_tag_rejected(client: EversoloClient) -> None:
    with pytest.raises(ValueError, match="no tag"):
        await client.set_output(AudioOutput(name="nameless"))
