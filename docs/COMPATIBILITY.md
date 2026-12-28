# Compatibility · Kompatibilität

[English](../README.md) · [Deutsch](../README.de.md)

The reference setup is a single living-room PC. Other combinations are unverified.
Die Referenz ist ein einzelner Wohnzimmer-PC. Andere Kombinationen sind ungetestet.

| Component | Reference and limits | Referenz und Grenzen |
|---|---|---|
| OS | Bazzite 45 KDE, native Steam, Gaming Mode | Bazzite 45 KDE, natives Steam, Gaming Mode |
| Session | Gamescope, XWayland, user systemd, gamescope-session-plus@ogui-steam.service | Gamescope mit XWayland und systemd im Benutzerkonto |
| FPS | Requires the Gamescope stats pipe under $XDG_RUNTIME_DIR/gamescope-stats/stats.pipe | FPS benötigen die links genannte Gamescope-Datenquelle |
| GPU | One Radeon RX 9070 XT, amdgpu with readable voltage offset and power controls. Multiple GPUs, Intel and NVIDIA unsupported | Eine RX 9070 XT mit lesbarem Spannungsversatz und Leistungslimit. Keine Unterstützung für mehrere GPUs, Intel oder NVIDIA |
| CPU | Ryzen 7 5800X3D, k10temp for temperature, zenergy for watts | Ryzen 7 5800X3D mit k10temp für Temperatur und zenergy für Watt |
| Cooling | GPU fan RPM when reported by hwmon. No CPU fan reading | GPU-Drehzahl bei verfügbarem hwmon-Wert. Keine CPU-Lüftermessung |
| Tuning | LACT 0.10.2 with daemon socket access | LACT 0.10.2 mit Zugriff auf den Dienst |
| Input | USB DualSense with readable evdev input. Bluetooth and other pads untested | DualSense per USB mit evdev-Leserechten. Bluetooth und andere Controller ungetestet |
| UI | Python 3, GTK 4, PyGObject, Cairo, D-Bus, SDL2, Python-Xlib, evdev | Die links genannten Komponenten müssen lokal verfügbar sein |
| Crash reports | Cronos and Silent Hill Townfall in the default Steam library | Cronos und Silent Hill Townfall in der Standardbibliothek |
| Optional launcher | Separate ChatGPT desktop app at /usr/bin/chatgpt | Separat installierte ChatGPT-App unter /usr/bin/chatgpt |

Run `bash check.sh` before installation. See [test limits](TESTS.md).
Vor der Installation `bash check.sh` ausführen und [Testumfang](TESTS.md) prüfen.
