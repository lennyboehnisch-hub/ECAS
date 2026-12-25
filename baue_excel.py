"""Baut aus einem ECAS-Export (SQLite) eine handytaugliche Excel-Datei.

Aufruf:  python3 -I baue_excel.py <ecas-export.db> <ziel.xlsx>
Aufbau der Mappe: siehe UEBERSICHT.md
"""
import sqlite3, sys, datetime as dt
from openpyxl import Workbook
from openpyxl.chart import BarChart, ScatterChart, Reference, Series
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation

NEU = 300          # freie Zeilen im Blatt "Eingabe" (für alle Zähler zusammen)
EXTRA = 150        # Platz für neue Werte je Zähler-Tabelle
MONATE, JAHRE = 24, 14   # Fenster der Balkendiagramme (rollt mit dem neuesten Wert)
TAB = 50           # Kopfzeile der Wertetabelle; darüber liegen die Diagramme

F = lambda **k: Font(name="Arial", **k)
KOPF = PatternFill("solid", fgColor="1F4E78")
EIN = PatternFill("solid", fgColor="FFF2CC")   # gelb = hier eintragen
LINIE = Border(bottom=Side(style="thin", color="D9D9D9"))
DATUM = "dd.mm.yy"

# ---------- Daten lesen (nur lesend) ----------
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
zaehler = []
for i, name, unit, cost, fcost in con.execute(
        "select _id,name,units,cost,fcost from meter order by _id"):
    werte = [(dt.datetime.fromisoformat(d), v, c or "") for d, v, c in con.execute(
        "select date,value,comment from reading where meterid=? order by date", (i,))]
    preis = float(cost) if cost not in (None, "") else None
    if unit == "€":           # "Auto Teile": der Wert ist schon Geld
        preis = None
    zaehler.append(dict(name=name, unit={"KWh": "kWh", "m3": "m³"}.get(unit, unit),
                        preis=preis, grund=float(fcost or 0), werte=werte))

def kopf(ws, zeile, titel):
    """Blaue Kopfzeile schreiben."""
    for s, t in enumerate(titel, 1):
        c = ws.cell(zeile, s, t)
        c.font, c.fill = F(bold=True, color="FFFFFF"), KOPF
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

def breiten(ws, werte):
    for sp, b in werte.items():
        ws.column_dimensions[sp].width = b

# ---------- Blätter anlegen (Reihenfolge = Reiter am Handy) ----------
wb = Workbook()
ein = wb.active; ein.title = "Eingabe"
blaetter = [wb.create_sheet(z["name"]) for z in zaehler]
pr = wb.create_sheet("Preise"); daten = wb.create_sheet("Daten")
calc = wb.create_sheet("Berechnung"); calc.sheet_state = "hidden"

# ---------- Preise (änderbar) ----------
kopf(pr, 1, ["Zähler", "€ je Einheit", "Grundpreis €/Jahr", "Einheit"])
for r, z in enumerate(zaehler, 2):
    for s, v in enumerate([z["name"], z["preis"], z["grund"] if z["preis"] else None, z["unit"]], 1):
        c = pr.cell(r, s, v); c.font = F(color="0000FF" if s in (2, 3) else "000000")
        if s in (2, 3): c.fill = EIN
    pr.cell(r, 2).number_format = "0.0000"; pr.cell(r, 3).number_format = "0.00"
pr.cell(len(zaehler) + 3, 1, "Quelle: ECAS-Export. Grundpreis als Jahresbetrag angenommen. "
        "Änderungen gelten auch rückwirkend.").font = F(italic=True, size=9)
breiten(pr, {"A": 24, "B": 13, "C": 18, "D": 9})

# ---------- Daten: kompletter ECAS-Verlauf, je Zähler ein Block ----------
kopf(daten, 1, ["Zähler", "Datum", "Stand", "Kommentar"])
r = 2
for z in zaehler:
    z["von"] = r
    for d, v, k in z["werte"]:
        for s, x in enumerate([z["name"], d, v, k], 1):
            daten.cell(r, s, x).font = F(color="0000FF")
        daten.cell(r, 2).number_format = "dd.mm.yy hh:mm"
        r += 1
    z["bis"] = r - 1
