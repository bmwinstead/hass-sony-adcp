"""Input, picture mode and aspect selects."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import ASPECTS, INPUTS, PICTURE_MODES
from .coordinator import SonyAdcpConfigEntry, SonyAdcpCoordinator
from .entity import SonyAdcpEntity

# key is both the ADCP command name and the translation key
SELECTS = {"input": INPUTS, "picture_mode": PICTURE_MODES, "aspect": ASPECTS}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SonyAdcpConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities(
        SonyAdcpSelect(entry.runtime_data, key, options)
        for key, options in SELECTS.items()
    )


class SonyAdcpSelect(SonyAdcpEntity, SelectEntity):
    """Select that works only while the projector is on."""

    def __init__(
        self, coordinator: SonyAdcpCoordinator, key: str, options: list[str]
    ) -> None:
        super().__init__(coordinator, key)
        self._key = key
        self._attr_options = options

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.data["power_status"] == "on"

    @property
    def current_option(self) -> str | None:
        value = self.coordinator.data[self._key]
        return value if value in self.options else None

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set(self._key, option)
