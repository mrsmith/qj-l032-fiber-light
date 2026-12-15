# /// script
# requires-python = ">=3.9"
# dependencies = ["bleak"]
# ///
"""Control a "My smartLED" (com.leguangqi.smartled) fiber-optic light engine over BLE.

Exact values; press.py has named keys. What was tested is marked in ../docs/PROTOCOL.md.
Run with --dry-run to print the packet without touching Bluetooth.

  uv run smartled.py scan
  uv run smartled.py on | off
  uv run smartled.py color ff0000        (ffffff uses the separate white channel, like the app)
  uv run smartled.py brightness 40       (1-100)
  uv run smartled.py mode 8 --speed 5    (mode 1-20, speed 1-10; see "modes")
  uv run smartled.py twinkle on 2        (speed 1-4) / twinkle off
  uv run smartled.py sound 8 --speed 5 --sensitivity 5
  uv run smartled.py raw a5ff...         (exactly 20 bytes)

Every packet carries the complete state, so the last state is kept in
smartled_state.json next to this script; --reset starts from defaults.
"""
import argparse
import asyncio
import json
import pathlib
import sys

NAME = "YX_LED fiber light"
SERVICE = "0000ffb0-0000-1000-8000-00805f9b34fb"
WRITE = "0000ffb1-0000-1000-8000-00805f9b34fb"
STATE_FILE = pathlib.Path(__file__).resolve().with_name("smartled_state.json")

MODES = [
    "seven color fade", "RGB fade", "seven color breathe", "RGB breathe",
    "red&green fade", "red&blue fade", "green&blue fade", "seven color jump",
    "RGB jump", "seven color flash", "RGB flash", "red flash", "green flash",
    "blue flash", "yellow flash", "purple flash", "cyan flash", "white flash",
    "yellow&purple flash", "purple&cyan flash",
]

# The app's initial packet is a5ff010005000000ff64000005ff01ff01010000, which has
# twinkle (13) and meteor (15) switched on. Here both start off.
DEFAULT = bytes.fromhex("a5ff010005000000ff640000050001000101" "0000")

# Byte offsets
POWER, TYPE, EFFECT, SPEED, R, G, B, W, BRIGHT = 1, 2, 3, 4, 5, 6, 7, 8, 9
SOUND_ON, SOUND_EFFECT, SENSITIVITY = 10, 11, 12
TWINKLE_ON, TWINKLE_SPEED = 13, 14
METEOR_ON, METEOR_EFFECT, METEOR_SPEED = 15, 16, 17
ZONE = 18
T_EFFECT, T_COLOR, T_CCT, T_MONO, T_SOUND = 0, 1, 2, 3, 4


def ranged(lo, hi):
    def parse(text):
        value = int(text)
        if not lo <= value <= hi:
            raise argparse.ArgumentTypeError(f"must be {lo}-{hi}")
        return value
    return parse


def rgb(text):
    text = text.lstrip("#")
    if len(text) != 6:
        raise argparse.ArgumentTypeError("expected RRGGBB")
    try:
        return bytes.fromhex(text)
    except ValueError:
        raise argparse.ArgumentTypeError("expected RRGGBB")


def packet(text):
    try:
        data = bytes.fromhex(text)
    except ValueError:
        raise argparse.ArgumentTypeError("not hex")
    if len(data) != 20:
        raise argparse.ArgumentTypeError("a packet is exactly 20 bytes")
    return data


def load():
    """The last packet sent, or the default."""
    return packet(json.loads(STATE_FILE.read_text())["packet"]) if STATE_FILE.exists() else DEFAULT


def save(data):
    STATE_FILE.write_text(json.dumps({"packet": data.hex()}))


