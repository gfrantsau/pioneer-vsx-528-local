"""Media player entities for Pioneer VSX-528."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from aiopioneer.const import Zone
from homeassistant.const import ATTR_ENTITY_ID

from homeassistant.components.media_player import (
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_platform
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ATTR_ARGS,
    ATTR_BASS,
    ATTR_COMMAND,
    ATTR_TONE,
    ATTR_TREBLE,
    DOMAIN,
    MANUFACTURER,
    SERVICE_SEND_COMMAND,
    SERVICE_SET_TONE,
)
from .coordinator import PioneerCoordinator

SEND_COMMAND_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_ENTITY_ID): cv.comp_entity_ids,
        vol.Required(ATTR_COMMAND): cv.string,
        vol.Optional(ATTR_ARGS, default=[]): cv.ensure_list,
    }
)
SET_TONE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_ENTITY_ID): cv.comp_entity_ids,
        vol.Optional(ATTR_TONE): vol.Any("ON", "OFF"),
        vol.Optional(ATTR_TREBLE): vol.All(vol.Coerce(int), vol.Range(min=-6, max=6)),
        vol.Optional(ATTR_BASS): vol.All(vol.Coerce(int), vol.Range(min=-6, max=6)),
    }
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities,
) -> None:
    """Set up Pioneer media players."""
    runtime, coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        PioneerZone(runtime, coordinator, zone)
        for zone in runtime.pioneer.properties.zones
    )

    platform = entity_platform.async_get_current_platform()
    platform.async_register_entity_service(
        SERVICE_SEND_COMMAND,
        SEND_COMMAND_SCHEMA,
        "async_send_command",
    )
    platform.async_register_entity_service(
        SERVICE_SET_TONE,
        SET_TONE_SCHEMA,
        "async_set_tone",
    )


class PioneerZone(CoordinatorEntity, MediaPlayerEntity):
    """A Pioneer AVR zone."""

    _attr_has_entity_name = True

    def __init__(
        self, runtime: Any, coordinator: PioneerCoordinator, zone: Zone
    ) -> None:
        super().__init__(coordinator)
        self._runtime = runtime
        self._pioneer = runtime.pioneer
        self._zone = zone
        model = self._pioneer.properties.amp.get("model", "vsx528")
        self._attr_unique_id = f"{model}_{zone.value}_{runtime.entry_id}".lower()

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
    def name(self) -> str:
        """Return zone name."""
        return self._zone.full_name

    @property
    def available(self) -> bool:
        """Return whether the AVR is reachable."""
        return self._pioneer.available

    @property
    def state(self) -> MediaPlayerState:
        """Return current zone power state."""
        value = self._pioneer.properties.power.get(self._zone)
        if value is None:
            return MediaPlayerState.UNKNOWN
        return MediaPlayerState.ON if value else MediaPlayerState.OFF

    @property
    def volume_level(self) -> float | None:
        """Return volume as Home Assistant's 0..1 value."""
        volume = self._pioneer.properties.volume.get(self._zone)
        maximum = self._pioneer.properties.max_volume.get(self._zone)
        if volume is None or not maximum:
            return None
        return max(0.0, min(1.0, volume / maximum))

    @property
    def is_volume_muted(self) -> bool | None:
        """Return mute state."""
        return self._pioneer.properties.mute.get(self._zone)

    @property
    def source(self) -> str | None:
        """Return current input source name."""
        source_id = self._pioneer.properties.source_id.get(self._zone)
        if source_id is None:
            return None
        return self._pioneer.properties.get_source_name(source_id)

    @property
    def source_list(self) -> list[str]:
        """Return available source names for this zone."""
        return list(self._pioneer.properties.get_source_dict(self._zone).values())

    @property
    def supported_features(self) -> MediaPlayerEntityFeature:
        """Return supported media player features."""
        return (
            MediaPlayerEntityFeature.TURN_ON
            | MediaPlayerEntityFeature.TURN_OFF
            | MediaPlayerEntityFeature.VOLUME_SET
            | MediaPlayerEntityFeature.VOLUME_STEP
            | MediaPlayerEntityFeature.VOLUME_MUTE
            | MediaPlayerEntityFeature.SELECT_SOURCE
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return useful Pioneer status attributes."""
        properties = self._pioneer.properties
        return {
            "zone": self._zone.full_name,
            "source_id": properties.source_id.get(self._zone),
            "listening_mode": properties.listening_mode,
            "listening_mode_id": properties.listening_mode_id,
            "volume_db": properties.volume.get(self._zone),
            "max_volume": properties.max_volume.get(self._zone),
        }

    async def async_turn_on(self) -> None:
        """Turn this zone on."""
        await self._pioneer.power_on(self._zone)

    async def async_turn_off(self) -> None:
        """Turn this zone off."""
        await self._pioneer.power_off(self._zone)

    async def async_volume_up(self) -> None:
        """Increase volume."""
        await self._pioneer.volume_up(self._zone)

    async def async_volume_down(self) -> None:
        """Decrease volume."""
        await self._pioneer.volume_down(self._zone)

    async def async_set_volume_level(self, volume: float) -> None:
        """Set volume using the VSX-528 step-only implementation."""
        maximum = self._pioneer.properties.max_volume.get(self._zone)
        if not maximum:
            return
        target = round(maximum * max(0.0, min(1.0, volume)))
        await self._pioneer.set_volume_level(target, self._zone)

    async def async_mute_volume(self, mute: bool) -> None:
        """Set mute state."""
        if mute:
            await self._pioneer.mute_on(self._zone)
        else:
            await self._pioneer.mute_off(self._zone)

    async def async_select_source(self, source: str) -> None:
        """Select an input source."""
        source_map = self._pioneer.properties.get_source_dict(self._zone)
        source_id = next(
            (source_id for source_id, name in source_map.items() if name == source),
            None,
        )
        await self._pioneer.select_source(
            source if source_id is None else source_id,
            self._zone,
        )

    async def async_send_command(self, command: str, args: list) -> None:
        """Send an aiopioneer command to this zone."""
        await self._pioneer.send_command(command, *args, zone=self._zone)

    async def async_set_tone(
        self,
        tone: str | None = None,
        treble: int | None = None,
        bass: int | None = None,
    ) -> None:
        """Set tone settings for this zone."""
        await self._pioneer.set_tone_settings(
            tone=tone,
            treble=treble,
            bass=bass,
            zone=self._zone,
        )
