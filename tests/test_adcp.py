"""Protocol tests. No Home Assistant needed."""

import pytest

from custom_components.sony_adcp.adcp import (
    AdcpClient,
    AdcpConnectionError,
    AdcpError,
    active_errors,
    build_command,
    light_source_hours,
    parse_reply,
)

from .conftest import FakeProjector


def test_build_query_and_set() -> None:
    assert build_command("power_status") == b"power_status ?\r\n"
    assert build_command("input", "hdmi1") == b'input "hdmi1"\r\n'


@pytest.mark.parametrize("bad", ['x" ; power "off', "HDMI1", "a b", "", "a\r\nb"])
def test_build_rejects_injection(bad: str) -> None:
    with pytest.raises(ValueError):
        build_command("input", bad)
    with pytest.raises(ValueError):
        build_command(bad)


def test_parse_reply() -> None:
    assert parse_reply(b'"on"\r\n') == "on"
    assert parse_reply(b"err_inactive\r\n") is None
    timer = parse_reply(b'[{"light_src": 1234}]\r\n')
    assert light_source_hours(timer) == 1234
    assert light_source_hours(None) is None
    with pytest.raises(AdcpError):
        parse_reply(b"garbage")


def test_active_errors() -> None:
    assert active_errors(parse_reply(b'["no_err"]')) == []
    assert active_errors(parse_reply(b'["err_power","err_fan"]')) == [
        "err_power",
        "err_fan",
    ]
    assert active_errors("err_temp") == ["err_temp"]
    assert active_errors(parse_reply(b"err_inactive")) is None
    assert active_errors({"x": 1}) is None


async def test_query(projector: FakeProjector) -> None:
    client = AdcpClient("127.0.0.1", projector.port)
    result = await client.query("power_status", "timer")
    assert result == {"power_status": "on", "timer": [{"light_src": 1234}]}
    assert projector.received == ["power_status ?", "timer ?"]


async def test_query_err_is_none(projector: FakeProjector) -> None:
    projector.replies["timer ?"] = "err_inactive"
    result = await AdcpClient("127.0.0.1", projector.port).query("timer")
    assert result == {"timer": None}


async def test_set_ok(projector: FakeProjector) -> None:
    projector.replies['picture_mode "game"'] = "ok"
    await AdcpClient("127.0.0.1", projector.port).set("picture_mode", "game")
    assert projector.received == ['picture_mode "game"']


async def test_set_error(projector: FakeProjector) -> None:
    projector.replies['aspect "squeeze"'] = "err_inactive"
    with pytest.raises(AdcpError):
        await AdcpClient("127.0.0.1", projector.port).set("aspect", "squeeze")


async def test_connection_refused(closed_port: int) -> None:
    with pytest.raises(AdcpConnectionError):
        await AdcpClient("127.0.0.1", closed_port).query("power_status")
