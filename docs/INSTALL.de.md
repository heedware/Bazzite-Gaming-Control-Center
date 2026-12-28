# Wiederherstellung auf Bazzite

[Projektübersicht](../README.de.md) · [English](INSTALL.en.md)

## 1 · Vorbereiten

Für Bazzite KDE mit nativem Steam, Gamescope und DualSense. Referenzsystem ist ein Ryzen 7 5800X3D mit einer RX 9070 XT. Version 1 erwartet genau eine über amdgpu gemeldete Karte, k10temp, einen zugänglichen Spannungsoffset und ein Powerlimit. Die CPU-Leistung benötigt zenergy. Das OSD verwendet XWayland und Gamescopes Statistikkanal.

Installiere Bazzite, starte Steam einmal und melde dich an. LACT mit laufendem Dienst ist für die GPU-Steuerung erforderlich. Die Anbindung wurde mit **0.10.2** entwickelt. Für die optionale Spracheingabe muss die Desktop-App unter `/usr/bin/chatgpt` installiert sein.

## 2 · Prüfen und installieren

Lade im [GitHub-Release](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/tag/v1.3.0) das Archiv **Couch-Sensors-for-Bazzite-Gamescope-v1.3.0.zip** und **SHA256SUMS** in denselben Ordner. Dort kannst du die Datei mit `sha256sum -c SHA256SUMS` prüfen. Entpacke sie und öffne den Ordner mit der Datei VERSION in Konsole.

```bash
bash check.sh
bash install.sh --chatgpt
bash steam.sh
```

Ohne ChatGPT entfällt `--chatgpt`. Nutze dein normales Konto. Die Prüfung erwartet Python 3, GTK 4 mit PyGObject, Cairo, D-Bus, evdev, Python-Xlib und SDL2. Die Skripte laden keine fehlenden Systempakete nach. Bricht die Prüfung ab, kläre die fehlende Komponente vor der Installation.

Der Installer kopiert die App nach `~/.local/share/sensorverlauf`, den optionalen Starter nach `~/.local/share/chatgpt-steam` und drei Benutzerdienste nach `~/.config/systemd/user`. Bereits vorhandene, fremde Dateien führen zum Abbruch. Auf dem ursprünglichen PC ist keine Neuinstallation nötig. Eine bestehende manuelle Installation wird nicht automatisch übernommen.

Steam fügt die Anwendungen über `steamos-add-to-steam` hinzu. Bei mehreren Steam-Konten die Desktop-Dateien in den beiden App-Ordnern manuell als Steam-fremde Anwendungen auswählen. Das Skript überschreibt weder Steam-Datenbanken noch vorhandene Bilder.

## 3 · Prüfen

Wechsle erneut in den Gaming-Modus. Starte ein Spiel, schalte mit L3 + R3 das OSD ein, beende das Spiel und öffne Couch Sensors. Die neue Sitzung sollte oben stehen. Die App startet ohne automatische Änderung von Spannung oder Powerlimit.

```bash
systemctl --user is-enabled sensorverlauf-auto.service sensorverlauf-osd.service spiel-absturzmonitor.service
journalctl --user -u sensorverlauf-osd.service -n 25
```

Auf dem Desktop dürfen die beiden Gamescope-Dienste inaktiv sein. Der Absturzmonitor sucht die beiden Spiele in der Standardbibliothek. Er hält bis zu 20 Unreal-Berichte sowie zehn Spielenden lokal vor. Ein Spielende allein belegt keinen Absturz.

## Eigene Daten

Sichere vor einer Neuinstallation bei Bedarf die folgenden Dateien auf einem separaten, geschützten Datenträger. Die Pfade beziehen sich auf `~/.local/share/sensorverlauf/`.

| Inhalt | Pfad |
|---|---|
| Anzeige und Warnungsstatus | `osd.json`, falls vorhanden auch `hotspot-aus` |
| Automatische Messungen | `sitzungen/` |
| Berichte | `berichte/` – bei einer Verknüpfung den Inhalt des Zielordners sichern |
| Manuelle Aufnahmen | `Sensoren-*.csv` im bisherigen App- oder Arbeitsordner |

Kopiere diese Daten nach der Installation vor der ersten Spielrunde zurück. LACT-Werte separat notieren und auf der neuen Installation prüfen. Das optionale 500-MB-Journal war eine eigene Systemanpassung. Die Vorlage in [journal.conf](journal.conf) lässt sich bei Bedarf mit `sudo install -D -m 644 docs/journal.conf /etc/systemd/journald.conf.d/90-local-size.conf` installieren. Vorhandene Anpassungen vorher prüfen. Die Änderung gilt ab dem nächsten Neustart.

## Aktualisieren und entfernen

Für eine durch diese Skripte verwaltete Installation im neuen Versionsordner `bash update.sh` starten. Ein älterer Release kann auf demselben Weg eingespielt werden, sofern die Datenformate kompatibel sind. Schließe vorher die App und sichere deine Daten. Alle Dienste und Dateien der Installation sind in `~/.local/share/couch-sensors/manifest.json` erfasst. Bestehende Installationen behalten den bisherigen Speicherort.

`bash uninstall.sh` deaktiviert die verwalteten Dienste und entfernt die verwalteten App-Dateien. Eigene Messdaten und Einstellungen bleiben liegen. Entferne die Steam-Verknüpfungen in Steam über Verwalten. Eine separat angelegte Journalregel bleibt bestehen.

Ab v1.2.0 kannst du im Gaming Mode unter **System** die Update-Zeile auswählen. Mit Kreuz oder A prüfst du GitHub und bestätigst die gewünschte Version. Die App prüft die SHA-256-Prüfsumme von GitHub und setzt unveränderte verwaltete Dateien voraus. Bei geänderter Dateiliste nutze das manuelle Update oben. Starte den Rechner danach neu.

## Umstieg von 1.1.x

Die GitHub-Adresse hat sich geändert. Der alte Updater prüft den bisherigen Projektnamen. Lade daher einmalig das [neue Release](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/latest) herunter und prüfe das ZIP wie in Abschnitt 2. Schließe die App und sichere deine Daten. Öffne im Desktop-Modus den entpackten Ordner und starte bei einer verwalteten Installation `bash update.sh`. Starte den Rechner neu. Die bisherigen Datenpfade bleiben erhalten. Ab 1.2.0 prüft die App die neue Adresse.
