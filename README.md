![Bazzite Gaming Control Center mit dem kompakten Leistungsfenster](docs/img/banner.png)

**Deutsch** · [English](README.en.md)　|　[Installation und Rückbau](docs/INSTALL.de.md)　|　[Release v1.0.0](https://github.com/heedware/Bazzite-Gaming-Control-Center/releases/tag/v1.0.0)

# Bazzite Gaming Control Center

**Wie heiß wurde die GPU gestern beim Spielen?** Öffne *Sensorverlauf* in der Steam-Bibliothek, wähle das Spiel und drücke Kreuz. Die Kurven zeigen dir, wann die Temperaturen gestiegen sind und ob der Hotspot nur kurz oder über mehrere Minuten warm blieb.

Die App ist für einen Bazzite-PC am Fernseher entwickelt. Mit dem DualSense erreichst du alle vier Bereiche direkt in Gamescope. Im KDE-Desktop kannst du dieselben Aufzeichnungen mit der Maus untersuchen.

## Vier Ansichten für den Fernseher

| **01　Sensorverlauf** | **02　Grafikkarte** |
|---|---|
| [![Temperaturkurven mit vier Sensoren](docs/img/history.png)](docs/img/history.png) | [![Spannung und Powerlimit mit LACT](docs/img/gpu.png)](docs/img/gpu.png) |
| Die letzten zehn Steam-Spielstarts mit GPU, Hotspot, Grafikspeicher und CPU. Links und rechts blenden einzelne Kurven ein. | Spannungsoffset und Powerlimit in 5-mV- und 5-W-Schritten vorbereiten. LACT übernimmt den befristeten Test. |
| **03　OSD-Einstellungen** | **04　Absturzberichte** |
| [![Vorschau der Warnfarben](docs/img/osd.png)](docs/img/osd.png) | [![Liste der Unreal-Berichte](docs/img/reports.png)](docs/img/reports.png) |
| Größe, Deckkraft, Warnschwellen und Dauer mit Vorschau einstellen. Deine Auswahl bleibt lokal erhalten. | Berichte für *Cronos: The New Dawn* und *SILENT HILL: Townfall* prüfen. Die Anzeige unterscheidet Abstürze beim Beenden von anderen Abstürzen. |

*Die Bilder zeigen die Oberfläche mit Beispieldaten. Anklicken öffnet die große Ansicht.*

## Während des Spiels

**L3 + R3** blendet das eigene OSD oben rechts ein oder aus. Du siehst FPS samt Verlauf, CPU- und GPU-Leistung, Temperaturen und GPU-Lüfterdrehzahl. Die normale Belegung beider Sticks bleibt aktiv.

Wenn die CPU **80 °C** oder der GPU-Hotspot **90 °C** überschreitet, erscheint das OSD standardmäßig fünf Sekunden lang. Orange kennzeichnet den betroffenen Wert. Das sind einstellbare Hinweise, keine Abschaltgrenzen. Fehlende Messwerte erscheinen als Strich.

| DualSense | Aktion in Sensorverlauf |
|---|---|
| L1 / R1 | Menü wechseln |
| Steuerkreuz | Auswählen, Werte ändern oder Berichte lesen |
| Kreuz / Kreis | Öffnen oder bestätigen / zurück oder verwerfen |
| Dreieck | Temperaturwarnungen umschalten |
| Viereck | Je nach Menü Werkswerte vormerken, OSD zurücksetzen oder Spielenden anzeigen |

## Nach einer Neuinstallation

Lade das Paket aus dem [privaten Release](https://github.com/heedware/Bazzite-Gaming-Control-Center/releases/tag/v1.0.0) und entpacke es. Öffne im entpackten Ordner die Konsole. Starte Steam und melde dich an.

```bash
bash check.sh
bash install.sh
bash steam.sh
```

Danach erneut in den Gaming-Modus wechseln. Lies vorab die [Voraussetzungen und Wiederherstellung](docs/INSTALL.de.md). Für den optionalen ChatGPT-Starter verwende beim ersten Installieren `bash install.sh --chatgpt` anstelle des zweiten Befehls.

> Die Installation verändert keine GPU-Werte. Beim Abstimmen der Karte können instabile Einstellungen zu Abstürzen führen. Speichere offene Arbeit vor dem Test. Der Countdown schützt nur, solange LACT und der Rechner weiterlaufen.

## Optional · ChatGPT mit dem DualSense

![Tastenhilfe für den ChatGPT-Starter](docs/img/controller.png)

Der Starter nutzt eine lokal installierte ChatGPT-App. Dreieck schaltet die Diktierfunktion um. Prüfe den Text, bevor du mit Viereck Enter auslöst. R1 zeigt die Bedienhilfe. Die Anmeldung und die Mikrofonfreigabe erfolgen in deiner eigenen Sitzung.

## Was diese Sicherung enthält

Der Quellcode, die Dienste, Bibliotheksgrafiken, Installationsskripte und Anleitungen gehören zu dieser Version. Kontodaten, Temperaturdateien, echte Absturzberichte, die persönliche LACT-Konfiguration und Unterhaltungen bleiben außerhalb des Projekts. [Persönliche Daten separat sichern](docs/INSTALL.de.md#eigene-daten).

[Versionshistorie](CHANGELOG.md) · [Testumfang](docs/TESTS.md) · [English guide](docs/INSTALL.en.md)
