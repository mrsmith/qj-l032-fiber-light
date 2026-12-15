# Hardware

Notes and photos from opening one QJ-L032. Statements marked *inferred* come from the layout, not from a measurement.

| Label | Back panel |
|---|---|
| <img src="images/label.jpg" alt="Label: LED Light Engine, Model QJ-L032, 32 W, 12 V DC"> | <img src="images/back-panel.jpg" alt="Back panel with power jack, green and red LEDs, antenna, microphone holes and a thin black wire"> |

Back panel, left to right: 12 V jack, green and red indicator LEDs, Bluetooth antenna, microphone holes, and a thin
black wire that is the antenna of the radio receiver. A [manual for a similar 32 W light](https://www.superlightingled.com/PDF/SPEC/TWINKLE-RGBW-BTRF32W.pdf)
says the green LED blinks when a remote command arrives.

## LEDs

<img src="images/leds.jpg" width="560" alt="Two reflectors, each over a four-color LED">

One four-color (red, green, blue, white) LED behind a reflector for each fiber port.

## Circuit board

Marked `QJ-32WRGBW-V1.3`.

| Top | Bottom |
|---|---|
| <img src="images/board-top.jpg" alt="Top of the circuit board"> | <img src="images/board-bottom.jpg" alt="Bottom of the circuit board"> |

| Part | What it is |
|---|---|
| Upright board with the black wire | Radio receiver for the original remote, see below |
| Chip beneath it, 16 MHz crystal, gold connector | Bluetooth (*inferred*) |
| 32-pin square chip | Main controller (*inferred*; no readable marking) |
| Silver disc at the panel | Microphone for sound mode |
| Two white five-pin connectors | One LED each: supply plus four colors |
| `S1`, two-pin header | Unknown |

## Radio receiver

<img src="images/rf-receiver.jpg" width="560" alt="SYN470R receiver chip on the upright board">

The chip is a Synoxo **SYN470R**, a receive-only part for simple on/off-keyed remotes at 300-450 MHz
([datasheet](https://www.smarthomeanddomotica.altervista.org/datasheet/SYN470R.pdf)). The original remote sends at 433.95 MHz, so
the metal-can crystal beside the chip should read about 6.7458 MHz (not checked).

* If unrelated remotes switch the light, disconnecting the black wire (power unplugged) should shorten the receiver's
  range. Not tested. Bluetooth has its own antenna.

## Original remote

From the maker's FCC filing, ID **2A57H-QJ2022328**, May 2022. Its test report covers the remote of the 16 W QJ-L016 and
lists QJ-L032 as a model with the same circuit and software. To read it, enter grantee code `2A57H` in the
[FCC search](https://apps.fcc.gov/oetcf/eas/reports/GenericSearch.cfm).

| | |
|---|---|
| Maker | Guangzhou Qijing Lighting Technology Co., Ltd. |
| Frequency | 433.95 MHz, one channel, ASK (on/off keying) |
| Battery | 3 V, CR2025 |
| Chip | `STX655M`, 16 pins |
| Crystal | 13.560 MHz; times 32 is 433.92 MHz (*inferred*) |
| Board | `TX4K28F_2202_005_V2`, antenna is a trace on the board |
| Signal | 24 pulses, each 0.4 ms or 1.2 ms, repeating every 49.2 ms |

The pulses look like the common fixed-code format of EV1527 and PT2262 remotes (*inferred*). The code for each key is not
known, nor whether the light accepts any remote of this type or only its own. The manual in the filing has no pairing step.
The filing's photos show no pairing button or code switches on the remote.

Keys in that manual: on, off, speed/brightness/sensitivity up and down, red, green, blue, white, 12 more colors, 3- and
7-color jump, 3- and 7-color fade, breathe, flash, music on, music off. Remotes sold with the 32 W light may differ.

[AliExpress listing for the QJ-L032](https://www.aliexpress.us/item/3256804241283457.html) with an RF remote, seen December 2026.

## No infrared

There is no infrared receiver inside, and these NEC codes had no effect at 38 kHz:

| Address bytes | Commands | Light was |
|---|---|---|
| `00 FF` | 00-5F | on |
| `00 EF`, `00 7F` | 00-1F | on |
| `00 FF` | 00-FF | off |
