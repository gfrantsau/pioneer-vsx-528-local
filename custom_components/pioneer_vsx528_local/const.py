"""Constants for the Pioneer VSX-528 Local integration."""

from __future__ import annotations

from dataclasses import dataclass

from aiopioneer import PioneerAVR

DOMAIN = "pioneer_vsx528_local"
MANUFACTURER = "Pioneer"
MODEL_PREFIX = "VSX-528"
DEFAULT_NAME = "Pioneer VSX-528"
DEFAULT_PORT = 8102
DEFAULT_TIMEOUT = 2.0
DEFAULT_SCAN_INTERVAL = 30

CONF_HOST = "host"
CONF_PORT = "port"
CONF_TIMEOUT = "timeout"
CONF_SCAN_INTERVAL = "scan_interval"

SERVICE_SEND_COMMAND = "send_command"
SERVICE_SET_TONE = "set_tone"

ATTR_COMMAND = "command"
ATTR_ARGS = "args"
ATTR_ZONE = "zone"
ATTR_TONE = "tone"
ATTR_TREBLE = "treble"
ATTR_BASS = "bass"

VSX_528_SOURCES = {
    1: "CD",
    2: "Tuner",
    4: "DVD",
    5: "TV",
    6: "Sat/Cbl",
    15: "DVR/BDR",
    17: "iPod/USB",
    25: "BD",
    33: "Adapter",
    38: "Netradio",
    44: "Media Server",
    45: "Favorites",
    48: "HDMI/MHL",
    49: "Game",
}

PLATFORMS = ["media_player", "select", "number", "sensor"]


@dataclass(slots=True)
class PioneerData:
    """Runtime data for one VSX-528."""

    pioneer: PioneerAVR
    name: str
    entry_id: str
    last_listening_mode: str | None = None
