"""Tests for the package's public surface."""

from __future__ import annotations

from pathlib import Path

import eversolo_api


def test_top_level_imports() -> None:
    from eversolo_api import (  # noqa: F401
        DeviceInfo,
        EversoloClient,
        EversoloError,
        Key,
        LoopMode,
        send_magic_packet,
    )


def test_all_exports_resolve() -> None:
    for name in eversolo_api.__all__:
        assert hasattr(eversolo_api, name), name


def test_py_typed_marker_present() -> None:
    assert (Path(eversolo_api.__file__).parent / "py.typed").exists()


def test_exception_hierarchy() -> None:
    for exc in (
        eversolo_api.EversoloConnectionError,
        eversolo_api.EversoloTimeoutError,
        eversolo_api.EversoloResponseError,
    ):
        assert issubclass(exc, eversolo_api.EversoloError)


def test_version_matches_metadata() -> None:
    from importlib.metadata import version

    assert eversolo_api.__version__ == version("eversolo-api")
    assert eversolo_api.__version__.count(".") >= 2
