"""Erzeugt aus app.html die beiden App-Varianten und die Datendatei.

  docs/            eigenständige Handy-App (GitHub Pages), OHNE Daten
  index.html       Claude-Seite mit eingebauten Daten (nicht ins Git)
  ecas-daten.json  Datendatei zum Importieren am Handy (nicht ins Git)

Aufruf: python3 -I baue_app.py <export.db>
"""
import sqlite3, json, sys, os, hashlib, struct, zlib
hier = os.path.dirname(os.path.abspath(__file__))
pfad = lambda *n: os.path.join(hier, *n)
schreibe = lambda n, t: open(pfad(n), "w", encoding="utf-8").write(t)

con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
meters = [dict(id=f"m{i}", name=n, unit=u, info=k or "", waehrung=w or "€", vsf=int(vs), tsf=int(ts),
               preis=float(c) if c else None, grund=float(f) if f else 0)
          for i, n, u, k, c, f, w, vs, ts in con.execute(
              "select _id,name,units,comment,cost,fcost,currency,vsf,tsf from meter")]
readings = [dict(id=f"b{i}", m=f"m{m}", d=d, v=v, c=k or "", farbe=int(col), first=bool(int(fi)))
            for i, m, d, v, k, col, fi in con.execute(
                "select _id,meterid,date,value,comment,color,first from reading")]
# Reihenfolge wie in der Original-App (nach Zähler-Nummer); neue Zähler stehen oben
reihenfolge = [8, 11, 10, 9, 5, 4, 3, 2, 1]
for m in meters:
    if int(m["id"][1:]) in reihenfolge:
        m["rang"] = reihenfolge.index(int(m["id"][1:]))
daten = json.dumps(dict(meters=meters, readings=readings), ensure_ascii=False).replace("<", "\\u003c")
vorlage = open(pfad("app.html"), encoding="utf-8").read()

schreibe("index.html", vorlage.replace("/*DATEN*/", daten).replace("<!--KOPF-->", ""))
schreibe("ecas-daten.json", daten)

# ---------- eigenständige Handy-App ----------
os.makedirs(pfad("docs"), exist_ok=True)
kopf = ('<link rel="manifest" href="manifest.webmanifest">\n'
        '<meta name="theme-color" content="#000000">\n<link rel="icon" href="icon-192.png">')
app = vorlage.replace("/*DATEN*/", "").replace("<!--KOPF-->", kopf)
schreibe("docs/index.html", app)
schreibe("docs/manifest.webmanifest", json.dumps(dict(
    name="ECAS Zähler", short_name="ECAS", start_url="./", scope="./", display="standalone",
    background_color="#000000", theme_color="#000000",
    icons=[dict(src=f"icon-{g}.png", sizes=f"{g}x{g}", type="image/png") for g in (192, 512)]),
    ensure_ascii=False, indent=1))

def icon(g):
    """Einfaches Symbol: drei gelbe Balken auf Dunkelblau (PNG ohne Zusatzpakete)."""
    zeilen = b""
    for y in range(g):
        zeile = bytearray(b"\x00")
        for x in range(g):
            fx, fy = x / g, y / g
            balken = any(a <= fx < a + .14 and o <= fy < .76 for a, o in ((.22, .52), (.43, .26), (.64, .40)))
            zeile += bytes((255, 224, 130) if balken else (26, 35, 126))
        zeilen += bytes(zeile)
    teil = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    png = (b"\x89PNG\r\n\x1a\n" + teil(b"IHDR", struct.pack(">IIBBBBB", g, g, 8, 2, 0, 0, 0))
           + teil(b"IDAT", zlib.compress(zeilen, 9)) + teil(b"IEND", b""))
    open(pfad("docs", f"icon-{g}.png"), "wb").write(png)
icon(192); icon(512)

# Service Worker: erst Netz (neue Version), ohne Netz aus dem Zwischenspeicher
stand = hashlib.sha1((app + 'sw2').encode()).hexdigest()[:8]
schreibe("docs/sw.js", f"""// Offline-Betrieb der Handy-App (wird von baue_app.py erzeugt)
const CACHE = 'ecas-{stand}';
const DATEIEN = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => e.waitUntil(
  caches.open(CACHE).then(c => c.addAll(DATEIEN)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('ecas-') && n !== CACHE).map(n => caches.delete(n))))
    .then(() => self.clients.claim())));
// Netz zuerst. Ohne Netz ODER bei einer Fehlerseite (z. B. 404, weil GitHub Pages aus ist)
// kommt die gespeicherte App.
self.addEventListener('fetch', e => e.respondWith((async () => {{
  const gespeichert = () => caches.match(e.request, {{ignoreSearch: true}});
  try {{
    const antwort = await fetch(e.request, {{cache: 'no-cache'}});
    return antwort.ok ? antwort : (await gespeichert()) || antwort;
  }} catch (fehler) {{
    return (await gespeichert()) || Response.error();
  }}
}})()));
""")
print(len(meters), "Zähler,", len(readings), "Werte")
