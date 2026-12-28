![Couch Sensors for Bazzite / Gamescope with an example of its compact performance overlay](docs/img/en/banner.png)

**English** · [Deutsch](README.de.md)　|　[Download v1.3.0](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/tag/v1.3.0)　|　[Installation](docs/INSTALL.en.md)　|　[Compatibility](docs/COMPATIBILITY.md)　|　[MIT](LICENSE)

# Couch Sensors for Bazzite / Gamescope

**An independent community project by heedware.** Unaffiliated with Bazzite, Gamescope and GitHub.

**Overlay settings**

[![Overlay settings in Gamescope with live preview](docs/img/en/osd.png)](docs/img/en/overlay-settings-4k.png)

[Overlay settings in 4K](docs/img/en/overlay-settings-4k.png) · [Explore all three sections](#overlay-settings) · [Upgrading from 1.1.x](docs/INSTALL.en.md#upgrading-from-11x)

## Keep the screen clear until you need a reading

When the fans get louder mid-game, press **L3 + R3** to see GPU power, fan speed and hotspot temperature together. Press the sticks again and the overlay disappears.

**Couch Sensors can warn you even while the overlay is hidden.** When the CPU rises above **80 °C** or the GPU hotspot exceeds **90 °C**, the panel appears for **five seconds** and highlights the reading. A second sensor crossing its threshold restarts the timer. A reading that stays high won’t keep interrupting you.

![Five-second alert with simulated CPU and hotspot readings](docs/img/en/alerts.png)

I play on a TV with a controller. I wanted more control over size, content and timing than the MangoHud presets in Gaming Mode gave me. Couch Sensors lets you tune its own overlay inside Gamescope. You can leave the built-in overlay off.

## Overlay settings

Use **L2 / R2** or **LT / RT** to move between three sections. The live preview responds immediately using sample data. Your preferences stay on your machine.

[Appearance in 4K](docs/img/en/overlay-settings-4k.png) · [Readings in 4K](docs/img/en/metrics.png) · [Alerts in 4K](docs/img/en/warnings.png)

**Appearance** – If the panel covers a minimap, move it to another corner and adjust the margin. Set the size, opacity and compact layout from your seat. Optional OLED pixel shift moves the panel a few pixels every two minutes. Choose a keyboard shortcut or turn off the fan animation independently.

| Readings | Alerts |
|---|---|
| ![Select individual readings](docs/img/en/metrics.png) | ![Choose alert colors and limits](docs/img/en/warnings.png) |
| Pick FPS, CPU and GPU temperatures, watts per chip, hotspot, VRAM and fan RPM individually. Empty rows disappear. The FPS graph has its own switch. | Choose CPU, GPU, hotspot and VRAM limits. GPU and VRAM alerts start off. Set duration from 2 to 20 seconds and cooldown from 0 to 300 seconds per sensor. |

Hidden temperatures still appear during their alerts. In **Yellow / red** mode, choose how far above the limit a reading turns red. A CPU cooldown never silences a hotspot warning. Alerts are visual cues and cannot protect hardware from overheating.

## What happened an hour into the game?

![Temperature curves for one session](docs/img/en/history.png)

Couch Sensors samples every three seconds during detected Steam games. Browse your **last ten sessions** on one screen. Open a graph to see whether a temperature peak was brief or sustained. The KDE desktop viewer also supports manual recordings and CSV files.

| Graphics and cooling | Crash reports |
|---|---|
| ![GPU settings with Zero RPM](docs/img/en/gpu.png) | ![Local Unreal reports](docs/img/en/reports.png) |
| Stage LACT voltage offset and power limit changes in 5 mV and 5 W steps. On supported cards, **Zero RPM** lets the fans stop when the GPU is cool. Review the changes before starting a timed trial. | For *Cronos: The New Dawn* and *SILENT HILL: Townfall*, compare local Unreal reports with ordinary exits. Look for an exit request before the failure. A process exit alone does not establish a crash. |

> Unstable GPU settings can crash the game or computer. Save your work first. Automatic rollback requires a responsive system and LACT daemon.

## Controller layout

![System settings showing the Xbox layout](docs/img/en/system.png)

Open **System** to choose PlayStation or Xbox prompts, change languages or check for updates on demand. A physical Xbox controller has yet to be tested.

| PlayStation | Xbox | Action |
|---|---|---|
| L3 + R3 | LS + RS | Toggle the in-game overlay |
| L1 / R1 | LB / RB | Switch main tabs |
| L2 / R2 | LT / RT | Switch overlay sections |
| D-pad | D-pad | Select and adjust |
| ✕ / ○ | A / B | Confirm or go back |
| △ | Y | Toggle automatic alerts |
| □ | X | Reset the current overlay section or stage stock GPU voltage and power values |

Games also receive the stick clicks and optional keyboard shortcut. Gamescope reports FPS at intervals. A dash means no usable reading is available. Screenshots use sample data.

## Install

Designed around **Bazzite KDE, native Steam, Gamescope, a single AMD Radeon GPU, Ryzen and a USB DualSense**. Check the [hardware and software matrix](docs/COMPATIBILITY.md) before installing. This is an independent community project.

1. Download the [release ZIP](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/download/v1.3.0/Couch-Sensors-for-Bazzite-Gamescope-v1.3.0.zip) and [checksum](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/download/v1.3.0/SHA256SUMS). Verify and extract the ZIP using the [setup guide](docs/INSTALL.en.md).
2. Start Steam in desktop mode. Open a terminal in the extracted folder and run the commands below as your regular user.
3. Return to Gaming Mode and launch **Couch Sensors** (existing shortcuts may say *Sensor History*) from your Steam library. The monitoring services start independently.

```bash
bash check.sh
bash install.sh
bash steam.sh
```

## Optional ChatGPT launcher

![DualSense controls for dictation, sending, clicking and scrolling](docs/img/en/controller.png)

Use `bash install.sh --chatgpt` in place of the second command if you have the separate ChatGPT desktop app. Triangle toggles dictation, Square sends Enter and R1 shows the guide. Check the focused field before pressing Square. The left stick moves the pointer, Cross clicks and the right stick scrolls.

## Privacy and maintenance

Readings and crash reports stay local. The updater contacts GitHub only when requested. The optional ChatGPT app uses its own account and network connection. Never attach unreviewed logs to public issues.

[Contributing](CONTRIBUTING.md) · [Report a vulnerability privately](SECURITY.md)

[Restore, update or uninstall](docs/INSTALL.en.md) · [Test coverage](docs/TESTS.md) · [Changelog](CHANGELOG.md) · [Report a problem](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/issues)

Released under the [MIT License](LICENSE). Third-party software, game names and trademarks belong to their respective owners. No affiliation with Bazzite, Valve, MangoHud, LACT, Sony or OpenAI is implied.
