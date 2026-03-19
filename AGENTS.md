# AGENTS.md

## Purpose

This file guides coding agents working in this repository.

The workspace contains three related Python projects and a collection of browser-based demos:

- `apple-silicon-accelerometer/` (core `macimu` library + demo app)
- `apple-silicon-sensor-to-hid/` (IMU -> mouse/cursor control)
- `apple-silicon-sensor-to-midi/` (IMU -> MIDI output)
- `demos/` (standalone HTML demos, each in its own subfolder)
  - `paralax-demo/` — CSS parallax window scene reacting to pitch/yaw
  - `perspective-demo/` — CSS 3D perspective transforms with MIDI control
  - `sound-demo/` — plays sound when acceleration exceeds a threshold
  - `synth-demo/` — synthesizer demo
  - `water-demo/` — water simulation demo

Top-level is a container directory, not one packaged monorepo.

---

## Rule Files (Cursor/Copilot)

Searched for requested rule files:

- `.cursor/rules/`: not found
- `.cursorrules`: not found
- `.github/copilot-instructions.md`: not found

No Cursor or Copilot instruction files are currently present.

---

## Environment Assumptions

- Target OS: macOS on Apple Silicon
- Many sensor operations require `sudo` (root)
- HID/mouse features may require Accessibility permission for terminal
- Python requirements by project:
  - accelerometer: `>=3.9`
  - sensor-to-hid: `>=3.12`
  - sensor-to-midi: `>=3.12`
- `uv` is used in the app repos (`sensor-to-hid`, `sensor-to-midi`)

---

## Build / Install / Run Commands

Run commands from the relevant project directory.

### apple-silicon-accelerometer

Create venv and install editable package with demo extras:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[demo]
```

Run demo app:

```bash
sudo .venv/bin/python3 motion_live.py
```

Alternative one-shot run from upstream git URL:

```bash
sudo uvx git+https://github.com/olvvier/apple-silicon-accelerometer.git
```

### apple-silicon-sensor-to-hid

Install dependencies:

```bash
uv sync
```

Run print mode:

```bash
sudo uv run main.py print
```

Run mouse mode:

```bash
sudo uv run main.py mouse
```

### apple-silicon-sensor-to-midi

Install dependencies:

```bash
uv sync
```

Run print mode:

```bash
sudo uv run main.py print
```

Run MIDI mode:

```bash
sudo uv run main.py midi
```

Optional bend mode (implemented in `main.py`):

```bash
sudo uv run main.py bend
```

---

## Lint / Format / Typecheck / Test Status

Current repo scan found:

- No linter config (`ruff.toml`, `.flake8`, etc.)
- No formatter config files
- No mypy/pyright config files
- No `pytest.ini` or `tox.ini`
- No checked-in tests (`tests/`, `test_*.py`, `*_test.py`)

Implications:

- Do not claim lint/test gates exist when they do not.
- Prefer behavior verification by running project scripts.
- If you add tooling, document it in project README and this file.

---

## Test Commands (Especially Single Test)

There are currently no tests, but use these conventions when tests are added.

Run all tests:

```bash
uv run pytest
```

Run a single test file:

```bash
uv run pytest tests/test_example.py
```

Run a single test function:

```bash
uv run pytest tests/test_example.py::test_case_name
```

Run selected tests by expression:

```bash
uv run pytest -k "keyword"
```

Verbose and stop on first failure:

```bash
uv run pytest -x -vv
```

Equivalent non-`uv` form:

```bash
python -m pytest tests/test_example.py::test_case_name
```

---

## Code Style Guidelines

Follow existing repository conventions over personal defaults.

### Imports

- Order imports as: standard library, third-party, local package
- Use explicit imports; avoid wildcard imports
- Keep import blocks clean and grouped logically
- `from __future__ import annotations` is preferred in package modules

### Formatting

- Follow PEP 8 with 4-space indentation
- Prefer short, focused functions
- Use docstrings for public classes/functions
- Avoid unnecessary comments; only explain non-obvious logic
- Keep real-time console output compact and readable

### Types

- Add type hints to public APIs and non-trivial internals
- Preserve existing typed patterns (`Optional`, `Callable`, `list[...]`)
- Do not remove or weaken useful type annotations

### Naming

- `snake_case` for variables and functions
- `PascalCase` for classes
- `UPPER_SNAKE_CASE` for constants
- Prefix private helpers/fields with `_`
- CLI subcommands typically map to `cmd_*` functions

### Data Structures

- Existing API uses `namedtuple` for sensor records
- Preserve compatibility for:
  - `Sample`
  - `TimedSample`
  - `ALSReading`
  - `Orientation`
- Avoid breaking field names/order unless explicitly requested

### Error Handling

- Validate conflicting args early and raise clear exceptions
- Keep explicit user-facing errors for missing permissions/devices:
  - `PermissionError` when not root
  - `SensorNotFound` when SPU sensor is unavailable
- In low-level HID callbacks/ctypes boundaries, fail-safe exception guards
  are acceptable to keep worker loops alive

### Resource and Lifecycle Safety

- Prefer context manager lifecycle:
  - `with IMU(...) as imu:`
- Ensure worker threads/shared memory are cleaned up in `stop()` paths
- On interrupt/error, release held mouse button or close MIDI port

### CLI Patterns

- Use command-dispatch dictionaries in `main()`
- Print usage and exit non-zero on invalid command
- Use short sleep intervals in loops to reduce CPU churn
- Use carriage return (`end="\r"`) for live status lines

---

## Agent Working Agreements

- Assume dirty working trees are possible; do not revert unrelated changes
- Avoid destructive system actions and irreversible operations
- Preserve macOS-specific behavior unless task asks for portability
- Keep dependency additions minimal and documented
- Update this file when commands/workflows/tooling change

---

## Quick Command Cheat Sheet

HID app quick run:

```bash
cd apple-silicon-sensor-to-hid
uv sync
sudo uv run main.py print
```

MIDI app quick run:

```bash
cd apple-silicon-sensor-to-midi
uv sync
sudo uv run main.py midi
```

Accelerometer demo quick run:

```bash
cd apple-silicon-accelerometer
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[demo]
sudo .venv/bin/python3 motion_live.py
```

Single-test pattern (when tests exist):

```bash
uv run pytest tests/test_example.py::test_case_name -vv
```
