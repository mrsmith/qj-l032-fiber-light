# Bluetooth protocol

How the QJ-L032 is controlled over Bluetooth LE. The layout was read from the Android app "My smartLED"
(`com.leguangqi.smartled`). **Tested** means it was confirmed on a real light with a webcam in December 2026.

## Connecting

| | |
|---|---|
| Advertised name | `YX_LED fiber light` (this is what the app matches on) |
| Advertised service | `fff0`, a generic ID that other gadgets use too |
| Control service | `0000ffb0-0000-1000-8000-00805f9b34fb` |
| Write to | `0000ffb1-…`, without response |
| Notifications | `0000ffb2-…`; optional, and they do not report the light's state |

* There is no pairing, password, checksum or encryption. Anyone in range can control the light.
* It accepts one connection at a time and stops advertising while connected.
* The app sends at most one packet every 100 ms.
* About one connection attempt in ten timed out in testing, so retry.

## Packet

Every packet is 20 bytes and carries the complete state. There is no "change only the brightness" command.

| Byte | Meaning | Tested |
|---|---|---|
| 0 | Always `A5` | yes |
| 1 | Power: `FF` on, `00` off. Off darkens both ports, whatever byte 18 says | yes |
| 2 | Type: `00` effect, `01` color, `02` color temperature, `03` mono, `04` sound | 00, 01 |
| 3 | Effect, 0-19 (table below) | yes |
| 4 | Effect speed, 1-10; higher is faster | yes |
| 5-8 | Red, green, blue, white, 0-255 each. For type `02`: cool, warm, 0, 0. For type `03`: `FF 00 00 00` | color only |
| 9 | Brightness, 1-100 | yes |
| 10 | Sound mode: `FF` on, `00` off | accepted |
| 11 | Sound effect, 0-19, same list as byte 3 | |
| 12 | Sound sensitivity, 1-10 | |
| 13-14 | Twinkle: `FF`/`00`, speed 1-4 | no visible change |
| 15-17 | Meteor: `FF`/`00`, effect 1-20, speed 1-10 | no visible change |
| 18 | Port: `00` all, `01` right, `02` left, facing the ports. The app also has `03` and `04` | 00, 01, 02 |
| 19 | Always `00` | |

For pure white, use the white LED (`00 00 00 FF`) instead of mixing red, green and blue.

## Effects

| Byte 3 | Effect | Byte 3 | Effect |
|---|---|---|---|
| `00` | Seven color fade | `0A` | RGB flash |
| `01` | RGB fade | `0B` | Red flash |
| `02` | Seven color breathe | `0C` | Green flash |
| `03` | RGB breathe | `0D` | Blue flash |
| `04` | Red and green fade | `0E` | Yellow flash |
| `05` | Red and blue fade | `0F` | Purple flash |
| `06` | Green and blue fade | `10` | Cyan flash |
| `07` | Seven color jump | `11` | White flash |
| `08` | RGB jump | `12` | Yellow and purple flash |
| `09` | Seven color flash | `13` | Purple and cyan flash |

On the tested light, `12` and `13` switch between two colors without going dark.

## Examples

```
white, 30%              A5 FF 01 00 05 00 00 00 FF 1E 00 00 05 00 01 00 01 01 00 00
the same, off           A5 00 01 00 05 00 00 00 FF 1E 00 00 05 00 01 00 01 01 00 00
red, right port only    A5 FF 01 00 05 FF 00 00 00 1E 00 00 05 00 01 00 01 01 01 00
seven color jump        A5 FF 00 07 05 00 00 00 FF 1E 00 00 05 00 01 00 01 01 00 00
sound mode, effect 1    A5 FF 04 00 05 00 00 00 FF 1E FF 00 08 00 01 00 01 01 00 00
```

## See also

[mysmartled-ha](https://github.com/chalimov/mysmartled-ha) documents the same protocol for Home Assistant.
