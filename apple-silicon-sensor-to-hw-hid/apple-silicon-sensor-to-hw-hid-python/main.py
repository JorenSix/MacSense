import glob
import sys
import time

import serial
from macimu import IMU

BAUD_RATE = 115200
LOOP_HZ = 50


def find_teensy_port() -> str:
    """Return the first /dev/cu.usbmodem* device, or raise if none found."""
    candidates = glob.glob("/dev/cu.usbmodem*")
    if not candidates:
        raise RuntimeError(
            "No Teensy serial port found. "
            "Make sure the Teensy is connected and the firmware is running."
        )
    return candidates[0]


def open_serial(port: str) -> serial.Serial:
    return serial.Serial(port, BAUD_RATE, timeout=1)


def send_diff(ser: serial.Serial, dx: int, dy: int) -> None:
    """Send a relative mouse-move command to the Teensy."""
    ser.write(f"diff {dx} {dy}\n".encode())


def send_abs(ser: serial.Serial, x: int, y: int) -> None:
    """Send an absolute mouse-position command to the Teensy."""
    ser.write(f"abs {x} {y}\n".encode())


# ---------------------------------------------------------------------------
# commands
# ---------------------------------------------------------------------------

def cmd_print(imu: IMU, _ser: serial.Serial) -> None:
    """Print orientation and lid angle to console (no serial output)."""
    time.sleep(0.2)
    while True:
        o = imu.orientation()
        lid = imu.read_lid()

        parts = []
        if o:
            parts.append(
                f"Roll: {o.roll:7.2f}°  Pitch: {o.pitch:7.2f}°  Yaw: {o.yaw:7.2f}°"
            )
        else:
            parts.append("Orientation: waiting…")
        if lid is not None:
            parts.append(f"Lid: {lid:.1f}°")

        print("  |  ".join(parts), end="\r")
        time.sleep(1 / LOOP_HZ)


def cmd_mouse(imu: IMU, ser: serial.Serial) -> None:
    """
    Translate MacBook orientation → Teensy HID mouse moves via serial.

    Tilt forward/back  → cursor up/down   (pitch axis)
    Tilt left/right    → cursor left/right (roll axis)
    Shake (accel spike) → left click        (requires Teensy firmware support)
    Lid angle delta    → scroll wheel       (requires Teensy firmware support)

    Teensy serial protocol (115200 baud, newline-terminated):
        diff <dx> <dy>   – relative move (-32767..32767, chunked in firmware)
        abs  <x>  <y>    – absolute move

    NOTE: click and scroll commands are sent but require the Teensy firmware
    to implement handlers for  `click`  and  `scroll <lines>`.
    """
    move_gain_roll  = 1.5   # deg → pixels
    move_gain_pitch = 1.5
    deadzone_deg    = 1.5

    click_threshold_g = 0.9
    click_cooldown_s  = 0.25

    scroll_delta_threshold_deg = 1.0
    scroll_gain = 0.8

    accel_above   = False
    last_click_at = 0.0
    prev_lid: float | None = None

    time.sleep(0.2)
    interval = 1 / LOOP_HZ

    try:
        while True:
            t0 = time.monotonic()

            o     = imu.orientation()
            lid   = imu.read_lid()
            accel = imu.latest_accel()

            accel_mag  = None
            click_fired = False
            scroll_dir  = "-"
            dx = dy = 0

            # --- orientation → relative move ---
            if o:
                roll  = 0.0 if abs(o.roll)  < deadzone_deg else o.roll
                pitch = 0.0 if abs(o.pitch) < deadzone_deg else o.pitch

                dx = int(pitch * move_gain_pitch)
                dy = -1 *  int(roll  * move_gain_roll)

                if dx != 0 or dy != 0:
                    send_diff(ser, dx, dy)

            # --- accel spike → click (Y axis only) ---
            if accel is not None:
                accel_mag = abs(accel.y)
                now_above = accel_mag >= click_threshold_g
                now = time.monotonic()
                if now_above and not accel_above and (now - last_click_at) >= click_cooldown_s:
                    # Firmware needs:  if (cmd == "click") Mouse.click();
                    ser.write(b"click\n")
                    last_click_at = now
                    click_fired   = True
                accel_above = now_above

            # --- lid delta → scroll ---
            if lid is not None:
                if prev_lid is not None:
                    delta = lid - prev_lid
                    if abs(delta) >= scroll_delta_threshold_deg:
                        lines = max(1, min(8, int(abs(delta) * scroll_gain)))
                        lines = lines if delta > 0 else -lines
                        # Firmware needs:  if (cmd.startsWith("scroll ")) Mouse.scroll(…);
                        ser.write(f"scroll {lines}\n".encode())
                        scroll_dir = "up" if delta > 0 else "down"
                prev_lid = lid

            # --- status line ---
            parts = []
            if o:
                parts.append(f"dx: {dx:+4d}  dy: {dy:+4d}")
                parts.append(f"Roll: {o.roll:6.1f}  Pitch: {o.pitch:6.1f}")
            if accel_mag is not None:
                parts.append(f"|a|: {accel_mag:.2f}g  Click: {'yes' if click_fired else 'no'}")
            if lid is not None:
                parts.append(f"Lid: {lid:.1f}°  Scroll: {scroll_dir}")
            if parts:
                print("  |  ".join(parts), end="\r")

            # pace the loop
            elapsed = time.monotonic() - t0
            sleep_for = interval - elapsed
            if sleep_for > 0:
                time.sleep(sleep_for)

    except KeyboardInterrupt:
        pass


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------

COMMANDS = {"print": cmd_print, "mouse": cmd_mouse}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(f"Usage: {sys.argv[0]} <{'|'.join(COMMANDS)}> [serial-port]")
        print("  serial-port defaults to the first /dev/cu.usbmodem* device")
        sys.exit(1)

    cmd_fn = COMMANDS[sys.argv[1]]

    port = sys.argv[2] if len(sys.argv) >= 3 else find_teensy_port()
    print(f"Opening serial port: {port}")

    with serial.Serial(port, BAUD_RATE, timeout=1) as ser:
        time.sleep(0.1)  # let the Teensy finish its USB re-enumerate
        with IMU(orientation=True, lid=True) as imu:
            cmd_fn(imu, ser)


if __name__ == "__main__":
    main()
