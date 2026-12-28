# Contributing

Thanks for helping improve the living-room experience on Bazzite.

For a bug or feature idea, [open an issue](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/issues). Include the version, hardware, controller connection, steps to reproduce and expected and actual results. Remove personal details. For vulnerabilities, use [private reporting](SECURITY.md).

1. Fork the repository and create a branch from `main`. Keep each change focused.
2. Keep Gaming Mode usable with a controller. Provide English and German text for new controls. For overlay changes, check readability on a TV and consider the performance cost while hidden.
3. Run `bash tests/run.sh` on a compatible system. See [test coverage](docs/TESTS.md). For alert changes, use simulated readings and check each threshold separately and together. Avoid heating hardware for tests.
4. Open a pull request against `main`. Explain what changed, what you tested and what remains untested. For visual changes, include a screenshot with sample data if possible.

The maintainer decides which changes to merge.

# Mitwirken

Für Fehler und Ideen kannst du [ein Issue eröffnen](https://github.com/heedware/Couch-Sensors-for-Bazzite-Gamescope/issues). Nenne Version, Hardware, Controller-Verbindung, Schritte zum Nachstellen sowie das erwartete und tatsächliche Verhalten. Entferne persönliche Daten. Melde Sicherheitslücken [vertraulich](SECURITY.md).

1. Erstelle einen Fork und darin einen eigenen Zweig auf Basis von `main`. Beschränke jede Änderung auf ein Thema.
2. Achte auf vollständige Controller-Bedienung im Gaming Mode. Ergänze neue Bedienelemente auf Englisch und Deutsch. Prüfe beim OSD die Lesbarkeit am Fernseher und den Leistungsbedarf bei ausgeblendeter Anzeige.
3. Starte `bash tests/run.sh` auf einem kompatiblen System. Beachte den [Testumfang](docs/TESTS.md). Prüfe Temperaturwarnungen mit simulierten Werten einzeln und gemeinsam. Die Hardware kann dabei kühl bleiben.
4. Öffne einen Pull Request für `main`. Beschreibe die Änderung, deine Tests und offene Prüfpunkte. Bei sichtbaren Änderungen hilft ein Bildschirmfoto mit Beispieldaten.

Der Projektbetreiber entscheidet über die Übernahme.
