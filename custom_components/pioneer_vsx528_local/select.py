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
    entities = []

    for zone in runtime.pioneer.properties.zones:
        entities.append(InputSourceSelect(runtime, coordinator, zone))

    if Zone.Z1 in runtime.pioneer.properties.zones:
        entities.append(ListeningModeSelect(runtime, coordinator))

    async_add_entities(entities)


class PioneerSelectBase(CoordinatorEntity, SelectEntity):
    """Base Pioneer select entity."""

    _attr_has_entity_name = True

    def __init__(
        self,
        runtime,
        coordinator: PioneerCoordinator,
        name: str,
        unique_suffix: str,
    ) -> None:
        super().__init__(coordinator)
        self._runtime = runtime
        self._pioneer = runtime.pioneer
        self._attr_name = name
        self._attr_unique_id = f"{runtime.name}_{unique_suffix}".lower()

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
        return self._pioneer.available


class InputSourceSelect(PioneerSelectBase):
    """Input source selector for a Pioneer zone."""

    def __init__(
        self,
        runtime,
        coordinator: PioneerCoordinator,
        zone: Zone,
    ) -> None:
        super().__init__(
            runtime,
            coordinator,
            f"{zone.full_name} input",
            f"{zone.value}_input_source",
        )
        self._zone = zone

    @property
    def options(self) -> list[str]:
        """Return input sources supported by the zone."""
        return list(self._pioneer.properties.get_source_dict(self._zone).values())

    @property
    def current_option(self) -> str | None:
        """Return current input source."""
        source_id = self._pioneer.properties.source_id.get(self._zone)
        if source_id is None:
            return None
        return self._pioneer.properties.get_source_name(source_id)

    async def async_select_option(self, option: str) -> None:
        """Select an input source."""
        source_map = self._pioneer.properties.get_source_dict(self._zone)
        source_id = next(
            (value for value, name in source_map.items() if name == option),
            None,
        )
        if source_id is None:
            raise ValueError(f"Unknown input source: {option}")
        await self._pioneer.select_source(source_id, self._zone)


class ListeningModeSelect(PioneerSelectBase):
    """Write-only listening mode selector for Main Zone."""

    def __init__(self, runtime, coordinator: PioneerCoordinator) -> None:
        super().__init__(
            runtime,
            coordinator,
            "Listening mode",
            "listening_mode",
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
        """Return the last mode selected through Home Assistant."""
        return self._runtime.last_listening_mode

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
