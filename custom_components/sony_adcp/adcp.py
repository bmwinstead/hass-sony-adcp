"""Pure ADCP client for Sony projectors. No Home Assistant imports."""

from __future__ import annotations

import asyncio
import json
import re
from typing import Any

DEFAULT_PORT = 53595
DEFAULT_TIMEOUT = 5.0
_TOKEN = re.compile(r"[a-z0-9_]+")


class AdcpError(Exception):
    """The projector refused a command or sent a reply we cannot read."""


class AdcpConnectionError(AdcpError):
    """The projector did not accept the connection or did not answer."""


def build_command(name: str, value: str | None = None) -> bytes:
    """Build a query (value None) or a set command, ended with CRLF."""
    if not _TOKEN.fullmatch(name):
        raise ValueError(f"invalid ADCP command name: {name!r}")
    if value is None:
        return f"{name} ?\r\n".encode("ascii")
    if not _TOKEN.fullmatch(value):
        raise ValueError(f"invalid ADCP value: {value!r}")
    return f'{name} "{value}"\r\n'.encode("ascii")


def parse_reply(raw: bytes | str) -> Any:
    """Parse a query reply. Return None for err_* ("not available now")."""
    text = raw.decode("ascii", "replace") if isinstance(raw, bytes) else raw
    text = text.strip()
    if text.startswith("err_"):
        return None
    try:
        return json.loads(text)
    except ValueError as err:
        raise AdcpError(f"unreadable ADCP reply: {text!r}") from err


def light_source_hours(timer: Any) -> int | None:
    """Get light source hours from a `timer ?` reply like [{"light_src": 1}]."""
    if isinstance(timer, list):
        for item in timer:
            if isinstance(item, dict) and isinstance(item.get("light_src"), int):
                return item["light_src"]
    return None


def active_errors(reply: Any) -> list[str] | None:
    """Get error names from an `error ?` reply like ["err_power","err_fan"].

    The Sony command list says the reply is a JSON array and `no_err` means none.
    Return [] for no error and None when the reply is missing or unreadable.
    """
    if isinstance(reply, str):
        reply = [reply]
    if not isinstance(reply, list) or not all(isinstance(e, str) for e in reply):
        return None
    return [e for e in reply if e != "no_err"]


class AdcpClient:
    """ADCP client. One connection per call. A lock serializes all calls."""

    def __init__(
        self, host: str, port: int = DEFAULT_PORT, timeout: float = DEFAULT_TIMEOUT
    ) -> None:
        self.host = host
        self.port = port
        self._timeout = timeout
        self._lock = asyncio.Lock()

    async def _exchange(self, commands: list[bytes]) -> list[bytes]:
        """Connect, drop the banner, send each command, read one reply each."""
        async with self._lock:
            writer = None
            try:
                async with asyncio.timeout(self._timeout * (len(commands) + 1)):
                    reader, writer = await asyncio.open_connection(self.host, self.port)
                    await reader.read(256)  # banner (NOKEY)
                    replies = []
                    for command in commands:
                        writer.write(command)
                        await writer.drain()
                        replies.append(await reader.read(256))
                    return replies
            except (OSError, TimeoutError) as err:
                raise AdcpConnectionError(
                    f"cannot talk to {self.host}:{self.port}: {err!r}"
                ) from err
            finally:
                if writer is not None:
                    writer.close()
                    try:
                        await writer.wait_closed()
                    except OSError:
                        pass

    async def query(self, *names: str) -> dict[str, Any]:
        """Run queries on one connection. Return {name: value or None}."""
        replies = await self._exchange([build_command(n) for n in names])
        return {n: parse_reply(r) for n, r in zip(names, replies, strict=True)}

    async def set(self, name: str, value: str) -> None:
        """Send a set command. Raise AdcpError unless the reply is `ok`."""
        (reply,) = await self._exchange([build_command(name, value)])
        if reply.decode("ascii", "replace").strip() != "ok":
            raise AdcpError(f"{name} {value!r} refused: {reply!r}")
