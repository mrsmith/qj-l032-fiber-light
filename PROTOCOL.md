# QJ-L032 fiber light engine: control notes

Bluetooth LE, advertised name `YX_LED fiber light`, app "My smartLED" (`com.leguangqi.smartled`).
Packet layout read from the app's code; items marked * were confirmed on this light with a webcam in December 2026.

* Write (without response) to characteristic `0000ffb1-0000-1000-8000-00805f9b34fb`. *
* No pairing, password or checksum. * One connection at a time, so close the phone app.
* Anyone in Bluetooth range can control the light the same way.
* Every packet is 20 bytes and carries the complete state.

| Byte | Meaning |
|---|---|
| 0 | `A5` |
| 1 | power: `FF` on, `00` off * (off darkens both ports whatever byte 18 says *) |
| 2 | type: `00` effect *, `01` color *, `02` color temperature, `03` mono, `04` sound |
| 3 | effect number minus 1 * |
| 4 | effect speed 1-10 * (higher is faster) |
| 5-8 | R G B W * |
| 9 | brightness 1-100 * |
| 10-12 | sound: `FF`/`00`, sound effect 0-19, sensitivity 1-10 |
| 13-14 | twinkle: `FF`/`00`, speed 1-4 (no visible change on this light *) |
| 15-17 | meteor: `FF`/`00`, effect 1-20, speed 1-10 (no visible change on this light *) |
| 18 | port: `00` both, `01` right, `02` left, facing the ports * |
| 19 | `00` |

White 30%: `A5 FF 01 00 05 00 00 00 FF 1E 00 00 05 00 01 00 01 01 00 00`

## Infrared

No IR code had any effect. With the light on and an IR blaster aimed at the back panel: NEC address
bytes `00 FF` commands 00-5F, `00 EF` and `00 7F` commands 00-1F. With it off: `00 FF`, all 256 commands.
The opened box (board `QJ-32WRGBW-V1.3`) has no IR receiver.

## RF remote receiver

* Riser board with a Synoxo SYN470R (date code 2321): receive-only ASK/OOK, 300-450 MHz. Its antenna is the thin black wire.
* Frequency not read yet. The metal-can crystal on the riser tells: 6.7458 MHz = 433.92 MHz, 4.8970 MHz = 315 MHz.
* Bluetooth is separate: the chip under the riser with the 16 MHz crystal and the screw-on antenna (inferred from layout).
* Remote codes and pairing are unknown. Sellers state 2.4 GHz for similar lights; this one's receiver cannot do that.
