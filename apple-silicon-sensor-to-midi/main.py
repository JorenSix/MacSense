import sys
import time

import math

from macimu import IMU


def angle_to_pitch_bend(angle):
    """Map angle (-180..180) to 14-bit pitch bend (0..16383, center=8192)."""
    value = int((angle / 180) * 8191) + 8192
    return max(0, min(16383, value))


def accel_mag_to_pitch_bend(mag, max_g=4.0):
    """Map acceleration magnitude (in g) to 14-bit pitch bend (0..16383, center=8192).

    0g = center (8192), max_g = 16383. Clamped at max_g.
    """
    value = int((mag / max_g) * 8191) + 8192
    return max(0, min(16383, value))


def send_pitch_bend(midiout, channel, angle):
    """Send a pitch bend message on the given channel."""
    value = angle_to_pitch_bend(angle)
    lsb = value & 0x7F
    msb = (value >> 7) & 0x7F
    midiout.send_message([0xE0 | channel, lsb, msb])


def cmd_print(imu):
    """Print orientation, lid angle, and acceleration magnitude to console."""
    time.sleep(0.2)
    while True:
        o = imu.orientation()
        lid = imu.read_lid()
        accel = imu.latest_accel()

        parts = []
        if o:
            parts.append(
                f"Roll: {o.roll:7.2f}\u00b0  Pitch: {o.pitch:7.2f}\u00b0  Yaw: {o.yaw:7.2f}\u00b0"
            )
        else:
            parts.append("Orientation: waiting for data...")

        if lid is not None:
            parts.append(f"Lid: {lid:.1f}\u00b0")

        if accel:
            mag = math.sqrt(accel.x ** 2 + accel.y ** 2 + accel.z ** 2)
            parts.append(f"Accel: {mag:.3f}g")

        print("  |  ".join(parts), end="\r")
        time.sleep(0.05)


def lid_to_pitch_bend(angle):
    """Map lid angle to pitch bend: 90° = center, 60° = 0, 120° = 16383."""
    value = int(((angle - 90) / 30) * 8191) + 8192
    return max(0, min(16383, value))


def cmd_bend(imu):
    """Send lid angle as pitch bend on channel 0. 90° = center, ±30° = full range."""
    import rtmidi

    midiout = rtmidi.MidiOut()
    midiout.open_virtual_port("apple-silicon-sensors")
    print("Opened virtual MIDI port: apple-silicon-sensors")

    time.sleep(0.2)
    try:
        while True:
            lid = imu.read_lid()

            if lid is not None:
                value = lid_to_pitch_bend(lid)
                lsb = value & 0x7F
                msb = (value >> 7) & 0x7F
                midiout.send_message([0xE0, lsb, msb])
                print(f"Lid: {lid:6.1f}°  Bend: {value:5d}", end="\r")

            time.sleep(0.05)
    finally:
        midiout.close_port()
        del midiout


def send_cc(midiout, channel, cc, value):
    """Send a MIDI Control Change message."""
    midiout.send_message([0xB0 | channel, cc & 0x7F, value & 0x7F])


def cmd_midi(imu):
    """Send orientation, lid angle, and acceleration magnitude as MIDI messages."""
    import rtmidi

    midiout = rtmidi.MidiOut()
    midiout.open_virtual_port("apple-silicon-sensors")
    print("Opened virtual MIDI port: apple-silicon-sensors")

    last_lid = None
    time.sleep(0.2)
    try:
        while True:
            o = imu.orientation()
            lid = imu.read_lid()
            accel = imu.latest_accel()

            if o:
                send_pitch_bend(midiout, 0, o.yaw)
                send_pitch_bend(midiout, 1, o.roll)
                send_pitch_bend(midiout, 2, o.pitch)
                orient_str = f"Roll: {o.roll:7.2f}\u00b0  Pitch: {o.pitch:7.2f}\u00b0  Yaw: {o.yaw:7.2f}\u00b0"
            else:
                orient_str = "Roll:    --.-\u00b0  Pitch:    --.-\u00b0  Yaw:    --.-\u00b0"

            if lid is not None:
                last_lid = lid
                send_pitch_bend(midiout, 3, lid)

            if last_lid is not None:
                lid_str = f"Lid: {last_lid:5.1f}\u00b0"
            else:
                lid_str = "Lid:  --.-\u00b0"

            if accel:
                mag = math.sqrt(accel.x ** 2 + accel.y ** 2 + accel.z ** 2)
                bend_val = accel_mag_to_pitch_bend(mag)
                lsb = bend_val & 0x7F
                msb = (bend_val >> 7) & 0x7F
                midiout.send_message([0xE0 | 4, lsb, msb])
                accel_str = f"Accel: {mag:5.3f}g"
            else:
                accel_str = "Accel: --.---g"

            line = f"{orient_str}  |  {lid_str}  |  {accel_str}"
            print(f"\r{line:<80}", end="", flush=True)
            time.sleep(0.05)
    finally:
        midiout.close_port()
        del midiout


def main():
    commands = {"print": cmd_print, "bend": cmd_bend, "midi": cmd_midi}

    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        print(f"Usage: {sys.argv[0]} <{'|'.join(commands)}>")
        sys.exit(1)

    cmd = commands[sys.argv[1]]
    with IMU(accel=True, orientation=True, lid=True) as imu:
        cmd(imu)


if __name__ == "__main__":
    main()
