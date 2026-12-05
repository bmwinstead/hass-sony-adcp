"""Sony ADCP projector integration."""

from __future__ import annotations

from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant

from .adcp import AdcpClient
from .coordinator import SonyAdcpConfigEntry, SonyAdcpCoordinator

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
]


async def async_setup_entry(hass: HomeAssistant, entry: SonyAdcpConfigEntry) -> bool:
    """Set up one projector."""
    client = AdcpClient(entry.data[CONF_HOST], entry.data[CONF_PORT])
    coordinator = SonyAdcpCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SonyAdcpConfigEntry) -> bool:
    """Unload one projector."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
