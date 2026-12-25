# Test der Handy-App über einen lokalen Webserver: Import, alle Reiter,
# Eintragen/Ändern/Löschen, Neuladen, offline. Aufruf nach baue_app.py.
import pathlib, threading, functools, http.server
from playwright.sync_api import sync_playwright
hier = pathlib.Path(__file__).resolve().parent
H = functools.partial(type('H',(http.server.SimpleHTTPRequestHandler,),{'log_message':lambda *a:None}), directory=hier/'docs')
srv = http.server.ThreadingHTTPServer(('127.0.0.1',0), H); threading.Thread(target=srv.serve_forever,daemon=True).start()
url = f'http://localhost:{srv.server_port}/'
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={'width':393,'height':800}, has_touch=True); g = c.new_page(); g.set_default_timeout(15000)
    err = []; g.on('pageerror', lambda e: err.append(str(e)))
    g.goto(url); foto = lambda n: g.screenshot(path=f'/tmp/{n}.png')
    with g.expect_file_chooser() as fc: g.click('[data-a=import]')
    fc.value.set_files(hier/'ecas-daten.json'); g.wait_for_selector('.row'); foto(0)
    g.locator('.row').last.dispatch_event('contextmenu'); foto(1); g.mouse.click(5,5)
    g.locator('.row').last.click(); oben = lambda: g.locator('.row').first.inner_text()
    alt = oben().split()[0]
    g.click('[data-a=neu]'); g.fill('[data-w=v]','999999,5'); foto(2); g.click('[data-a=speichern]'); assert '999999,5' in oben()
    g.reload(); g.click('[data-a=tab][data-v="1"]'); assert '999999,5' in oben(), 'nach Neuladen weg'
    g.locator('.row').first.click(); g.click('[data-a=loeschen]'); g.click('[data-a=loeschen]'); assert oben().split()[0]==alt
    g.click('[data-a=tab][data-v="2"]'); foto(3)
    g.click('[data-a=tab][data-v="3"]')
    for _ in range(7): g.click('[data-a=jahr][data-v="-1"]')
    foto(4)
    # Auswahllisten, Zähler-Details und alle Zähler durchklicken
    g.click('[data-a=tab][data-v="0"]'); g.locator('.row').first.dispatch_event('contextmenu'); g.click('text=Zähler editieren'); foto(5); g.click('[data-a=zspeichern]')
    g.click('[data-a=tab][data-v="0"]')
    for i in range(g.locator('.row').count()):
        g.click('[data-a=tab][data-v="0"]'); g.locator('.row').nth(i).click()
        for t in '23': g.click(f'[data-a=tab][data-v="{t}"]')
    g.click('[data-a=tab][data-v="0"]'); g.locator('.row').first.dispatch_event('contextmenu')
    with g.expect_download() as d: g.click('text=Alle Werte exportieren')
    print('CSV-Zeilen:', len(open(d.value.path(),encoding='utf-8-sig').read().splitlines()))
    g.wait_for_timeout(1500); srv.shutdown(); srv.server_close(); g.reload(); print('Offline:', g.locator('.row').count(), 'Zähler')
    print('Fehler:', err); b.close()
