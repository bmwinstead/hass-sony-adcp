"""Config flow for the Sony ADCP integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_PORT

from .adcp import DEFAULT_PORT, AdcpClient, AdcpError
from .const import DOMAIN, MODEL


class SonyAdcpConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ask for host and port. Check them with `power_status ?`."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input[CONF_PORT]
            await self.async_set_unique_id(host.lower())
            self._abort_if_unique_id_configured()
            try:
                await AdcpClient(host, port).query("power_status")
            except AdcpError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title=f"{MODEL} ({host})",
                    data={CONF_HOST: host, CONF_PORT: port},
                )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_HOST, default=(user_input or {}).get(CONF_HOST, "")
                    ): str,
                    vol.Required(CONF_PORT, default=DEFAULT_PORT): vol.All(
                        vol.Coerce(int), vol.Range(min=1, max=65535)
                    ),
                }
            ),
            errors=errors,
        )
