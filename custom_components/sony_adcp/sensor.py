"""Light source hours sensor."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import SonyAdcpConfigEntry
from .entity import SonyAdcpEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SonyAdcpConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [
            LightSourceHours(coordinator, "light_source_hours"),
            ErrorStatus(coordinator, "error"),
            InputSignal(coordinator, "input_signal"),
        ]
    )


class LightSourceHours(SonyAdcpEntity, SensorEntity):
    """Hours of use of the light source. Unknown while the projector is off."""

    _attr_device_class = SensorDeviceClass.DURATION
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfTime.HOURS
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self) -> int | None:
        return self.coordinator.data["light_hours"]


class ErrorStatus(SonyAdcpEntity, SensorEntity):
    """`none`, or the active error names joined by commas."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self) -> str | None:
        errors = self.coordinator.data["errors"]
        return None if errors is None else ",".join(errors) or "none"


class InputSignal(SonyAdcpEntity, SensorEntity):
    """Input signal, for example `3840x2160/24p`. Only available while on."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.data["power_status"] == "on"

    @property
    def native_value(self) -> str | None:
        signal = self.coordinator.data["signal"]
        return signal if isinstance(signal, str) else None
