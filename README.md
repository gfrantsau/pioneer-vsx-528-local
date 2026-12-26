# Pioneer VSX-528 Local

A dedicated Home Assistant custom integration for the Pioneer VSX-528 using the receiver's local TCP control interface through `aiopioneer`.

## Features

- Config Flow setup by IP/hostname.
- Verifies that the connected receiver reports a VSX-528 model.
- Persistent local connection with automatic reconnect via `aiopioneer`.
- Main Zone and any zones discovered by the receiver.
- Power, volume, mute and source selection.
- VSX-528-aware volume setting using the receiver's step-only behavior.
- Main Zone listening-mode selector; the VSX-528 does not provide a reliable current-mode readback, so the selector is write-only and remembers the last mode selected in Home Assistant.
- Explicit input selectors for the discovered Pioneer zones.
- Generic `send_command` service for commands supported by `aiopioneer`.
- Tone control service.

## Installation

Copy `custom_components/pioneer_vsx528_local` into the Home Assistant `config/custom_components` directory, restart Home Assistant, then add **Pioneer VSX-528 Local** from Settings → Devices & services.

TCP port `8102` is the standard Pioneer IP-control port.

## Notes

The VSX-528 is known to time out when older Pioneer source-name discovery is used indiscriminately. This integration therefore uses the documented VSX-528 source IDs directly instead of blocking startup on a full 0-99 source scan.

The VSX-528 does not answer every documented query over the legacy IP protocol. This integration therefore does not expose firmware, MAC address or FM frequency as read-only entities when the receiver does not provide those values. Power, volume and input state are driven by the responses actually observed from the receiver. For reliable control while the receiver is in standby, enable the relevant network standby/control setting on the receiver.
