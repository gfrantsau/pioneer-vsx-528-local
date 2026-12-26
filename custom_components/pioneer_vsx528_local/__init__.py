"""Pioneer VSX-528 Local integration."""

from __future__ import annotations

import logging

from aiopioneer import PioneerAVR
from aiopioneer.const import Zone
from aiopioneer.exceptions import AVRConnectError

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import device_registry as dr

from .const import (
    CONF_HOST,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_TIMEOUT,
    DOMAIN,
    MANUFACTURER,
    MODEL_PREFIX,
    PLATFORMS,
    VSX_528_SOURCES,
    PioneerData,
)
from .coordinator import PioneerCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a Pioneer VSX-528 entry."""
    host = entry.data[CONF_HOST]
    port = entry.data[CONF_PORT]
    timeout = entry.data.get(CONF_TIMEOUT, 2.0)
    scan_interval = entry.data.get(CONF_SCAN_INTERVAL, 30)

    pioneer = PioneerAVR(
        host=host,
        port=port,
        timeout=timeout,
        scan_interval=scan_interval,
    )

    try:
        await pioneer.connect()
        model = pioneer.properties.amp.get("model")
        if not model or not str(model).upper().startswith(MODEL_PREFIX):
            raise ConfigEntryNotReady(
                f"Connected device is not a {MODEL_PREFIX}: {model or 'unknown'}"
            )
        await pioneer.query_zones()
        if Zone.Z1 not in pioneer.properties.zones:
            raise ConfigEntryNotReady("Main Zone was not discovered")
        pioneer.properties.set_source_dict(VSX_528_SOURCES)
        await pioneer.query_device_info()
        if pioneer.properties.power.get(Zone.Z1):
            await pioneer.send_command(
                "query_listening_mode",
                zone=Zone.Z1,
                ignore_error=True,
            )
        for zone in pioneer.properties.zones:
            await pioneer.send_command(
                "query_mute",
                zone=zone,
                ignore_error=True,
                wait_for_response=False,
            )
            await pioneer.send_command(
                "query_source",
                zone=zone,
                ignore_error=True,
                wait_for_response=False,
            )
    except AVRConnectError as err:
        await pioneer.shutdown()
        raise ConfigEntryNotReady(
            f"Unable to connect to Pioneer VSX-528: {err}"
        ) from err
    except Exception:
        await pioneer.shutdown()
        raise

    name = entry.data.get("name") or f"{MANUFACTURER} {model}"
    runtime = PioneerData(pioneer=pioneer, name=name, entry_id=entry.entry_id)
    coordinator = PioneerCoordinator(hass, pioneer)

    for zone in pioneer.properties.zones:
        pioneer.set_zone_callback(zone, coordinator.notify)
    pioneer.set_zone_callback(Zone.ALL, coordinator.notify)

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = (runtime, coordinator)

    device_registry = dr.async_get(hass)
    mac = pioneer.properties.amp.get("mac_addr")
    connections = {(dr.CONNECTION_NETWORK_MAC, mac)} if mac else set()
    device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
        connections=connections,
        manufacturer=MANUFACTURER,
        name=name,
        model=model,
        sw_version=pioneer.properties.amp.get("software_version"),
        configuration_url=f"http://{host}",
    )
    _LOGGER.debug("Registered Pioneer device %s", device.id)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Pioneer VSX-528 entry."""
    data = hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    if data is None:
        return True

    runtime, _coordinator = data
    for zone in runtime.pioneer.properties.zones:
        runtime.pioneer.set_zone_callback(zone)
    runtime.pioneer.set_zone_callback(Zone.ALL)
    await runtime.pioneer.shutdown()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
