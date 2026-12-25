# ECAS-Nachbau – Übersicht

## Dateien
| Datei | Inhalt |
|---|---|
| `ECAS_Zaehler.xlsx` | Excel-Version (ohne Makros, fürs Handy) |
| `baue_excel.py` | Erzeugt die Excel aus dem ECAS-Export: `python3 -I baue_excel.py export.db ECAS_Zaehler.xlsx` |

## Was ist wo umgesetzt (Excel)
| Funktion | Blatt | Code in `baue_excel.py` |
|---|---|---|
| Neue Werte eintragen, Datums-Dropdown (heute oben) | Eingabe | Abschnitt "Eingabe" |
| Wertetabelle, neuester Wert oben (ab Zeile 50) | je Zähler | "Wertetabelle" |
| Diagramme (Stand, Monat, Jahr, pro Tag, Kosten) | je Zähler, oben | "Diagramme" |
| Preise und Grundpreise | Preise | "Preise" |
| Verlauf aus ECAS | Daten | "Daten" |
| Hilfsrechnungen | Berechnung (ausgeblendet) | "Hilfsrechnung" |

## Rechenregeln
- Verbrauch = neuer Stand minus vorheriger Stand. Ist der neue Stand kleiner (Zählertausch), zählt er ab 0.
- Monats- und Jahreswerte werden zwischen zwei Ablesungen linear verteilt.
- Kosten = Verbrauch × Preis + Grundpreis anteilig (Grundpreis als Jahresbetrag angenommen).
- Platz: 300 neue Einträge insgesamt, je Zähler-Tabelle 150 zusätzliche Zeilen.

# ECAS-App (Handy)

| Datei | Inhalt |
|---|---|
| `app.html` | Quelltext der App (Design, Rechnen, Oberfläche, Speichern) |
| `baue_app.py` | Setzt die Exportdaten ein -> `index.html` (veröffentlichte Seite) |
| `test.py`, `test_speichern.py` | Rauchtest der Reiter; Eintragen/Ändern/Löschen/Export |

## Was ist wo umgesetzt (`app.html`)
| Funktion | Abschnitt / Funktion |
|---|---|
| Daten laden, Basisdaten + Änderungen | 1. Daten |
| Verbrauch, Zählertausch, Kosten | 3. Rechnen (`reihe`, `stand`, `menge`) |
| Zählerliste | `seiteZaehler` |
| Wertetabelle (neuester oben) | `seiteWerte` |
| Verbrauchskurve | `seiteGraph`, `graph` |
| Statistik Tabelle/Balken | `seiteStats` |
| Wert und Zähler bearbeiten | `formWert`, `formZaehler` |
| Speichern, CSV-Export | 6. Speichern (`speichere`, `exportCsv`) |

## Hinweise
- Neue und geänderte Werte liegen in der Datenbank der Seite (`readings`, `meters`).
- Excel-Datei und App gleichen sich NICHT automatisch ab. Aus der App kommt man per CSV-Export nach Excel.

## Aktualisieren
1. Änderung in `app.html`, dann `python3 -I baue_app.py <export.db>` und die Tests.
2. `index.html` als neue Version derselben Seite hochladen (macht Claude): https://claude.ai/artifact/51azBGYdTT5getcsC7NgMd
3. Am Handy die Seite neu laden. Eingetragene Werte bleiben in der Datenbank erhalten.
4. Änderung in Git speichern. Exportdatei, `index.html` und Excel gehören nicht ins Git (`.gitignore`).

Wichtig: ids in der Datenbank beibehalten (`b<nr>`, `m<nr>`), sonst passen gespeicherte Werte nicht mehr.