daten.freeze_panes = "A2"
breiten(daten, {"A": 22, "B": 15, "C": 10, "D": 26})

# ---------- Eingabe: ein Wert pro Zeile, nichts zu scrollen ----------
ein["A1"] = "Neuer Wert: gelbe Zeile ausfüllen (Zähler, Datum, Stand). Nächster Wert = nächste freie Zeile."
ein["A1"].font = F(bold=True); ein["A1"].alignment = Alignment(wrap_text=True, vertical="top")
ein.merge_cells("A1:E1"); ein.row_dimensions[1].height = 44
ein["A2"] = "Beispiel: Wasser | heute | 1234"; ein["A2"].font = F(italic=True, size=9, color="808080")
kopf(ein, 3, ["Zähler", "Datum", "Stand", "Zuletzt", "Kommentar"])
E1, E2 = 4, 3 + NEU
for r in range(E1, E2 + 1):
    for s in range(1, 6):
        c = ein.cell(r, s); c.border = LINIE; c.font = F(color="0000FF"); c.fill = EIN
    ein.cell(r, 2).number_format = DATUM
    d = ein.cell(r, 4); d.fill = PatternFill(); d.font = F(color="808080")
    # "Zuletzt": neuester Stand aus den ECAS-Daten und früheren Eingaben
    treffer = "".join(f'IF($A{r}="{z["name"]}",\'{z["name"]}\'!$B${TAB+1},' for z in zaehler)
    ein.cell(r, 4).value = f'=IF($A{r}="","",{treffer}""' + ")" * len(zaehler) + ")"
    ein.row_dimensions[r].height = 22     # fingerfreundlich
ein.freeze_panes = "A4"
breiten(ein, {"A": 17, "B": 10, "C": 9, "D": 9, "E": 16})

dv = DataValidation(type="list", formula1=f"Preise!$A$2:$A${len(zaehler)+1}", allow_blank=True)
# Datumsliste: heute steht immer oben; ältere Daten dürfen auch getippt werden
for i in range(91):
    c = calc.cell(i + 1, 1, "=TODAY()" if i == 0 else f"=TODAY()-{i}"); c.number_format = "dd.mm.yyyy"
dd = DataValidation(type="list", formula1="Berechnung!$A$1:$A$91", allow_blank=True, showErrorMessage=False)
ein.add_data_validation(dv); ein.add_data_validation(dd)
dv.add(f"A{E1}:A{E2}"); dd.add(f"B{E1}:B{E2}")
# Hinweis, falls ein Stand kleiner als der bisherige neueste ist (Tippfehler?)
ein.conditional_formatting.add(f"C{E1}:C{E2}", FormulaRule(
    formula=[f'AND(ISNUMBER(C{E1}),ISNUMBER(D{E1}),C{E1}<D{E1})'],
    fill=PatternFill("solid", bgColor="F4B183")))

