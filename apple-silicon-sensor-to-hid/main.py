import sys
import time
import math

from macimu import IMU
from Quartz.CoreGraphics import (
    CGDisplayBounds,
    CGEventCreate,
    CGEventCreateMouseEvent,
    CGEventCreateScrollWheelEvent,
    CGEventPost,
    CGMainDisplayID,
    kCGEventLeftMouseDown,
    kCGEventLeftMouseUp,
    kCGEventMouseMoved,
    kCGHIDEventTap,
    kCGMouseButtonLeft,
    kCGScrollEventUnitLine,
)


def map_range(value, in_min, in_max, out_min, out_max):
    """Map value from one range to another, clamped to output range."""
    mapped = (value - in_min) / (in_max - in_min) * (out_max - out_min) + out_min
    return max(out_min, min(out_max, mapped))


def cmd_print(imu):
    """Print orientation and lid angle to console."""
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
            parts.append("Orientation: waiting for data...")

        if lid is not None:
            parts.append(f"Lid: {lid:.1f}°")

        print("  |  ".join(parts), end="\r")
        time.sleep(0.02)


def cmd_mouse(imu):
    """Map orientation to relative mouse move, accel to click, lid to scroll."""
    bounds = CGDisplayBounds(CGMainDisplayID())
    screen_w = bounds.size.width
    screen_h = bounds.size.height
    print(f"Screen: {screen_w:.0f}x{screen_h:.0f}")

    move_gain_roll = 1.2
    move_gain_pitch = 1.2
    deadzone_deg = 1.5
    click_threshold_g = 0.9
    click_cooldown_s = 0.25
    scroll_delta_threshold_deg = 1.0
    scroll_gain = 0.8

    last_x, last_y = screen_w / 2, screen_h / 2
    accel_above = False
    last_click_at = 0.0
    prev_lid = None

    time.sleep(0.2)
    try:
        while True:
            o = imu.orientation()
            lid = imu.read_lid()
            accel = imu.latest_accel()
            accel_mag = None
            click_fired = False
            scroll_dir = "-"

            if o:
                roll = 0.0 if abs(o.roll) < deadzone_deg else o.roll
                pitch = 0.0 if abs(o.pitch) < deadzone_deg else o.pitch

                dx = pitch * move_gain_pitch
                dy = roll * move_gain_roll

                last_x = max(0.0, min(screen_w - 1.0, last_x + dx))
                last_y = max(0.0, min(screen_h - 1.0, last_y + dy))

                move = CGEventCreateMouseEvent(None, kCGEventMouseMoved, (last_x, last_y), kCGMouseButtonLeft)
                CGEventPost(kCGHIDEventTap, move)

            if accel is not None:
                accel_mag = math.sqrt(accel.x * accel.x + accel.y * accel.y + accel.z * accel.z)
                now_above = accel_mag >= click_threshold_g
                now = time.monotonic()
                if now_above and not accel_above and (now - last_click_at) >= click_cooldown_s:
                    down = CGEventCreateMouseEvent(None, kCGEventLeftMouseDown, (last_x, last_y), kCGMouseButtonLeft)
                    up = CGEventCreateMouseEvent(None, kCGEventLeftMouseUp, (last_x, last_y), kCGMouseButtonLeft)
                    CGEventPost(kCGHIDEventTap, down)
                    time.sleep(0.025)
                    CGEventPost(kCGHIDEventTap, up)
                    last_click_at = now
                    click_fired = True
                accel_above = now_above

            if lid is not None:
                if prev_lid is not None:
                    delta = lid - prev_lid
                    if abs(delta) >= scroll_delta_threshold_deg:
                        step = max(1, min(8, int(abs(delta) * scroll_gain)))
                        wheel = step if delta > 0 else -step
                        scroll = CGEventCreateScrollWheelEvent(None, kCGScrollEventUnitLine, 1, wheel)
                        CGEventPost(kCGHIDEventTap, scroll)
                        scroll_dir = "up" if delta > 0 else "down"
                    else:
                        delta = 0.0
                else:
                    delta = 0.0
                prev_lid = lid
            else:
                delta = None

            parts = []
            if o:
                parts.append(f"X: {last_x:7.1f}  Y: {last_y:7.1f}")
                parts.append(f"Roll: {o.roll:6.1f}  Pitch: {o.pitch:6.1f}")
            if accel_mag is not None:
                parts.append(f"|a|: {accel_mag:.2f}g  Click: {'yes' if click_fired else 'no'}")
            if lid is not None:
                parts.append(
                    f"Lid: {lid:.1f}°  dLid: {delta:+.1f}°  Scroll: {scroll_dir}"
                    if delta is not None
                    else f"Lid: {lid:.1f}°  Scroll: -"
                )
            if parts:
                print("  |  ".join(parts), end="\r")

            time.sleep(0.02)
    except KeyboardInterrupt:
        pass


def main():
    commands = {"print": cmd_print, "mouse": cmd_mouse}

    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        print(f"Usage: {sys.argv[0]} <{'|'.join(commands)}>")
        sys.exit(1)

    cmd = commands[sys.argv[1]]
    with IMU(orientation=True, lid=True) as imu:
        cmd(imu)


if __name__ == "__main__":
    main()
