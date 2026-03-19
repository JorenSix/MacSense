# apple-silicon-sensor-to-hid

Control the mouse cursor with Apple Silicon IMU sensors. Tilt your MacBook to move the cursor, close the lid to click.

## Prerequisites

- Apple Silicon Mac
- `sudo` access (required for IMU sensor access)
- Accessibility permissions for the terminal app (System Settings → Privacy & Security → Accessibility)

## Install

```sh
uv sync
```

## Usage

Print orientation and lid angle to console:

```sh
sudo uv run main.py print
```

Control mouse cursor with tilt, lid triggers click:

```sh
sudo uv run main.py mouse
```

## Permissions

The `mouse` command creates mouse events via Quartz. Your terminal app needs Accessibility permissions:

System Settings → Privacy & Security → Accessibility → enable your terminal app.
