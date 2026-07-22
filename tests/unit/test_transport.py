"""Tests for transport client."""

import pytest

from uac.transport.exception import (
    TransportError,
    TransportConnectionError,
    TransportRequestError,
)


def test_transport_exceptions_inherit():
    """Test exception hierarchy."""
    assert issubclass(TransportConnectionError, TransportError)
    assert issubclass(TransportRequestError, TransportError)


def test_transport_exception_message():
    """Test exception messages."""
    exc = TransportConnectionError("Connection refused")
    assert str(exc) == "Connection refused"


def test_transport_request_error_message():
    """Test request error message."""
    exc = TransportRequestError("404 Not Found")
    assert "404" in str(exc)
