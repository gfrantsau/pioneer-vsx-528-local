"""Config flow for Pioneer VSX-528 Local."""

from __future__ import annotations

import voluptuous as vol

from aiopioneer import PioneerAVR
from aiopioneer.exceptions import AVRConnectError

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector

from .const import (
    CONF_HOST,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_TIMEOUT,
    DEFAULT_NAME,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DOMAIN,
    MODEL_PREFIX,
)


class PioneerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a Pioneer VSX-528 config flow."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None) -> FlowResult:
        """Handle the user setup step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input[CONF_PORT]

            try:
                pioneer = PioneerAVR(
                    host=host,
                    port=port,
                    timeout=DEFAULT_TIMEOUT,
                    scan_interval=DEFAULT_SCAN_INTERVAL,
                )
                await pioneer.connect(reconnect=False)
                model = pioneer.properties.amp.get("model")
                await pioneer.shutdown()
            except AVRConnectError:
                errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "cannot_connect"
            else:
                if not model or not str(model).upper().startswith(MODEL_PREFIX):
                    errors["base"] = "not_vsx528"
                else:
                    await self.async_set_unique_id(f"{host}:{port}")
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=user_input["name"],
                        data={
                            "name": user_input["name"],
                            CONF_HOST: host,
                            CONF_PORT: port,
                            CONF_TIMEOUT: user_input[CONF_TIMEOUT],
                            CONF_SCAN_INTERVAL: user_input[CONF_SCAN_INTERVAL],
                            "model": str(model),
                        },
                    )

        schema = vol.Schema(
            {
                vol.Required("name", default=DEFAULT_NAME): str,
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT, default=DEFAULT_PORT): vol.All(
                    selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=1,
                            max=65535,
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Coerce(int),
                ),
                vol.Required(CONF_TIMEOUT, default=DEFAULT_TIMEOUT): vol.All(
                    selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=0.5,
                            max=10,
                            step=0.5,
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Coerce(float),
                ),
                vol.Required(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): vol.All(
                    selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=10,
                            max=3600,
                            step=5,
                            unit_of_measurement="s",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Coerce(int),
                ),
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )
