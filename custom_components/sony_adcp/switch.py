"""Power switch."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import POWER_ON_STATES
from .coordinator import SonyAdcpConfigEntry
from .entity import SonyAdcpEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SonyAdcpConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([PowerSwitch(entry.runtime_data, "power")])


class PowerSwitch(SonyAdcpEntity, SwitchEntity):
    """On for `startup` and `on`. Off for standby and cooling states."""

    @property
    def is_on(self) -> bool | None:
        status = self.coordinator.data["power_status"]
        return None if status is None else status in POWER_ON_STATES

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set("power", "on")

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set("power", "off")
