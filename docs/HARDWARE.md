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
([datasheet](https://www.smarthomeanddomotica.altervista.org/datasheet/SYN470R.pdf)). The metal-can crystal beside it
sets the frequency. It has not been read yet:

| Crystal | Remote frequency |
|---|---|
| 6.7458 MHz | 433.92 MHz |
| 4.8970 MHz | 315 MHz |

* The remote's codes, and how it pairs, are unknown. Sellers list a 28-key RF remote for this model.
* Sellers state 2.4 GHz for some similar lights. This receiver cannot do that.
* If unrelated remotes switch the light, disconnecting the black wire (power unplugged) should shorten the receiver's
  range. Not tested. Bluetooth has its own antenna.

## No infrared

There is no infrared receiver inside, and these NEC codes had no effect at 38 kHz:

| Address bytes | Commands | Light was |
|---|---|---|
| `00 FF` | 00-5F | on |
| `00 EF`, `00 7F` | 00-1F | on |
| `00 FF` | 00-FF | off |
