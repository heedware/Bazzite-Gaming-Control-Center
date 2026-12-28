# Restoring on Bazzite

[Project overview](../README.md) · [Deutsch](INSTALL.de.md)

## 1 · Prerequisites

Designed for Bazzite KDE, native Steam, Gamescope and DualSense. The reference PC has a Ryzen 7 5800X3D and Radeon RX 9070 XT. Version 1 expects exactly one amdgpu device, k10temp, readable GPU voltage offset and power controls. CPU power requires zenergy. The overlay uses XWayland and Gamescope statistics.

Start Steam and sign in once. GPU control needs a running LACT daemon. The integration targets **0.10.2**. The optional dictation launcher requires a separate ChatGPT installation at `/usr/bin/chatgpt`.

## 2 · Verify and install

Download **Couch-Sensors-for-Bazzite-Gamescope-v1.3.0.zip** and **SHA256SUMS** into the same folder from the [GitHub release](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/tag/v1.3.0). Run `sha256sum -c SHA256SUMS` there. Extract the archive and open a terminal in the folder containing VERSION.

```bash
bash check.sh
bash install.sh --chatgpt
bash steam.sh
```

Omit `--chatgpt` for the monitoring suite alone. Run as your desktop user. The check expects Python 3, GTK 4 with PyGObject, Cairo, D-Bus, evdev, Python-Xlib and SDL2. Missing system packages must be resolved separately.

The installer copies the app into `~/.local/share/sensorverlauf`, the optional launcher into `~/.local/share/chatgpt-steam` and three user services into `~/.config/systemd/user`. It stops on conflicting unmanaged files. The original, manually configured PC needs no reinstall. A manual installation cannot be adopted automatically.

Steam handles registration through `steamos-add-to-steam`. With multiple accounts, add the desktop entries in the two application folders manually as non-Steam shortcuts. The script leaves Steam databases and existing artwork untouched.

## 3 · Verify

Re-enter Gaming Mode. Start a game, toggle the overlay with L3 + R3, exit the game and open Couch Sensors. Look for your latest session at the top. Installation leaves power and voltage settings unchanged.

```bash
systemctl --user is-enabled sensorverlauf-auto.service sensorverlauf-osd.service spiel-absturzmonitor.service
journalctl --user -u sensorverlauf-osd.service -n 25
```

The two Gamescope services can be inactive in desktop mode. The crash monitor checks the two games in the default library. It retains up to 20 Unreal reports and ten process exits locally. A process exit alone does not establish a crash.

## Personal data

Before reinstalling, copy any desired files to separate protected storage. Paths below are relative to `~/.local/share/sensorverlauf/`.

| Contents | Location |
|---|---|
| Overlay and warning state | `osd.json` and `hotspot-aus` if present |
| Automatic recordings | `sitzungen/` |
| Reports | `berichte/` – if this is a symlink, copy the contents of the destination |
| Manual recordings | `Sensoren-*.csv` in the previous application or project folder |

Restore these after installation and before your first game. Record LACT values separately and verify compatibility on the new machine. The optional 500 MB journal setting is separate. Review local overrides first. To install the supplied [template](journal.conf), run `sudo install -D -m 644 docs/journal.conf /etc/systemd/journald.conf.d/90-local-size.conf`. It takes effect on reboot.

## Updates and removal

For a managed installation, run `bash update.sh` in the new release directory. You can install an older release the same way when its data formats are compatible. Close the app and back up your data first. The installation manifest is at `~/.local/share/couch-sensors/manifest.json`. Existing installations retain their original manifest location.

`bash uninstall.sh` disables the managed services and removes their application files. Recordings and personal preferences stay on disk. Remove the shortcuts through Steam's Manage menu. Separately installed journal overrides remain in place.

From v1.2.0, open **System** in Gaming Mode and select the update row. Use Cross or A to check GitHub and confirm the version after review. The updater verifies the GitHub SHA-256 digest and requires unchanged managed files. For changes to the file list use the manual update above. Restart the computer after updating.

## Upgrading from 1.1.x

The repository moved. The old updater checks the previous project name. Download the [new release](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/latest) once and verify the ZIP as described in section 2. Close the app and back up your data. In Desktop Mode, open the extracted directory and run `bash update.sh` for a managed installation. Restart the computer. Existing data paths stay in place. From 1.2.0 the app checks the new address.
