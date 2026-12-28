![Bazzite Gaming Control Center with an example of its compact performance overlay](docs/img/en/banner.png)

**English** · [Deutsch](README.de.md)　|　[Download v1.1.2](https://github.com/heedware/Bazzite-Gaming-Control-Center/releases/tag/v1.1.2)　|　[Installation](docs/INSTALL.en.md)　|　[Compatibility](docs/COMPATIBILITY.md)　|　[MIT](LICENSE)

# Bazzite Gaming Control Center

**Keep the game in view. Let the overlay come to you.**

I play Bazzite on a TV with a DualSense. The built-in MangoHud presets didn't quite fit the way I play. I wanted a smaller panel, fewer numbers and the freedom to decide **when** it appears, all from the couch. So I built an independent overlay that I can configure **inside Gamescope with a controller**.

MangoHud itself offers many settings. This project is an alternative for anyone who finds the presets available through Gaming Mode too rigid. You can leave the built-in overlay off. The app reads Linux sensors and Gamescope's own frame statistics.

## Automatic alerts, even with the overlay hidden

![Example of a five-second alert with the CPU and GPU hotspot readings in orange](docs/img/en/alerts.png)

Imagine the CPU reaches **82 °C** during a fight. The panel appears in the upper-right corner, highlights the CPU reading in orange and disappears after five seconds. You can keep playing.

| Trigger | Default behavior |
|---|---|
| CPU rises above **80 °C** | Highlight the CPU temperature |
| GPU hotspot rises above **90 °C** | Highlight the hotspot temperature |
| Both exceed their limits | Highlight both readings in the same panel |
| Another threshold is crossed during an alert | Restart the five-second timer |
| A reading stays above its limit | No repeated pop-ups until it drops to the limit or below and rises again |

**Triangle** in Sensor History toggles automatic alerts. Set your own thresholds and duration in **Overlay settings**. A panel you opened with **L3 + R3** stays open until you close it. Alerts are visual cues, not thermal protection.

## Overlay settings

![Overlay settings with example readings](docs/img/en/overlay-settings-4k.png)

[View full 4K screenshot](docs/img/en/overlay-settings-4k.png)

Use the D-pad to adjust **size, opacity, CPU threshold, GPU hotspot threshold and alert duration**. The preview uses sample values so you can see the warning colors without heating up your hardware. Changes are saved locally.

The panel shows FPS with a short trend line, CPU and GPU temperatures and watts, GPU hotspot, VRAM temperature and GPU fan speed. A dash means the reading is unavailable. CPU watts are estimated from package energy. FPS comes from Gamescope and may differ from an in-game counter.

## After a session

| Sensor history | Graphics card |
|---|---|
| [![Sensor History showing four temperature curves](docs/img/en/history.png)](docs/img/en/history.png) | [![LACT voltage and power settings](docs/img/en/gpu.png)](docs/img/en/gpu.png) |
| Sample every three seconds during detected Steam sessions. Browse the latest ten sessions, isolate a curve and compare averages and peaks. The KDE desktop viewer also offers CSV access and manual recordings. | Stage voltage offset and power limit edits in 5 mV and 5 W steps. Review both values, start a timed LACT trial and confirm or revert. Square stages defaults for those two fields. |
| **Crash reports** | **System and updates** |
| [![Unreal reports grouped by game and exit phase](docs/img/en/reports.png)](docs/img/en/reports.png) | [![Language selection and optional GitHub release check](docs/img/en/system.png)](docs/img/en/system.png) |
| Inspect local Unreal reports for *Cronos: The New Dawn* and *SILENT HILL: Townfall*. See if exit was requested, browse call stacks and compare selected journal messages with ordinary Steam exits. | Choose Automatic, English or Deutsch. Check for stable GitHub releases on demand, review the offered version and explicitly confirm installation. |

All screenshots use sample data. Select an image to enlarge it.

> **GPU tuning is optional.** An unstable setting can crash your game or computer. Save your work first. The timer only restores unconfirmed settings while LACT and the system remain responsive.

## DualSense controls

| Input | Action |
|---|---|
| L3 + R3 together | Toggle the overlay while playing. Games still receive both clicks. |
| L1 / R1 | Switch between the five tabs |
| D-pad | Select a session, isolate a curve, adjust values or scroll |
| Cross / Circle | Open or confirm / go back or cancel |
| Triangle | Toggle automatic alerts |
| Square | Stage stock GPU values, reset overlay settings or compare process exits, depending on the tab |

## Install

Designed around **Bazzite KDE, native Steam, Gamescope, a single AMD Radeon GPU, Ryzen and a USB DualSense**. Check the [hardware and software matrix](docs/COMPATIBILITY.md) before installing. This is an independent community project.

1. Download the [release ZIP](https://github.com/heedware/Bazzite-Gaming-Control-Center/releases/download/v1.1.2/Bazzite-Gaming-Control-Center-v1.1.2.zip) and [checksum](https://github.com/heedware/Bazzite-Gaming-Control-Center/releases/download/v1.1.2/SHA256SUMS). Verify and extract the ZIP using the [setup guide](docs/INSTALL.en.md).
2. Start Steam in desktop mode. Open a terminal in the extracted folder and run the commands below as your regular user.
3. Return to Gaming Mode and launch **Sensor History** from your Steam library. The monitoring services start independently.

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

[Restore, update or uninstall](docs/INSTALL.en.md) · [Test coverage](docs/TESTS.md) · [Changelog](CHANGELOG.md) · [Report a problem](https://github.com/heedware/Bazzite-Gaming-Control-Center/issues)

Released under the [MIT License](LICENSE). Third-party software, game names and trademarks belong to their respective owners. No affiliation with Bazzite, Valve, MangoHud, LACT, Sony or OpenAI is implied.
