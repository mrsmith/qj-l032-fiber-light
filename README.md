# QJ-L032 fiber light remote

A Bluetooth remote for the **QJ-L032** "LED Light Engine", a 32 W, 12 V, two-port RGBW fiber-optic light
sold on AliExpress. It is a static web page: no app, account, server or tracking.

<img src="docs/screenshot.png" width="320" alt="The remote, with the left fiber port set to cyan and the right to magenta">

It sets power, brightness, color, the 20 built-in effects and music mode (the light has its own microphone),
for both ports together or each on its own.

## Is this your light?

| Where | What it says |
|---|---|
| Label | `LED LIGHT ENGINE`, `Model:QJ-L032`, `Power:32W` |
| Circuit board | `QJ-32WRGBW-V1.3` |
| Bluetooth name | `YX_LED fiber light` |
| Phone app | My smartLED |

Other lights with the same Bluetooth name may work too. Only the QJ-L032 has been tested.

## Use it

| Device | Browser |
|---|---|
| Mac, Windows, Android | Chrome or Edge |
| iPhone, iPad | [Bluefy](https://apps.apple.com/app/id1492822055) (Safari has no Web Bluetooth) |

Open the page, press **Connect** and choose `YX_LED fiber light`. The light accepts one connection at a time,
so close the phone app first, and press **Disconnect** to free it for another device. The page shows the last settings
it sent, because the light does not report its state. The light has no password: anyone in Bluetooth range can control it.

To try it on your own computer, run this and open <http://localhost:8034>:

```
python3 -m http.server 8034 --bind 127.0.0.1 --directory web
```

## Publish it on Cloudflare

The site is the `web` folder and has no build step. Web Bluetooth needs https, which Cloudflare provides.

```
npx wrangler deploy
```

Wrangler needs Node 22.19 or newer. With an older Node, use `npx -p node@22 -p wrangler@latest wrangler deploy`.

Or connect this repository in the Cloudflare dashboard, with no build command and `npx wrangler deploy` as the deploy command.

## Command line (optional)

Needs [uv](https://docs.astral.sh/uv/) and a computer with Bluetooth.

```
cd cli
uv run press.py on red bright+       # named keys; "press.py keys" lists them
uv run smartled.py color ff8800      # exact values; "smartled.py -h" lists the commands
```

## How it works

[PROTOCOL.md](PROTOCOL.md) describes the 20-byte Bluetooth packet, what was confirmed on the light, and its
separate radio receiver for the original remote.
[mysmartled-ha](https://github.com/chalimov/mysmartled-ha) documents the same family of lights for Home Assistant.

This project is not affiliated with the manufacturer.

## License

[MIT](LICENSE)
