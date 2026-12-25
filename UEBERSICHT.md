# ECAS-Nachbau – Übersicht

**Wichtig:** Ins Git kommen nur Programmcode, niemals Zählerstände oder Exportdateien.

## Dateien
| Datei | Inhalt |
|---|---|
| `app.html` | Quelltext der App (einzige Stelle zum Ändern) |
| `baue_app.py` | `python3 -I baue_app.py <export.db>` erzeugt `docs/`, `index.html`, `ecas-daten.json` |
| `docs/` | Handy-App für GitHub Pages (ohne Daten, offline-fähig) – **erzeugt, nicht von Hand ändern** |
| `index.html` | Claude-Variante mit eingebauten Daten (nicht im Git) |
| `ecas-daten.json` | Datendatei zum Importieren am Handy (nicht im Git) |
| `baue_excel.py` | Excel-Variante |
| `test.py` | Test der Handy-App |

## Was ist wo umgesetzt (`app.html`)
| Funktion | Abschnitt / Funktion |
|---|---|
| Daten laden (eingebaut oder importiert) | 1. Daten |
| Verbrauch, Zählertausch, Skalierung, Kosten | 3. Rechnen (`reihe`, `stand`, `menge`) |
| Design umschalten (neu/alt) | ⚙ Einstellungen (`formEinstellungen`), Speicherschlüssel `ecas-design` |
| Neues Design (Standard) | CSS `body.neu`; 4b: `neuZaehler`, `neuWerte`, `neuTrend`, `neuStats` |
| Löschen direkt in der Liste (mit Rückfrage) | `neuWerte`, Aktion `weg` |
| Statistik: Wischen hoch/runter = monatsweise, seitlich = Jahr (ersetzt − und +) | 9. Ereignisse, `fenster` |
| Grün hinterlegte Werte nur im Jahresschnitt, Monatstabelle ohne Grün (altes Design) | CSS `.alt .schnitt td.w` |
| Umschalten kWh / € (Werte, Trend, Statistik) | `kopfWahl`, `auswahl`, `wertIn` |
| Zählerliste (altes Design) | `seiteZaehler` |
| Werteliste (altes Design) | `seiteWerte` |
| Trend (Kurve, Punkte) | `seiteTrend`, `trend` |
| Wischen und Zwei-Finger-Zoom im Trend | `gesten` |
| Feste Y-Skala (aus allen Werten, ändert sich nicht beim Wischen/Zoomen) | `trend` |
| Jahresdurchschnitt mit Vorjahresvergleich (Statistik) | `jahresschnitt`, `schnittTabelle` |
| Eingestellte Skala der Grafik bleibt gespeichert | 2. Zustand (`merkeGraph`, Schlüssel `ecas-graph`) |
| Statistik Tabelle/Balken (altes Design) | `seiteStats` |
| Auswahllisten, Menü bei langem Drücken | 5. Menüs |
| Grüne Standard-Farbmarkierung aller Werte (Schwarz weiter wählbar) | 1. Daten (`markiert`) |
| Wert hinzufügen, Zähler-Details | 6. Eingabeformulare |
| Speichern | 7. Speichern |
| CSV-Export/-Import, Datenimport, Sicherung | 8. Export, Import, Sicherung |
| Offline, App-Symbol | `baue_app.py` (Service Worker, Manifest, Icon) |

## Update veröffentlichen
1. `app.html` ändern, `python3 -I baue_app.py <export.db>`, `python3 test.py`.
2. Commit und Push auf `main`. GitHub Pages stellt `docs/` bereit: https://lennyboehnisch-hub.github.io/ECAS/
3. Am Handy die App schließen und neu öffnen (mit Internet). Die eingetragenen Werte bleiben erhalten.

`ids` (`b<nr>`, `m<nr>`) und die Speicherschlüssel `ecas-basis`/`ecas-aend` nicht umbenennen.

## Repository privat?
Mit GitHub Free schaltet "private" GitHub Pages ab. Die installierte App läuft dank Service Worker
(`baue_app.py`) aus dem Speicher weiter. Für ein Update: kurz auf Public stellen, Pages wieder
einschalten, App einmal mit Internet öffnen.
