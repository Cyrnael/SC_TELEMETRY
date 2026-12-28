# SecondVisor

[Français](README.md) · **English**

![SecondVisor, a second screen for Star Citizen, on foot and in the cockpit](docs/en/banniere.jpg)

Your contract, health, shields, fuel and time to arrival, in large type on a second screen. The program reads the official telemetry that Star Citizen provides on your PC and shows it in a window.

[![Download for Windows, free](docs/en/telecharger.svg)](https://github.com/Cyrnael/SC_TELEMETRY_SecondVisor/raw/main/telechargement/SecondVisor.zip)

**[Download SecondVisor 1.3.2 for Windows](https://github.com/Cyrnael/SC_TELEMETRY_SecondVisor/raw/main/telechargement/SecondVisor.zip)**

**Unofficial, independent project. It is neither approved nor endorsed by Roberts Space Industries or Cloud Imperium Games.**

## Screenshots

These images come from the built-in demo: the values, places and contracts are simulated.

### In the cockpit

![In flight: contract, shields by side, weapons and fuel](docs/en/en-vol.jpg)

Shields on each side, weapons ready to fire, decoys, both fuels and any failing system.

| Landing | Ready to fly |
|---|---|
| ![Landing: height above ground, landing gear and VTOL](docs/en/atterrissage.jpg) | ![Landed ship: list of things to check before takeoff](docs/en/pret-a-decoller.jpg) |
| Height above ground, descent speed, landing gear and VTOL. | Once landed, everything to check before you leave again. |

### Quantum jump

![Quantum jump: calibration, spooling, then a countdown to arrival](docs/en/saut-quantique.gif)

Drive calibration and spooling, then the countdown to arrival.

### On foot and alerts

| On foot | Low oxygen | Missile alert |
|---|---|---|
| ![On foot: contract, status, health, food, water and oxygen](docs/en/a-pied.jpg) | ![Spacewalk with a low oxygen warning](docs/en/eva.jpg) | ![Full-screen missile alert](docs/en/missile.jpg) |
| Health, food, water, oxygen, radiation and temperatures. | The warning appears as soon as oxygen runs low. | Full screen, with a voice. |

### In French or English

![The Settings panel: language choice, voice and sounds](docs/en/reglages.jpg)

The button at the top right opens the settings: the language of the display and voice, and the sound. Contract and place names come from the game and stay in the game's language.

## Install

1. [Download the program](https://github.com/Cyrnael/SC_TELEMETRY_SecondVisor/raw/main/telechargement/SecondVisor.zip), right-click the file, then choose **Extract All**.
2. Open the folder and double-click **SecondVisor.exe**. It is not signed, so Windows may show a warning the first time.
3. In Star Citizen, open **Options > Comms, FOIP, VR & Head Tracking**, at the very bottom, and set:

| Game option | Value |
|---|---|
| Game Telemetry | Yes |
| Game Telemetry Debug Info | Yes |
| Game Telemetry Actions | No |
| Local Services Access | Local Only |

4. Click **Game Telemetry Passphrase** to copy the code, then paste it into the program window. You only need to do this once.

Details, including sound and uninstalling, are in [READ ME.txt](READ%20ME.txt). A question or a problem? [Post it here](https://github.com/Cyrnael/SC_TELEMETRY_SecondVisor/issues).

## Your data and the game

- **Read-only:** no action is sent to the game and no game file is changed.
- **Everything stays on your PC:** the program sends nothing over the Internet. The game's access code is encrypted by Windows in `%LocalAppData%\SecondVisor`. Never share it, including here.
- **Use:** free and non-commercial.
- **Limits:** a value the game does not provide is not shown. The game provides neither the injured part of the character nor the ship's armor separately from its overall condition.

## Support the project

The program is free. If you like it, you can buy me a coffee with PayPal:

[![Buy me a coffee](docs/en/cafe.svg)](https://paypal.me/cyrnael)

Donations are voluntary and go to Cyrnael, to develop and maintain this program. They give no advantage. Roberts Space Industries does not collect or endorse these donations.

<details>
<summary><b>Everything the program shows</b></summary>

- Tracked contract: title, giver, current objective, its progress and end time.
- On foot: status (jurisdiction, armistice zone, CrimeStat, balance), health, food, water, oxygen, radiation, intoxication, temperatures and breathable air, with a warning when oxygen is low.
- In the cockpit: shields by side, weapons ready, decoys and noise, animated landing gear when it is down or moving, VTOL when it is active, failing systems, ship condition, fuel and quantum fuel.
- In an atmosphere, and near the ground where there is none: height above ground, in kilometres then metres, and vertical speed.
- Landed ship: "Ready to fly" list (condition, fuels, shields, systems, food and water), remaining decoys and noise.
- Quantum jump: drive calibration and spooling while preparing, then time to arrival.
- Alerts: missile, with a voice, and landing gear down in flight.
- Always: display FPS, server FPS, ping and PC time.

A value the game does not provide is not shown. The ship made of dots is an original creation, the same for every ship: only the displayed name comes from the game. The voice is the one installed in Windows for the chosen language, with no Internet. If there is no female voice in that language, three beeps replace it.

</details>

## Build the program

With Go 1.26 or later:

```sh
GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-s -w -H windowsgui" -o "SecondVisor.exe" .
```

The display lives in `ecran/`. It is embedded in the program, but an `ecran` folder placed next to the exe takes priority: to change the display, just replace that folder. Opening `ecran/index.html` in a browser starts the demo with simulated data. The text is written in French in that page, and the `EN` list at the start of the script holds the English translation.

The exe icon comes from `icone_windows_amd64.syso`, which Go adds automatically. To rebuild it from the logo:

```sh
node outils/logo/icone.js
go run github.com/akavel/rsrc@v0.10.2 -ico outils/logo/secondvisor.ico -arch amd64 -o icone_windows_amd64.syso
```

## Folders

| Folder | Contents |
|---|---|
| `ecran/` | Interface, images and fonts |
| `proto/`, `telemetry/` | RSI's telemetry format and the Go code generated from it |
| `fauxjeu/` | Fake game server for testing (test code: `Bon-Code_42`) |
| `outils/trames.js` | Records the simulated frames `frames.json` read by the fake server |
| `outils/decors/` | Blender scripts that render the images |
| `outils/logo/` | SVG logo and Windows icon (drawn by `icone.js`) |
| `telechargement/` | Program ready to install |
| `docs/en/` | Images on this page |
| `licences/` | Component licences |

## Licences

The contents of `proto/` come unmodified from the [Star Citizen SDK](https://github.com/cig-oss/starcitizen-sdk), and `telemetry/` is generated from it. Both are under the "Star Citizen Developer Terms and Licence", in `licences/`. The images are original creations of this project. The Saira font is under the OFL licence.