def build(state, a):
    """Apply one command to the previous packet and return the new packet."""
    if a.cmd == "raw":
        return a.packet
    p = bytearray(state)
    p[POWER] = 0x00 if a.cmd == "off" else 0xFF
    if a.cmd in ("color", "cct", "mono", "mode"):
        p[SOUND_ON] = 0x00
    if a.cmd == "color":
        p[TYPE] = T_COLOR
        if a.rgb == b"\xff\xff\xff":
            p[R:W + 1] = b"\x00\x00\x00\xff"
        else:
            p[R:W + 1] = a.rgb + b"\x00"
    elif a.cmd == "cct":
        p[TYPE] = T_CCT
        p[R:W + 1] = bytes([a.cool * 255 // 100, a.warm * 255 // 100, 0, 0])
    elif a.cmd == "mono":
        p[TYPE] = T_MONO
        p[R:W + 1] = b"\xff\x00\x00\x00"
    elif a.cmd == "brightness":
        p[BRIGHT] = a.level
    elif a.cmd == "mode":
        p[TYPE] = T_EFFECT
        p[EFFECT] = a.number - 1
    elif a.cmd == "sound":
        p[TYPE] = T_SOUND
        p[SOUND_ON] = 0xFF
        p[SOUND_EFFECT] = a.number - 1
        if a.sensitivity is not None:
            p[SENSITIVITY] = a.sensitivity
    elif a.cmd == "twinkle":
        p[TWINKLE_ON] = 0xFF if a.switch == "on" else 0x00
        if a.level is not None:
            p[TWINKLE_SPEED] = a.level
    elif a.cmd == "meteor":
        p[METEOR_ON] = 0xFF if a.switch == "on" else 0x00
        if a.effect is not None:
            p[METEOR_EFFECT] = a.effect
        if a.level is not None:
            p[METEOR_SPEED] = a.level
    if getattr(a, "speed", None) is not None:
        p[SPEED] = a.speed
    if getattr(a, "brightness", None) is not None:
        p[BRIGHT] = a.brightness
    if a.zone is not None:
        p[ZONE] = a.zone
    return bytes(p)


async def scan(timeout):
    from bleak import BleakScanner
    found = await BleakScanner.discover(timeout=timeout, return_adv=True)
    for device, adv in sorted(found.values(), key=lambda x: -x[1].rssi):
        name = adv.local_name or device.name or ""
        hit = NAME in name or SERVICE in adv.service_uuids
        print(f"{'*' if hit else ' '} {device.address} {adv.rssi:4d} {name!r} {adv.service_uuids}")


async def send(packets, address=None, timeout=10.0):
    """Connect (with retries: about one attempt in ten times out) and write the packets in order."""
    from bleak import BleakClient, BleakScanner
    for attempt in range(4):
        device = await BleakScanner.find_device_by_filter(
            lambda d, adv: d.address == address if address else NAME in (adv.local_name or d.name or ""), timeout=timeout)
        if device is None:
            sys.exit("light not found: is it plugged in, and is every other app disconnected from it?")
        try:
            async with BleakClient(device, timeout=timeout) as client:
                for data in packets:
                    await client.write_gatt_char(WRITE, data, response=False)
                    await asyncio.sleep(0.12)      # the vendor app sends at most one packet per 100 ms
                await asyncio.sleep(0.3)           # let the last write leave before disconnecting
                return
        except Exception as exc:
            error = exc
    sys.exit(f"could not connect: {str(error) or type(error).__name__}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--address", help="CoreBluetooth UUID from scan")
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--dry-run", action="store_true", help="print the packet only")
    ap.add_argument("--reset", action="store_true", help="ignore the saved state")
    ap.add_argument("--zone", type=ranged(0, 4), help="0=all, 1-4=L1-L4")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "modes", "on", "off"):
        sub.add_parser(name)
    c = sub.add_parser("color"); c.add_argument("rgb", type=rgb)
    c.add_argument("--brightness", type=ranged(1, 100))
    c = sub.add_parser("cct"); c.add_argument("cool", type=ranged(0, 100))
    c.add_argument("warm", type=ranged(0, 100))
    c.add_argument("--brightness", type=ranged(1, 100))
    c = sub.add_parser("mono"); c.add_argument("--brightness", type=ranged(1, 100))
    c = sub.add_parser("brightness"); c.add_argument("level", type=ranged(1, 100))
    c = sub.add_parser("mode"); c.add_argument("number", type=ranged(1, 20))
    c.add_argument("--speed", type=ranged(1, 10))
    c.add_argument("--brightness", type=ranged(1, 100))
    c = sub.add_parser("sound"); c.add_argument("number", type=ranged(1, 20))
    c.add_argument("--speed", type=ranged(1, 10))
    c.add_argument("--sensitivity", type=ranged(1, 10))
    c = sub.add_parser("twinkle"); c.add_argument("switch", choices=["on", "off"])
    c.add_argument("level", nargs="?", type=ranged(1, 4))
    c = sub.add_parser("meteor"); c.add_argument("switch", choices=["on", "off"])
    c.add_argument("effect", nargs="?", type=ranged(1, 20))
    c.add_argument("level", nargs="?", type=ranged(1, 10))
    c = sub.add_parser("raw"); c.add_argument("packet", type=packet)
    a = ap.parse_args()

    if a.cmd == "modes":
        for i, name in enumerate(MODES, 1):
            print(f"{i:2d} {name}")
        return
    if a.cmd == "scan":
        asyncio.run(scan(a.timeout))
        return

    data = build(DEFAULT if a.reset else load(), a)
    print(data.hex(" "))
    if a.dry_run:
        return
    asyncio.run(send([data], a.address, a.timeout))
    save(data)


if __name__ == "__main__":
    main()
