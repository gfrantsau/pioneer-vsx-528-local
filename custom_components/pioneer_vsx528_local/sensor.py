"""Sensor entities for Pioneer VSX-528."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinator import PioneerCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities,
) -> None:
    """Set up Pioneer sensors."""
    runtime, coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            ReceiverModelSensor(runtime, coordinator),
            SoftwareVersionSensor(runtime, coordinator),
            MacAddressSensor(runtime, coordinator),
        ]
    )


class PioneerSensor(CoordinatorEntity, SensorEntity):
    """Base Pioneer sensor."""

    _attr_has_entity_name = True

    def __init__(self, runtime, coordinator, name: str, suffix: str) -> None:
        super().__init__(coordinator)
        self._runtime = runtime
        self._pioneer = runtime.pioneer
        self._attr_name = name
        self._attr_unique_id = f"{runtime.name}_{suffix}".lower()

    @property
    def device_info(self) -> DeviceInfo:
        """Return shared Pioneer device information."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._runtime.entry_id)},
            manufacturer=MANUFACTURER,
            model=self._pioneer.properties.amp.get("model"),
            sw_version=self._pioneer.properties.amp.get("software_version"),
            name=self._runtime.name,
        )

    @property
    def available(self) -> bool:
        """Return whether AVR and this value are available."""
        return self._pioneer.available and self.native_value is not None


class ReceiverModelSensor(PioneerSensor):
    """AVR model sensor."""

    def __init__(self, runtime, coordinator) -> None:
        super().__init__(runtime, coordinator, "Model", "model")

    @property
    def native_value(self) -> str | None:
        """Return model."""
        return self._pioneer.properties.amp.get("model")


class SoftwareVersionSensor(PioneerSensor):
    """Firmware version sensor."""

    def __init__(self, runtime, coordinator) -> None:
        super().__init__(runtime, coordinator, "Software version", "software_version")

    @property
    def native_value(self) -> str | None:
        """Return firmware version."""
        return self._pioneer.properties.amp.get("software_version")


class MacAddressSensor(PioneerSensor):
    """MAC address sensor."""

    def __init__(self, runtime, coordinator) -> None:
        super().__init__(runtime, coordinator, "MAC address", "mac_address")

    @property
    def native_value(self) -> str | None:
        """Return MAC address."""
        return self._pioneer.properties.amp.get("mac_addr")
