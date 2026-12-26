"""Coordinator for Pioneer VSX-528 state updates."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class PioneerCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Bridge aiopioneer callbacks into Home Assistant."""

    def __init__(self, hass: HomeAssistant, pioneer: Any) -> None:
        super().__init__(
            hass,
            logger=_LOGGER,
            name=DOMAIN,
            update_interval=None,
            always_update=False,
        )
        self.pioneer = pioneer
        self._callbacks: list[Callable[[], None]] = []

    def add_callback(self, callback: Callable[[], None]) -> None:
        """Register a state callback."""
        self._callbacks.append(callback)

    def notify(self) -> None:
        """Publish the latest AVR state."""
        self.async_set_updated_data({"available": self.pioneer.available})
        for callback in tuple(self._callbacks):
            callback()
