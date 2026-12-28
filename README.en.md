![Bazzite Gaming Control Center and its compact performance overlay](docs/img/banner.png)

[Deutsch](README.md) · **English**　|　[Install and restore](docs/INSTALL.en.md)　|　[Release v1.0.0](https://github.com/heedware/Bazzite-Gaming-Control-Center/releases/tag/v1.0.0)

# Bazzite Gaming Control Center

**How hot did the GPU get during last night's game?** Launch *Sensorverlauf* from Steam, select a session and press Cross. The graph shows when temperatures climbed and whether the hotspot stayed hot or peaked briefly.

Built for a Bazzite PC connected to a TV, the app puts four views within reach of a DualSense controller in Gamescope. The KDE desktop viewer opens the same recordings for closer inspection. The application interface is in German.

## Four views from the couch

| **01　Sensor history** | **02　Graphics card** |
|---|---|
| [![Four temperature traces](docs/img/history.png)](docs/img/history.png) | [![LACT voltage offset and power controls](docs/img/gpu.png)](docs/img/gpu.png) |
| Browse the last ten Steam sessions. Isolate GPU, hotspot, VRAM and CPU temperatures with Left and Right. | Adjust voltage offset and power limits in 5 mV and 5 W increments. Review the proposed change before starting a timed LACT trial. |
| **03　Overlay settings** | **04　Crash reports** |
| [![Temperature warning preview](docs/img/osd.png)](docs/img/osd.png) | [![Unreal crash list](docs/img/reports.png)](docs/img/reports.png) |
| Preview changes to size, opacity, warning thresholds and duration. Preferences stay on the PC. | Inspect reports from *Cronos: The New Dawn* and *SILENT HILL: Townfall*. Check whether Unreal had already requested an exit. |

*Select a screenshot for a larger view. The examples use synthetic data.*

## During a game

Press **L3 + R3** to toggle the top-right overlay. It displays the FPS trend, CPU and GPU power, temperatures and GPU fan speed. The game still receives both stick clicks.

By default, the overlay appears for five seconds when the CPU crosses **80 °C** or the GPU hotspot crosses **90 °C**. The affected temperature turns orange. These are configurable notifications. They do not shut down the system. A dash means the reading is unavailable.

| DualSense | In Sensorverlauf |
|---|---|
| L1 / R1 | Switch tabs |
| D-pad | Select, adjust or scroll |
| Cross / Circle | Open or confirm / go back or cancel |
| Triangle | Toggle automatic warnings |
| Square | Stage stock GPU values, reset the overlay or view game exits, depending on the tab |

## Restore after a clean install

Download the package from the [private release](https://github.com/heedware/Bazzite-Gaming-Control-Center/releases/tag/v1.0.0) and extract it. Open a terminal in the extracted folder. Start Steam and sign in.

```bash
bash check.sh
bash install.sh
bash steam.sh
```

Re-enter Gaming Mode. Read the [requirements and restore guide](docs/INSTALL.en.md) before installation. To include the optional ChatGPT launcher, replace the second command with `bash install.sh --chatgpt`.

> Installation leaves GPU settings unchanged. Unstable tuning can crash a game or the computer. Save your work before testing. Timed rollback depends on LACT and the system staying responsive.

## Optional · ChatGPT controller support

![Controller hints for the ChatGPT launcher](docs/img/controller.png)

The launcher uses the locally installed ChatGPT app. Triangle toggles dictation. Review the text before pressing Square, which sends Enter. R1 toggles the controller guide. Sign-in and microphone permissions stay with your local session.

## Scope of this backup

The release includes source code, services, artwork, setup scripts and instructions. It excludes accounts, sensor recordings, real crash reports, personal LACT settings and conversations. [Back up personal data separately](docs/INSTALL.en.md#personal-data).

[Version history](CHANGELOG.md) · [Test coverage](docs/TESTS.md) · [Deutsche Anleitung](docs/INSTALL.de.md)