# ---------- je Zähler: Hilfsrechnung, Wertetabelle, Diagramme ----------
from openpyxl.utils import get_column_letter as L
for idx, (z, ws) in enumerate(zip(zaehler, blaetter)):
    name, nh = z["name"], len(z["werte"])
    N = nh + EXTRA
    basis = 3 + idx * 14                      # 14 Hilfsspalten je Zähler
    K, V, C, AD, AV, ACUM, ATAG, ML, MV, JL, JV, JK = (L(basis + i) for i in range(12))
    # Quelle: erst ECAS-Verlauf, dann alle Eingabezeilen
    for i in range(nh + NEU):
        r = i + 1
        if i < nh:
            q = z["von"] + i
            key, val, com = f"Daten!B{q}", f"Daten!C{q}", f'Daten!D{q}&""'
        else:
            q = E1 + i - nh
            key = (f'IF(AND(Eingabe!A{q}="{name}",ISNUMBER(Eingabe!B{q}),ISNUMBER(Eingabe!C{q})),'
                   f'Eingabe!B{q}+{q}/10000000,"")')   # Zeilennummer macht gleiche Tage eindeutig
            val, com = f"Eingabe!C{q}", f'Eingabe!E{q}&""'
        calc[f"{K}{r}"] = "=" + key; calc[f"{V}{r}"] = "=" + val; calc[f"{C}{r}"] = "=" + com
    keys = f"Berechnung!${K}$1:${K}${nh+NEU}"

    # Wertetabelle, neuester Eintrag oben
    ws["A1"] = f"{name} ({z['unit']})"; ws["A1"].font = F(bold=True, size=14)
    ws["A2"] = f"Wertetabelle ab Zeile {TAB}"; ws["A2"].font = F(size=9, color="0563C1", underline="single")
    ws["A2"].hyperlink = f"#'{name}'!A{TAB}"
    kopf(ws, TAB, ["Datum", "Stand", "Verbrauch", "Kosten €", "Kommentar"])
    p, g = f"Preise!$B${idx+2}", f"Preise!$C${idx+2}"
    for k in range(1, N + 1):
        r = TAB + k
        pos = f"MATCH(LARGE({keys},{k}),{keys},0)"
        ws[f"F{r}"] = f'=IF({k}>COUNT({keys}),"",{pos})'          # Hilfsspalte (ausgeblendet)
        ws[f"A{r}"] = f'=IF(F{r}="","",INDEX({keys},F{r}))'
        ws[f"B{r}"] = f'=IF(F{r}="","",INDEX(Berechnung!${V}$1:${V}${nh+NEU},F{r}))'
        ws[f"E{r}"] = f'=IF(F{r}="","",INDEX(Berechnung!${C}$1:${C}${nh+NEU},F{r}))'
        # Verbrauch = Differenz; bei kleinerem Stand (Zählertausch) zählt der neue Stand ab 0
        ws[f"C{r}"] = f'=IF(OR(F{r}="",F{r+1}=""),"",IF(B{r}<B{r+1},B{r},B{r}-B{r+1}))'
        ws[f"D{r}"] = f'=IF(OR(C{r}="",N({p})=0),"",C{r}*{p}+{g}*(A{r}-A{r+1})/365)'
        for sp, fmt in zip("ABCDE", [DATUM, "#,##0", "#,##0", "#,##0.00", "General"]):
            c = ws[f"{sp}{r}"]; c.number_format = fmt; c.font = F(); c.border = LINIE
    ws.column_dimensions["F"].hidden = True
    ws.freeze_panes = "A3"
    breiten(ws, {"A": 11, "B": 11, "C": 11, "D": 10, "E": 18})

    # Aufsteigende Reihe für Diagramme; leere Plätze wiederholen den letzten Punkt
    ende = TAB + N
    n = f"COUNT({keys})"
    for k in range(1, N + 1):
        t = f"MIN({k},{n})"                   # Position von alt nach neu
        q = f"({n}-{t}+1)"                    # dieselbe Position in der Tabelle (neu nach alt)
        calc[f"{AD}{k}"] = f"=INDEX('{name}'!$A${TAB+1}:$A${ende},{q})+MAX(0,{k}-{n})/1000000"
        calc[f"{AV}{k}"] = f"=INDEX('{name}'!$B${TAB+1}:$B${ende},{q})"
        verbrauch = f"N(INDEX('{name}'!$C${TAB+1}:$C${ende},{q}))"
        calc[f"{ACUM}{k}"] = "=0" if k == 1 else f"=IF({k}>{n},{ACUM}{k-1},{ACUM}{k-1}+{verbrauch})"
        calc[f"{ATAG}{k}"] = "=0" if k == 1 else (
            f"=IF({k}>{n},{ATAG}{k-1},{verbrauch}/MAX(1,{AD}{k}-{AD}{k-1}))")
        calc[f"{AD}{k}"].number_format = "mm.yy"
    xs, ys = f"${AD}$1:${AD}${N}", f"${ACUM}$1:${ACUM}${N}"

    def stand(t):
        """Formel: aufgelaufener Verbrauch zum Zeitpunkt t (linear zwischen Ablesungen)."""
        i = f"MATCH({t},{xs},1)"
        return (f"IF({t}<={AD}$1,0,IF({t}>={AD}${N},{ACUM}${N},INDEX({ys},{i})+"
                f"(INDEX({ys},{i}+1)-INDEX({ys},{i}))*({t}-INDEX({xs},{i}))/"
                f"(INDEX({xs},{i}+1)-INDEX({xs},{i}))))")
    neu = f"{AD}${N}"
    for i in range(MONATE):
        v = MONATE - 1 - i
        a = f"DATE(YEAR({neu}),MONTH({neu})-{v},1)"; b = f"DATE(YEAR({neu}),MONTH({neu})-{v}+1,1)"
        calc[f"{ML}{i+1}"] = f'=TEXT(MONTH({a}),"00")&"/"&RIGHT(YEAR({a}),2)'
        calc[f"{MV}{i+1}"] = f"={stand(b)}-{stand(a)}"
    for i in range(JAHRE):
        j = f"(YEAR({neu})-{JAHRE-1-i})"
        a, b = f"DATE({j},1,1)", f"DATE({j}+1,1,1)"
        tage = f"MAX(0,MIN({b},{neu})-MAX({a},{AD}$1))"   # abgedeckte Tage im Jahr
        calc[f"{JL}{i+1}"] = f'=""&{j}'
        calc[f"{JV}{i+1}"] = f"={stand(b)}-{stand(a)}"
        calc[f"{JK}{i+1}"] = f"={JV}{i+1}*N(Preise!$B${idx+2})+N(Preise!$C${idx+2})*{tage}/365"

    # ---- Diagramme, untereinander in Handybreite ----
    def rahmen(ch, titel):
        ch.title, ch.legend = titel, None
        ch.title.overlay = False
        ch.width, ch.height, ch.roundedCorners = 9.6, 5.6, False
        ch.x_axis.delete = ch.y_axis.delete = False
        return ch
    def linie(titel, spalte, farbe):
        ch = rahmen(ScatterChart(), titel)
        s = Series(Reference(calc, min_col=spalte, min_row=1, max_row=N),
                   Reference(calc, min_col=basis + 3, min_row=1, max_row=N), title=titel)
        s.graphicalProperties.line.solidFill = farbe; s.graphicalProperties.line.width = 19000
        s.marker.symbol = "none"; s.smooth = False
        ch.series.append(s); ch.x_axis.number_format = "mm.yy"
        ch.x_axis.scaling.min = int(z["werte"][0][0].toordinal() - 693594)
        return ch
    def balken(titel, lab, val, zeilen, farbe):
        ch = rahmen(BarChart(), titel)
        ch.add_data(Reference(calc, min_col=val, min_row=1, max_row=zeilen), titles_from_data=False)
        ch.set_categories(Reference(calc, min_col=lab, min_row=1, max_row=zeilen))
        ch.series[0].graphicalProperties.solidFill = farbe; ch.gapWidth = 40
        return ch
    u = z["unit"]
    liste = [linie(f"Zählerstand ({u})", basis + 4, "1F4E78"),
             balken(f"Verbrauch je Monat ({u})", basis + 7, basis + 8, MONATE, "2E75B6"),
             balken(f"Verbrauch je Jahr ({u})", basis + 9, basis + 10, JAHRE, "548235"),
             linie(f"Ø Verbrauch je Tag ({u})", basis + 6, "C55A11")]
    if z["preis"]:
        liste.append(balken("Kosten je Jahr (€)", basis + 9, basis + 11, JAHRE, "7030A0"))
    for i, ch in enumerate(liste):
        ws.add_chart(ch, f"A{4 + i * 9}")

wb.save(sys.argv[2])
