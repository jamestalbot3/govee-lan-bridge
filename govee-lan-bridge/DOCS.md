# Govee LAN Bridge

Local, cloud-free per-section and per-segment MQTT bridge for Govee lights over LAN (`ptReal`, UDP 4003).

## Supported Models

- **H60B0** Uplighter Floor Lamp (`sections`: whole lamp, Ripple, Side, Lower, 8 Side segments, Flow rate)
- **H8072** RGBICWW Floor Lamp (`segments`: whole lamp + 8 segments, 2200–6500 K)
- **H6088** RGBIC Cube Wall Sconces (`segments`: 6)
- **H61E0** LED Strip Light M1 (`segments`: 15)
- **H612D** 49.2 ft RGBICW LED Strip Light (`segments`: 20)

## Configuration

| Option | Default | Description |
| --- | --- | --- |
| `govee2mqtt_url` | `http://127.0.0.1:8056` | `govee2mqtt` API URL for automatic device discovery |
| `mqtt_host` | *(auto)* | Leave blank to auto-discover Home Assistant's Mosquitto app |
| `mqtt_port` | `1883` | MQTT broker port |
| `mqtt_username` | *(auto)* | Leave blank to use Supervisor's MQTT credentials |
| `mqtt_password` | *(auto)* | Leave blank to use Supervisor's MQTT credentials |
| `discovery_prefix` | `homeassistant` | MQTT discovery prefix |
| `discovery_interval` | `600` | Seconds between `govee2mqtt` device refreshes |
| `batch_window` | `0.15` | Merge window (seconds) for atomic multi-entity scenes |
| `max_frames_per_packet` | `12` | Max `ptReal` frames per UDP packet |

Device inventory is saved persistently at `/data/govee_lan/devices.toml`.
