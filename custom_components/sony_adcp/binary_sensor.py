"""Problem and cooling binary sensors."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import COOLING_STATES
from .coordinator import SonyAdcpConfigEntry
from .entity import SonyAdcpEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SonyAdcpConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [Problem(coordinator, "problem"), Cooling(coordinator, "cooling")]
    )


class Problem(SonyAdcpEntity, BinarySensorEntity):
    """On when the projector reports any error. Unknown if it does not answer."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        errors = self.coordinator.data["errors"]
        return None if errors is None else bool(errors)


class Cooling(SonyAdcpEntity, BinarySensorEntity):
    """On while the projector cools down after power off."""

    @property
    def is_on(self) -> bool | None:
        status = self.coordinator.data["power_status"]
        return None if status is None else status in COOLING_STATES
