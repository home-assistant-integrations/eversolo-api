"""Exceptions raised by the Eversolo client."""

from __future__ import annotations


class EversoloError(Exception):
    """Base class for all Eversolo errors."""


class EversoloConnectionError(EversoloError):
    """The device could not be reached."""


class EversoloTimeoutError(EversoloError):
    """The device did not answer within the configured timeout."""


class EversoloResponseError(EversoloError):
    """The device answered with an error or an unparseable body."""

    def __init__(
        self,
        message: str,
        *,
        http_status: int | None = None,
        device_status: int | None = None,
        device_message: str | None = None,
        body: str | None = None,
    ) -> None:
        super().__init__(message)
        self.http_status = http_status
        self.device_status = device_status
        self.device_message = device_message
        self.body = body
