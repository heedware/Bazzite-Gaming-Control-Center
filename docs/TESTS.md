# Tests · v1.3.0

| Prüfung / Check | Umfang / Scope |
|---|---|
| `python3 tests/smoke.py` | Python-Syntax, Testinstallation, Aktualisierung, Datenbestand nach Entfernung, Schutz vor Dateikonflikten · Python syntax, staged installation, update, preserved user data and collision protection |
| `bash check.sh` | Lokale Bibliotheken, AMD-Werte und LACT lesend · Local libraries, AMD sensors and read-only LACT detection |
| `python3 tests/ui.py` | Fünf Ansichten, simulierte Eingaben und Warnschwellen · Five screens, simulated navigation and warning thresholds |

**Grenzen.** Der Testordner hat keine aktiven Dienste. Die Tests verändern keine GPU-Einstellungen. Ein vollständiger Installationslauf mit Steam und systemd auf einem frisch installierten Bazzite wurde nicht durchgeführt. Bei einem Wechsel von GPU, Distribution oder LACT-Version die Voraussetzungen neu prüfen.

**Limits.** The staging directory uses no live services. Tests do not write GPU settings. The complete setup with Steam and systemd on a freshly installed Bazzite system has not been tested. Check dependencies again when changing GPU, distribution or LACT version.

`bash tests/run.sh` runs staging, offline release checks and both UI languages on the reference PC. · Der Testlauf prüft Installation im Testordner, simulierte Updates und beide Sprachen auf dem Referenzrechner.

Test the SDL window and input loop on a virtual UHD display · Test auf einem virtuellen UHD-Bildschirm

```bash
COUCH_SENSORS_TEST_SCREEN=3840x2160 xvfb-run -a -s "-screen 0 3840x2160x24" python3 tests/controller.py
```
