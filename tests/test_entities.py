"""Set up the entry against the fake projector and check the entities."""

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.sony_adcp.const import DOMAIN

from .conftest import FakeProjector


async def _setup(hass: HomeAssistant, projector: FakeProjector) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="127.0.0.1",
        title="VPL-VW295ES (127.0.0.1)",
        data={"host": "127.0.0.1", "port": projector.port},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _entity_id(hass: HomeAssistant, entry: MockConfigEntry, platform: str, key: str):
    return er.async_get(hass).async_get_entity_id(
        platform, DOMAIN, f"{entry.entry_id}_{key}"
    )


async def test_entities_and_select(
    hass: HomeAssistant, projector: FakeProjector
) -> None:
    entry = await _setup(hass, projector)

    power = _entity_id(hass, entry, "switch", "power")
    assert hass.states.get(power).state == "on"
    mode = _entity_id(hass, entry, "select", "picture_mode")
    assert hass.states.get(mode).state == "cinema_film1"
    hours = _entity_id(hass, entry, "sensor", "light_source_hours")
    assert hass.states.get(hours).state == "1234"
    error = _entity_id(hass, entry, "sensor", "error")
    assert hass.states.get(error).state == "none"
    signal = _entity_id(hass, entry, "sensor", "input_signal")
    assert hass.states.get(signal).state == "3840x2160/24p"
    problem = _entity_id(hass, entry, "binary_sensor", "problem")
    assert hass.states.get(problem).state == "off"
    cooling = _entity_id(hass, entry, "binary_sensor", "cooling")
    assert hass.states.get(cooling).state == "off"
    registry = er.async_get(hass)
    for entity_id in (error, signal, problem):
        assert registry.async_get(entity_id).entity_category == "diagnostic"
    assert hass.states.get(problem).attributes["device_class"] == "problem"

    projector.replies['picture_mode "game"'] = "ok"
    projector.replies["picture_mode ?"] = '"game"'
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": mode, "option": "game"},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert 'picture_mode "game"' in projector.received
    assert hass.states.get(mode).state == "game"
    await hass.config_entries.async_unload(entry.entry_id)


async def test_standby(hass: HomeAssistant, projector: FakeProjector) -> None:
    projector.replies.update(
        {
            "power_status ?": '"standby"',
            "input ?": "err_inactive",
            "picture_mode ?": "err_inactive",
            "aspect ?": "err_inactive",
            "timer ?": "err_inactive",
            "signal ?": "err_inactive",
        }
    )
    entry = await _setup(hass, projector)

    assert hass.states.get(_entity_id(hass, entry, "switch", "power")).state == "off"
    assert (
        hass.states.get(_entity_id(hass, entry, "select", "input")).state
        == "unavailable"
    )
    hours = _entity_id(hass, entry, "sensor", "light_source_hours")
    assert hass.states.get(hours).state == "unknown"
    signal = _entity_id(hass, entry, "sensor", "input_signal")
    assert hass.states.get(signal).state == "unavailable"
    cooling = _entity_id(hass, entry, "binary_sensor", "cooling")
    assert hass.states.get(cooling).state == "off"
    await hass.config_entries.async_unload(entry.entry_id)


async def test_refused_set_raises_ha_error(
    hass: HomeAssistant, projector: FakeProjector
) -> None:
    entry = await _setup(hass, projector)
    mode = _entity_id(hass, entry, "select", "picture_mode")
    projector.replies['picture_mode "game"'] = "err_inactive"
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            "select",
            "select_option",
            {"entity_id": mode, "option": "game"},
            blocking=True,
        )
    await hass.config_entries.async_unload(entry.entry_id)


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        ("cooling1", "on"),
        ("cooling2", "on"),
        ("saving_cooling1", "on"),
        ("saving_cooling2", "on"),
        ("on", "off"),
        ("standby", "off"),
    ],
)
async def test_cooling(
    hass: HomeAssistant, projector: FakeProjector, status: str, expected: str
) -> None:
    projector.replies["power_status ?"] = f'"{status}"'
    entry = await _setup(hass, projector)
    cooling = _entity_id(hass, entry, "binary_sensor", "cooling")
    assert hass.states.get(cooling).state == expected
    await hass.config_entries.async_unload(entry.entry_id)


async def test_errors_reported(hass: HomeAssistant, projector: FakeProjector) -> None:
    projector.replies["error ?"] = '["err_power","err_fan"]'
    entry = await _setup(hass, projector)
    error = _entity_id(hass, entry, "sensor", "error")
    assert hass.states.get(error).state == "err_power,err_fan"
    problem = _entity_id(hass, entry, "binary_sensor", "problem")
    assert hass.states.get(problem).state == "on"
    await hass.config_entries.async_unload(entry.entry_id)


async def test_optional_query_err_keeps_other_values(
    hass: HomeAssistant, projector: FakeProjector
) -> None:
    projector.replies["error ?"] = "err_cmd"
    projector.replies["signal ?"] = "err_cmd"
    entry = await _setup(hass, projector)
    assert hass.states.get(_entity_id(hass, entry, "sensor", "error")).state == (
        "unknown"
    )
    problem = _entity_id(hass, entry, "binary_sensor", "problem")
    assert hass.states.get(problem).state == "unknown"
    signal = _entity_id(hass, entry, "sensor", "input_signal")
    assert hass.states.get(signal).state == "unknown"
    assert hass.states.get(_entity_id(hass, entry, "switch", "power")).state == "on"
    mode = _entity_id(hass, entry, "select", "picture_mode")
    assert hass.states.get(mode).state == "cinema_film1"
    hours = _entity_id(hass, entry, "sensor", "light_source_hours")
    assert hass.states.get(hours).state == "1234"
    await hass.config_entries.async_unload(entry.entry_id)
