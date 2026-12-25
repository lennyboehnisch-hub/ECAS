"""Setzt die Daten aus dem ECAS-Export in app.html ein -> index.html.
Aufruf: python3 -I baue_app.py <export.db>"""
import sqlite3, json, sys, os
hier = os.path.dirname(os.path.abspath(__file__))
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
meters = [dict(id=f"m{i}", name=n, unit={"KWh": "kWh", "m3": "m³"}.get(u, u), info=k or "",
               preis=float(c) if c and u != "€" else None, grund=float(f or 0) if c and u != "€" else 0)
          for i, n, u, k, c, f in con.execute("select _id,name,units,comment,cost,fcost from meter")]
readings = [dict(id=f"b{i}", m=f"m{m}", d=d, v=v, c=k or "", farbe=int(col), first=bool(int(fi)))
            for i, m, d, v, k, col, fi in con.execute(
                "select _id,meterid,date,value,comment,color,first from reading")]
daten = json.dumps(dict(meters=meters, readings=readings), ensure_ascii=False).replace("<", "\\u003c")
html = open(os.path.join(hier, "app.html"), encoding="utf-8").read().replace("/*DATEN*/", daten)
open(os.path.join(hier, "index.html"), "w", encoding="utf-8").write(html)
print(len(meters), "Zähler,", len(readings), "Werte,", len(html), "Bytes; Farben:",
      sorted({r["farbe"] for r in readings}))
