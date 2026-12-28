![Couch Sensors for Bazzite / Gamescope mit kompaktem OSD](docs/img/de/banner.png)

[English](README.md) · **Deutsch**　|　[Version 1.2.0 herunterladen](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/tag/v1.2.0)　|　[Installation](docs/INSTALL.de.md)　|　[Kompatibilität](docs/COMPATIBILITY.md)　|　[MIT](LICENSE)

# Couch Sensors for Bazzite / Gamescope

**Unabhängiges Community-Projekt von heedware.** Bazzite, Gamescope und GitHub sind nicht an der Entwicklung beteiligt.

[OSD-Einstellungen in 4K](#osd-einstellungen) · [Umstieg von 1.1.x](docs/INSTALL.de.md#umstieg-von-11x)

## Vom Sofa aus spielen und die Temperaturen im Blick behalten

Du spielst auf dem Fernseher und möchtest wissen, ob die Grafikkarte nach einer Stunde noch kühl bleibt? Lass das Bild beim Spielen frei. **Couch Sensors meldet sich für fünf Sekunden, wenn eine Temperatur deine Grenze überschreitet.** Du kannst die Werte auch jederzeit mit **L3 + R3** einblenden.

| Was du wissen möchtest | So hilft dir Couch Sensors |
|---|---|
| Warum wird der PC gerade lauter? | Vergleiche GPU-Watt, Temperatur und Lüfterdrehzahl direkt im Spiel. Das Lüftersymbol dreht sich bei gemeldeter Drehzahl und steht bei 0 U/min still. |
| War die hohe Temperatur nur eine kurze Spitze? | Schau dir später die Kurve, den Durchschnitt und das Maximum der letzten zehn erkannten Spielsitzungen an. Starts der eigenen App belegen keinen Platz in dieser Liste. |
| Hat sich ein anderes Powerlimit gelohnt? | Vergleiche dieselbe Spielszene vor und nach der Änderung. Prüfe während des Spiels FPS und Watt, danach die Temperaturkurven. |
| Das OSD verdeckt Teile des Spiels? | Passe Größe und Deckkraft mit dem Controller an. Die Vorschau zeigt sofort, ob die Anzeige vom Sofa aus lesbar bleibt. |

Ich spiele mit dem DualSense am Fernseher. Die eingebauten MangoHud-Voreinstellungen im Gaming-Modus waren mir zu starr. Ich wollte weniger Zahlen, eine kleinere Anzeige und selbst bestimmen, **wann** sie erscheint. Am liebsten wollte ich das direkt vom Sofa aus einstellen.

MangoHud selbst bietet viele Konfigurationsmöglichkeiten. Dieses Projekt ist eine Alternative für alle, denen die über den Gaming-Modus erreichbaren Voreinstellungen nicht zusagen. Das eigene OSD lässt sich **direkt in Gamescope mit dem Controller anpassen**. Die integrierte Anzeige kann ausgeschaltet bleiben.

## Automatische Temperaturwarnung bei ausgeblendetem OSD

![Beispiel mit orange hervorgehobener CPU- und Hotspot-Temperatur](docs/img/de/alerts.png)

Stell dir vor, die CPU erreicht mitten im Spiel **82 °C**. Das OSD erscheint oben rechts, hebt die CPU-Temperatur orange hervor und verschwindet nach fünf Sekunden wieder. Du kannst weiterspielen.

| Auslöser | Verhalten mit den Standardeinstellungen |
|---|---|
| CPU steigt über **80 °C** | Die CPU-Temperatur leuchtet orange. |
| GPU-Hotspot steigt über **90 °C** | Die Hotspot-Temperatur leuchtet orange. |
| VRAM über deiner eigenen Grenze | Optional. Die Speichertemperatur leuchtet orange. |
| Beide Werte liegen über ihrer Grenze | Beide Zahlen sind im selben OSD hervorgehoben. |
| Während der Warnung wird eine weitere Grenze überschritten | Die fünf Sekunden beginnen erneut. |
| Ein Wert bleibt dauerhaft zu hoch | Eine erneute Warnung für diesen Sensor erscheint erst, wenn der Wert auf die Grenze oder darunter fällt und danach wieder darüber steigt. |

**Dreieck** schaltet in der App die automatischen Warnungen ein und aus. Schwellen und Dauer lassen sich anpassen. Ein mit **L3 + R3** geöffnetes OSD bleibt sichtbar, bis du es wieder schließt. Die Warnungen sind Hinweise und ersetzen keinen Überhitzungsschutz.

## OSD-Einstellungen

![OSD-Einstellungen mit Beispielwerten](docs/img/de/overlay-settings-4k.png)

[In voller 4K-Auflösung öffnen](docs/img/de/overlay-settings-4k.png)

**VRAM-Warnung** – Wähle „VRAM über“ und drücke ✕. Die Einstellung startet bei 90 °C. Links und rechts ändern den Wert in Schritten von 1 °C zwischen 60 und 110 °C. Mit ✕ schaltest du sie wieder aus. Die automatischen Warnungen müssen eingeschaltet sein.

**Manuell einblenden** – Drücke L3 und R3 zusammen oder wähle unter „Tastaturbelegung“ eine einzelne Taste. Im Bild ist F8 ein Beispiel. Das Spiel empfängt die Taste ebenfalls. VRAM-Warnung und Tastaturbelegung sind anfangs ausgeschaltet.

Mit dem Steuerkreuz änderst du **Größe, Deckkraft, CPU-Grenze, Hotspot-Grenze und Anzeigedauer**. Die Vorschau zeigt die Warnfarben mit Beispielwerten. Änderungen werden sofort lokal gespeichert.

Das OSD zeigt FPS mit Verlauf, CPU- und GPU-Temperatur, Wattzahlen, Hotspot, VRAM-Temperatur und GPU-Lüfterdrehzahl. Fehlt ein Wert, erscheint ein Strich. Die CPU-Leistung wird aus der verbrauchten Energie berechnet. Die FPS kommen von Gamescope und können vom Zähler im Spiel abweichen.

Gamescope liefert FPS in Abständen. Kurze Pausen überbrückt das OSD mit dem letzten Messwert. Beim Start und bei längerem Signalausfall erscheint ein Strich.

## Nach dem Spielen

| Sensorverlauf | Grafikkarte |
|---|---|
| [![Vier Temperaturkurven](docs/img/de/history.png)](docs/img/de/history.png) | [![LACT mit Spannungsoffset und Powerlimit](docs/img/de/gpu.png)](docs/img/de/gpu.png) |
| Alle drei Sekunden ein Messpunkt während erkannter Steam-Spiele. Vergleiche die letzten zehn Sitzungen mit Mittel- und Spitzenwerten. Auf dem KDE-Desktop kannst du die CSV-Dateien öffnen und manuelle Messungen starten. | Spannungsoffset und Powerlimit in 5-mV- und 5-W-Schritten vorbereiten. Vor dem befristeten LACT-Test siehst du beide Änderungen. Du kannst sie bestätigen oder verwerfen. Viereck merkt die beiden Werkswerte vor. |
| **Absturzberichte** | **System und Updates** |
| [![Unreal-Berichte nach Spiel und Phase](docs/img/de/reports.png)](docs/img/de/reports.png) | [![Sprachauswahl und freiwillige Updateprüfung](docs/img/de/system.png)](docs/img/de/system.png) |
| Lies die lokalen Unreal-Berichte für *Cronos: The New Dawn* und *SILENT HILL: Townfall*. Prüfe, ob das Spiel bereits beendet wurde, und vergleiche die Aufruflisten und Journalmeldungen mit anderen Spielenden. | Wähle Automatisch, English oder Deutsch. Suche auf Wunsch nach stabilen GitHub-Versionen, prüfe die angebotene Version und bestätige erst dann die Installation. |

Alle Bilder zeigen Beispieldaten. Anklicken öffnet die große Ansicht.

> **GPU-Tuning ist optional.** Instabile Werte können das Spiel oder den Rechner zum Absturz bringen. Speichere vorher offene Arbeit. Die automatische Rücknahme setzt voraus, dass LACT und das System weiterlaufen.

## DualSense-Steuerung

| Taste | Funktion |
|---|---|
| L3 + R3 zusammen | OSD im Spiel ein- oder ausblenden. Beide Tasten bleiben im Spiel aktiv. |
| L1 / R1 | Zwischen den fünf Bereichen wechseln |
| Steuerkreuz | Sitzung auswählen, Kurve isolieren, Werte ändern oder blättern |
| Kreuz / Kreis | Öffnen oder bestätigen / zurück oder verwerfen |
| Dreieck | Temperaturwarnungen umschalten |
| Viereck | Je nach Menü Werkswerte vormerken, OSD zurücksetzen oder Spielenden vergleichen |

## Installation

Entwickelt für **Bazzite KDE, natives Steam, Gamescope, eine AMD Radeon, Ryzen und einen USB-DualSense**. Bitte prüfe vorab die [Kompatibilitätsliste](docs/COMPATIBILITY.md). Dies ist ein unabhängiges Community-Projekt.

1. [Release-ZIP](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/download/v1.2.0/Couch-Sensors-for-Bazzite-Gamescope-v1.2.0.zip) und [Prüfsumme](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/releases/download/v1.2.0/SHA256SUMS) herunterladen. Nach der [Installationsanleitung](docs/INSTALL.de.md) prüfen und entpacken.
2. Steam im Desktop-Modus starten. Die Konsole im entpackten Ordner öffnen und die folgenden Befehle als normaler Benutzer ausführen.
3. In den Gaming-Modus wechseln und **Sensorverlauf** in Steam öffnen. Die Messdienste starten unabhängig von der App.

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
