"""Coordinator for the Sony ADCP integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .adcp import AdcpClient, AdcpError, light_source_hours
from .const import DOMAIN, QUERIES, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)

type SonyAdcpConfigEntry = ConfigEntry[SonyAdcpCoordinator]


class SonyAdcpCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Poll the projector. Data keys: the query names plus `light_hours`."""

    config_entry: SonyAdcpConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: SonyAdcpConfigEntry, client: AdcpClient
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {client.host}",
            update_interval=SCAN_INTERVAL,
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            data = await self.client.query(*QUERIES)
        except AdcpError as err:
            raise UpdateFailed(str(err)) from err
        data["light_hours"] = light_source_hours(data.pop("timer"))
        return data

    async def async_set(self, name: str, value: str) -> None:
        """Send a set command, then refresh."""
        try:
            await self.client.set(name, value)
        except AdcpError as err:
            raise HomeAssistantError(str(err)) from err
        await self.async_request_refresh()
