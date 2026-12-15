# /// script
# requires-python = ">=3.9"
# dependencies = ["bleak"]
# ///
"""Press named keys on the QJ-L032 fiber light.

  uv run press.py on red bright+    press keys in order
  uv run press.py keys              list the keys

"left", "right" and "both" choose the port for the keys after them, also next time.
The last state is shared with smartled.py."""
import asyncio
import sys

import smartled as s


def color(r, g, b, w=0):
    return dict(TYPE=s.T_COLOR, R=r, G=g, B=b, W=w, SOUND_ON=0)


# key -> fields of the packet; "+n" and "-n" are steps
KEYS = {
    "on": dict(POWER=255), "off": dict(POWER=0),
    "left": dict(ZONE=2), "right": dict(ZONE=1), "both": dict(ZONE=0),      # facing the fiber ports
    "bright+": dict(BRIGHT="+10"), "bright-": dict(BRIGHT="-10"), "speed+": dict(SPEED="+1"), "speed-": dict(SPEED="-1"),
    "red": color(255, 0, 0), "orange": color(255, 60, 0), "yellow": color(255, 160, 0), "green": color(0, 255, 0),
    "cyan": color(0, 255, 255), "blue": color(0, 0, 255), "purple": color(160, 0, 255), "magenta": color(255, 0, 160),
    "pink": color(255, 40, 100), "warm": color(255, 90, 10, 160), "white": color(0, 0, 0, 255),
    "music": dict(TYPE=s.T_SOUND, SOUND_ON=255, SENSITIVITY=8),
    **{f"effect{i}": dict(TYPE=s.T_EFFECT, EFFECT=i - 1, SOUND_ON=0) for i in range(1, 21)},
}
LIMITS = dict(BRIGHT=(1, 100), SPEED=(1, 10))


def press(state, key):
    """The packet after a key. Every key except off and the port keys also turns the light on."""
    p = bytearray(state)
    if "ZONE" not in KEYS[key]:
        p[s.POWER] = 255
    for field, v in KEYS[key].items():
        i = getattr(s, field)
        low, high = LIMITS.get(field, (0, 255))
        p[i] = max(low, min(high, p[i] + int(v) if isinstance(v, str) else v))
    return bytes(p)


def main(keys):
    if not keys:
        sys.exit(__doc__)
    if keys == ["keys"]:
        for k in KEYS:
            print(f"{k:10s} {s.MODES[int(k[6:]) - 1]}" if k.startswith("effect") else k)
        return
    unknown = [k for k in keys if k not in KEYS]
    if unknown:
        sys.exit(f"unknown key: {' '.join(unknown)} (see: press.py keys)")
    state, packets = s.load(), []
    for k in keys:
        state = press(state, k)
        if "ZONE" not in KEYS[k]:
            packets.append(state)
    if packets:
        asyncio.run(s.send(packets))
    s.save(state)


if __name__ == "__main__":
    main(sys.argv[1:])
