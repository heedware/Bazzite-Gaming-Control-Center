![Couch Sensors for Bazzite / Gamescope mit kompaktem OSD](docs/img/de/banner.png)

[English](README.md) · **Deutsch**　|　[Version 1.3.0 herunterladen](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/tag/v1.3.0)　|　[Installation](docs/INSTALL.de.md)　|　[Kompatibilität](docs/COMPATIBILITY.md)　|　[MIT](LICENSE)

# Couch Sensors for Bazzite / Gamescope

**Unabhängiges Community-Projekt von heedware.** Bazzite, Gamescope und GitHub sind nicht an der Entwicklung beteiligt.

**OSD-Einstellungen**

[![OSD-Einstellungen in Gamescope mit Live-Vorschau](docs/img/de/osd.png)](docs/img/de/overlay-settings-4k.png)

[OSD-Einstellungen in 4K](docs/img/de/overlay-settings-4k.png) · [Alle drei Bereiche ansehen](#osd-einstellungen) · [Umstieg von 1.1.x](docs/INSTALL.de.md#umstieg-von-11x)

## Spielen ohne Daueranzeige

Wenn die Lüfter mitten im Spiel lauter werden, reicht ein Druck auf **L3 + R3**. Oben rechts siehst du, wie viel Leistung die GPU aufnimmt, wie schnell die Lüfter drehen und wie warm der Hotspot ist. Drücke beide Sticks erneut und das Bild ist wieder frei.

**Auch bei ausgeblendetem OSD meldet sich Couch Sensors automatisch.** Steigt die CPU über **80 °C** oder der GPU-Hotspot über **90 °C**, erscheint die Anzeige für **fünf Sekunden**. Die betroffene Zahl leuchtet farbig auf. Eine neue Grenzüberschreitung eines anderen Sensors startet die Zeit erneut. Dauerhaft hohe Werte lösen keine Folge von Pop-ups aus.

![Automatische Temperaturwarnung mit simulierten Messwerten](docs/img/de/alerts.png)

Ich spiele mit dem Controller am Fernseher. Die MangoHud-Voreinstellungen im Gaming-Modus ließen mir zu wenig Spielraum bei Größe, Inhalt und Einblendzeit. Mit Couch Sensors kannst du das eigene OSD direkt in Gamescope anpassen. Die integrierte Anzeige kann ausgeschaltet bleiben.

## OSD-Einstellungen

Wechsle mit **L2 / R2** oder **LT / RT** zwischen drei Bereichen. Die Vorschau zeigt Änderungen sofort mit Beispielwerten. Alle Einstellungen bleiben lokal gespeichert.

[Darstellung in 4K](docs/img/de/overlay-settings-4k.png) · [Messwerte in 4K](docs/img/de/metrics.png) · [Warnungen in 4K](docs/img/de/warnings.png)

**Darstellung** – Wenn die Anzeige eine Minikarte verdeckt, wähle eine andere Ecke und stelle den Randabstand ein. Größe, Deckkraft und Kompaktmodus bestimmen, wie viel Platz die Anzeige einnimmt. Die optionale OLED-Pixelverschiebung bewegt sie alle zwei Minuten um wenige Pixel. Lüfteranimation und Tastaturkürzel sind separat einstellbar.

| Messwerte | Warnungen |
|---|---|
| ![Auswahl einzelner Sensoren](docs/img/de/metrics.png) | ![Einstellungen für Warnfarben und Temperaturen](docs/img/de/warnings.png) |
| Wähle FPS, CPU- und GPU-Temperatur, Watt je Chip, Hotspot, VRAM und Lüfterdrehzahl einzeln aus. Freie Zeilen verschwinden. Den FPS-Verlauf kannst du separat ausblenden. | Wähle Grenzen für CPU, GPU, Hotspot und VRAM. GPU und VRAM sind zunächst aus. Stelle die Dauer von 2 bis 20 Sekunden und die Pause je Sensor von 0 bis 300 Sekunden ein. |

Ein ausgeblendeter Temperaturwert erscheint bei seiner Warnung trotzdem. Im Modus **Gelb / Rot** bestimmst du, wie viele Grad über der Grenze die Zahl rot wird. Eine Warnpause der CPU unterdrückt keine Hotspot-Warnung. Die Anzeige ersetzt keinen Überhitzungsschutz.

## Was passiert nach einer Stunde Spielen?

![Temperaturkurven einer Spielsitzung](docs/img/de/history.png)

Die App erfasst während erkannter Steam-Spiele alle drei Sekunden eine Messung. Vergleiche die **letzten zehn Spielstarts** auf einer Seite. Öffne eine Sitzung, um an der Kurve zu erkennen, ob eine Temperatur kurz hochgesprungen ist oder länger oben blieb. Auf dem KDE-Desktop kannst du auch manuell aufzeichnen und CSV-Dateien auswerten.

| Grafikkarte und Kühlung | Absturzberichte |
|---|---|
| ![Grafikkarte mit Zero RPM](docs/img/de/gpu.png) | ![Übersicht der Unreal-Berichte](docs/img/de/reports.png) |
| Stelle über LACT den Spannungsversatz und das Powerlimit in Schritten von 5 mV und 5 W ein. Bei unterstützten Karten erlaubt **Zero RPM** den Lüfterstillstand bei niedriger Temperatur. Prüfe deinen Entwurf vor dem befristeten Test. | Vergleiche bei *Cronos: The New Dawn* und *SILENT HILL: Townfall* lokale Unreal-Berichte mit normalen Spielenden. So erkennst du etwa, ob bereits ein Beenden angefordert war. Ein Prozessende allein belegt keinen Absturz. |

> Instabile GPU-Werte können das Spiel oder den Rechner zum Absturz bringen. Sichere deine Arbeit vor dem Test. Die automatische Rücknahme setzt voraus, dass LACT und das System reagieren.

## Controller-Belegung

![System mit Xbox-Tastenvorschau](docs/img/de/system.png)

Unter **System** wählst du PlayStation oder Xbox, stellst die Sprache ein und prüfst auf Wunsch Updates. Ein echter Xbox-Controller wurde bisher nicht getestet.

| PlayStation | Xbox | Aktion |
|---|---|---|
| L3 + R3 | LS + RS | OSD im Spiel ein- und ausblenden |
| L1 / R1 | LB / RB | Hauptreiter wechseln |
| L2 / R2 | LT / RT | OSD-Untermenü wechseln |
| Steuerkreuz | Steuerkreuz | Auswählen und ändern |
| ✕ / ○ | A / B | Bestätigen oder zurück |
| △ | Y | Automatische Warnungen umschalten |
| □ | X | Im OSD den aktuellen Bereich zurücksetzen, bei der Grafikkarte Standardwerte für mV und Watt vormerken |

Das Spiel empfängt Stick-Klicks und die optionale Tastaturtaste ebenfalls. Gamescope meldet FPS in Abständen. Ein Strich bedeutet, dass gerade kein verwertbarer Messwert vorliegt. Die Bilder zeigen Beispieldaten.

## Installation

Entwickelt für **Bazzite KDE, natives Steam, Gamescope, eine AMD Radeon, Ryzen und einen USB-DualSense**. Bitte prüfe vorab die [Kompatibilitätsliste](docs/COMPATIBILITY.md). Dies ist ein unabhängiges Community-Projekt.

1. [Release-ZIP](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/download/v1.3.0/Couch-Sensors-for-Bazzite-Gamescope-v1.3.0.zip) und [Prüfsumme](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/download/v1.3.0/SHA256SUMS) herunterladen. Nach der [Installationsanleitung](docs/INSTALL.de.md) prüfen und entpacken.
2. Steam im Desktop-Modus starten. Die Konsole im entpackten Ordner öffnen und die folgenden Befehle als normaler Benutzer ausführen.
3. In den Gaming-Modus wechseln und **Couch Sensors** (bisherige Verknüpfungen ggf. *Sensorverlauf*) in Steam öffnen. Die Messdienste starten unabhängig von der App.

```bash
bash check.sh
bash install.sh
bash steam.sh
```

## Optionaler ChatGPT-Starter

![Controllerhilfe für Spracheingabe, Senden und Maus](docs/img/de/controller.png)

Für die separat installierte ChatGPT-Desktop-App den zweiten Befehl durch `bash install.sh --chatgpt` ersetzen. Dreieck startet und stoppt das Diktat. Viereck löst Enter aus. Prüfe vorher, welches Feld aktiv ist. Mit dem linken Stick bewegst du die Maus, mit Kreuz klickst du und mit dem rechten Stick scrollst du. R1 zeigt die Tastenhilfe.

## Datenschutz und Wartung

Messungen und Absturzberichte bleiben lokal. Die Updateprüfung kontaktiert GitHub nur auf Wunsch. Die optionale ChatGPT-App verwendet ihr eigenes Konto und ihre eigene Netzwerkverbindung. Prüfe Protokolle vor einer Veröffentlichung auf private Angaben.

[Mitwirken](CONTRIBUTING.md) · [Sicherheitslücke vertraulich melden](SECURITY.md)

[Wiederherstellung, Update und Rückbau](docs/INSTALL.de.md) · [Testumfang](docs/TESTS.md) · [Versionshistorie](CHANGELOG.md) · [Problem melden](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/issues)

[MIT-Lizenz](LICENSE). Fremdsoftware, Spielnamen und Marken gehören ihren jeweiligen Inhabern. Bazzite, Valve, MangoHud, LACT, Sony und OpenAI sind keine Herausgeber dieses Projekts.
