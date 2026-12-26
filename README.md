# Pioneer VSX-528 Local

A dedicated Home Assistant custom integration for the Pioneer VSX-528 using the receiver's local TCP control interface through `aiopioneer`.

## Features

- Config Flow setup by IP/hostname.
- Verifies that the connected receiver reports a VSX-528 model.
- Persistent local connection with automatic reconnect via `aiopioneer`.
- Main Zone and any zones discovered by the receiver.
- Power, volume, mute and source selection.
- VSX-528-aware volume setting using the receiver's step-only behavior.
- Main Zone listening-mode selector.
- FM tuner frequency control.
- Receiver model, software version and MAC address sensors.
- Generic `send_command` service for commands supported by `aiopioneer`.
- Tone control service.

## Installation

Copy `custom_components/pioneer_vsx528_local` into the Home Assistant `config/custom_components` directory, restart Home Assistant, then add **Pioneer VSX-528 Local** from Settings → Devices & services.

TCP port `8102` is the standard Pioneer IP-control port.

## Notes

The VSX-528 is known to time out when older Pioneer source-name discovery is used indiscriminately. This integration therefore uses the documented VSX-528 source IDs directly instead of blocking startup on a full 0-99 source scan.

The receiver must expose its network control interface. For reliable control while the receiver is in standby, enable the relevant network standby/control setting on the receiver.
