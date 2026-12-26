"""Select entities for Pioneer VSX-528."""

from __future__ import annotations

from aiopioneer.const import Zone

from homeassistant.components.select import SelectEntity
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
    """Set up Pioneer select entities."""
    runtime, coordinator = hass.data[DOMAIN][entry.entry_id]
    if Zone.Z1 in runtime.pioneer.properties.zones:
        async_add_entities([ListeningModeSelect(runtime, coordinator)])


class ListeningModeSelect(CoordinatorEntity, SelectEntity):
    """Listening mode selector for Main Zone."""

    _attr_has_entity_name = True
    _attr_name = "Listening mode"

    def __init__(self, runtime, coordinator: PioneerCoordinator) -> None:
        super().__init__(coordinator)
        self._runtime = runtime
        self._pioneer = runtime.pioneer
        self._attr_unique_id = f"{runtime.name}_listening_mode".lower()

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
        """Return availability."""
        return self._pioneer.available and bool(
            self._pioneer.properties.available_listening_modes
        )

    @property
    def options(self) -> list[str]:
        """Return available listening modes."""
        return list(self._pioneer.properties.available_listening_modes.values())

    @property
    def current_option(self) -> str | None:
        """Return current listening mode."""
        return self._pioneer.properties.listening_mode or self._runtime.last_listening_mode

    async def async_select_option(self, option: str) -> None:
        """Select a listening mode."""
        mode_id = next(
            mode_id
            for mode_id, name in self._pioneer.properties.available_listening_modes.items()
            if name == option
        )
        await self._pioneer.select_listening_mode(mode_id)
        self._runtime.last_listening_mode = option
        self._coordinator.notify()
