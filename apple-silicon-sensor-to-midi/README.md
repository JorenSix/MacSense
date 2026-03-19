# apple-silicon-sensor-to-midi

Read IMU orientation and lid angle from Apple Silicon sensors, with optional MIDI output.

## Prerequisites

- Apple Silicon Mac
- `sudo` access (required for sensor reads)

## Install

```bash
uv sync
```

## Usage

### Print sensor values to console

```bash
sudo uv run main.py print
```

### Send as MIDI pitch bend

```bash
sudo uv run main.py midi
```

Opens a virtual MIDI port called **apple-silicon-sensors**. Orientation and lid angle are sent as pitch bend, acceleration magnitude as CC:

| Channel | Data | Message |
|---------|------|---------|
| 0       | Yaw  | Pitch Bend |
| 1       | Roll | Pitch Bend |
| 2       | Pitch| Pitch Bend |
| 3       | Lid  | Pitch Bend |
| 4       | Acceleration magnitude (g) | CC #1 (0–127, 0g–4g) |

The port is visible in any DAW or MIDI Monitor.app.
