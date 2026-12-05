"""Fake ADCP server and shared fixtures."""

from __future__ import annotations

import asyncio
import socket
from collections.abc import AsyncIterator

import pytest


class FakeProjector:
    """In-process ADCP server. `replies` maps a command line to a reply."""

    def __init__(self) -> None:
        self.replies: dict[str, str] = {
            "power_status ?": '"on"',
            "input ?": '"hdmi1"',
            "picture_mode ?": '"cinema_film1"',
            "aspect ?": '"normal"',
            "timer ?": '[{"light_src": 1234}]',
            "error ?": '["no_err"]',
            "signal ?": '"3840x2160/24p"',
        }
        self.received: list[str] = []
        self.port = 0
        self._server: asyncio.Server | None = None

    async def _handle(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        writer.write(b"NOKEY\r\n")
        await writer.drain()
        while line := await reader.readline():
            command = line.decode().strip()
            self.received.append(command)
            writer.write(self.replies.get(command, "err_cmd").encode() + b"\r\n")
            await writer.drain()
        writer.close()

    async def start(self) -> None:
        self._server = await asyncio.start_server(self._handle, "127.0.0.1", 0)
        self.port = self._server.sockets[0].getsockname()[1]

    async def stop(self) -> None:
        self._server.close()
        await self._server.wait_closed()


@pytest.fixture
async def projector() -> AsyncIterator[FakeProjector]:
    fake = FakeProjector()
    await fake.start()
    yield fake
    await fake.stop()


@pytest.fixture
def closed_port() -> int:
    """A local port with no listener, so connections are refused."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(autouse=True)
def _enable_custom_integrations(enable_custom_integrations, socket_enabled):
    return
