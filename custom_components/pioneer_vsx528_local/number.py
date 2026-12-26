"""Number entities for Pioneer VSX-528."""

from __future__ import annotations

from aiopioneer.const import TunerBand

from homeassistant.components.number import NumberEntity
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
    """Set up Pioneer number entities."""
    runtime, coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([FMFrequencyNumber(runtime, coordinator)])


class FMFrequencyNumber(CoordinatorEntity, NumberEntity):
    """FM tuner frequency."""

    _attr_has_entity_name = True
    _attr_name = "FM frequency"
    _attr_native_min_value = 87.5
    _attr_native_max_value = 108.0
    _attr_native_step = 0.1
    _attr_native_unit_of_measurement = "MHz"
    _attr_mode = "box"

    def __init__(self, runtime, coordinator: PioneerCoordinator) -> None:
        super().__init__(coordinator)
        self._runtime = runtime
        self._pioneer = runtime.pioneer
        self._attr_unique_id = f"{runtime.name}_fm_frequency".lower()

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
        """Return whether the tuner is the active source."""
        source_id = self._pioneer.properties.source_id.get(TunerBand.FM and __import__("aiopioneer.const", fromlist=["Zone"]).Zone.Z1)
        source_name = (
            self._pioneer.properties.get_source_name(source_id)
            if source_id is not None
            else None
        )
        return self._pioneer.available and source_name == "Tuner"

    @property
    def native_value(self) -> float | None:
        """Return current FM frequency."""
        value = self._pioneer.properties.tuner.get("frequency")
        return float(value) if value is not None else None

    async def async_set_native_value(self, value: float) -> None:
        """Set FM frequency."""
        await self._pioneer.set_tuner_frequency(TunerBand.FM, float(value))
