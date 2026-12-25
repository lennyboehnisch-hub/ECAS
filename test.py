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
    g.add_init_script("if(!localStorage.getItem('ecas-design')) localStorage.setItem('ecas-design','\"alt\"')")
    g.goto(url); foto = lambda n: g.screenshot(path=f'/tmp/{n}.png')
    with g.expect_file_chooser() as fc: g.click('[data-a=import]')
    fc.value.set_files(hier/'ecas-daten.json'); g.wait_for_selector('.row'); foto(0)
    g.locator('.row').last.dispatch_event('contextmenu'); foto(1); g.mouse.click(5,5)
    g.locator('.row').last.click(); oben = lambda: g.locator('.row').first.inner_text()
    alt = oben().split()[0]
    g.click('[data-a=neu]'); g.fill('[data-w=v]','999999,5'); foto(2); g.click('[data-a=speichern]'); assert '999999,5' in oben()
    g.reload(); g.click('[data-a=tab][data-v="1"]'); assert '999999,5' in oben(), 'nach Neuladen weg'
    g.locator('.row').first.click(); g.click('[data-a=loeschen]'); g.click('[data-a=loeschen]'); assert oben().split()[0]==alt
    # alle Werte grün; bewusst gewähltes Schwarz bleibt schwarz
    assert g.locator('.row').count()==g.locator('.row.c4').count(), 'nicht alle Werte grün'; foto(20)
    g.click('[data-a=neu]'); g.fill('[data-w=v]','999999'); g.click('[data-a=farbe][data-v="2"]'); g.click('[data-a=speichern]')
    assert 'c2' in g.locator('.row').first.get_attribute('class'), 'Schwarz nicht gespeichert'
    g.locator('.row').first.click(); g.click('[data-a=loeschen]'); g.click('[data-a=loeschen]')
    g.click('[data-a=tab][data-v="2"]'); foto(3)
    g.click('[data-a=tab][data-v="3"]')
    assert g.locator('[data-a=jahr]').count()==1, '- und + noch da'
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
    # --- neues Design: umschalten, Karten, Eintragen, Löschen, Wischen ---
    g.click('[data-a=tab][data-v="0"]'); g.click('[data-a=einst]'); g.click('[data-a=design][data-v=neu]'); g.click('[data-a=zurueck]')
    g.reload(); g.wait_for_selector('.karte'); foto(10); print('Karten:', g.locator('.karte').count())
    g.locator('.rund').first.click(); g.fill('[data-w=v]','888888'); foto(11); g.click('[data-a=speichern]')
    assert '888.888' in g.locator('.karte').first.inner_text()
    g.locator('.karte .haupt').first.click(); foto(12)
    erste = lambda: g.locator('.zeileW').first.inner_text()
    g.locator('[data-a=weg]').first.click(); g.click('text=Abbrechen'); assert '888.888' in erste(), 'ohne Bestätigung gelöscht'
    g.locator('button[data-a=edit]').first.click(); g.fill('[data-w=v]','777777'); g.click('[data-a=speichern]'); assert '777.777' in erste()
    g.locator('[data-a=weg]').first.click(); g.click('[data-menue="0"]'); g.wait_for_timeout(200); assert '777.777' not in erste()
    cdp = c.new_cdp_session(g)
    def wische(x0,y0,x1,y1):
        for i in range(6):
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart' if i==0 else 'touchMove','touchPoints':[{'x':x0+(x1-x0)*i/5,'y':y0+(y1-y0)*i/5}]}); g.wait_for_timeout(30)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); g.wait_for_timeout(600)
    oben_y = lambda: g.evaluate("document.getElementById('main').scrollTop")
    wische(200,600,200,250); print('Werte gescrollt:', oben_y())
    g.click('[data-a=tab][data-v="2"]'); foto(13)
    g.click('[data-a=tab][data-v="3"]'); foto(14); jahr = lambda: g.locator('.jahr').inner_text().split()[0]
    j = int(jahr()); wische(80,500,320,505); assert int(jahr())==j-1, jahr()
    wische(320,500,80,505); assert int(jahr())==j; wische(320,500,80,505); assert int(jahr())==j, 'über letztes Jahr hinaus'
    print('Jahr wischen: ok')
    g.click('[data-a=tab][data-v="0"]'); g.click('[data-a=einst]'); foto(15); g.click('[data-a=design][data-v=alt]'); g.click('[data-a=zurueck]'); assert g.locator('.karte').count()==0
    # altes Design: Wischen direkt auf der Tabelle, neuer Wert ist auf Grün voreingestellt
    g.click('[data-a=tab][data-v="3"]'); foto(21); monat1 = lambda: g.locator('tbody td').first.inner_text()
    vorher = monat1(); wische(80,330,320,335); assert monat1()!=vorher, 'altes Design: Wischen wirkt nicht'
    wische(320,330,80,335); assert monat1()==vorher
    g.click('[data-a=tab][data-v="1"]'); g.click('[data-a=neu]')
    assert g.locator('[data-a=farbe][data-v="4"]').get_attribute('aria-pressed')=='true'
    g.click('[data-a=zurueck]'); print('Altes Design Wischen + Grün voreingestellt: ok')
    # Skala der Grafik: nach Zählerwechsel und Neustart unverändert
    stand_graph = lambda: g.evaluate("JSON.parse(localStorage.getItem('ecas-graph'))")
    g.click('[data-a=tab][data-v="2"]'); g.click('[data-a=zoom][data-v=M]')
    wische(100,500,300,500); vor = stand_graph(); assert vor['zoom']=='M' and vor['ende'], vor
    g.reload(); g.click('[data-a=tab][data-v="2"]'); assert stand_graph()==vor, stand_graph()
    g.click('[data-v=m]'); g.locator('[data-menue]').first.click(); assert stand_graph()['zoom']=='M'
    g.click('[data-a=zoom][data-v=J]'); print('Skala bleibt: ok')
    # zweites Wischen wirkt weiter; Zoomen in beide Richtungen
    def zwei(von,nach):
        def send(typ,pts): cdp.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]}); g.wait_for_timeout(30)
        send('touchStart',von)
        for k in range(1,7): send('touchMove',[(a+(x-a)*k/6,q+(y-q)*k/6) for (a,q),(x,y) in zip(von,nach)])
        send('touchEnd',[]); g.wait_for_timeout(300)
    wische(80,500,250,500); e1=stand_graph()['ende']; wische(80,500,250,500); assert stand_graph()['ende']<e1, 'zweites Wischen wirkt nicht'
    zwei([(100,500),(300,500)],[(160,500),(240,500)]); weit=stand_graph()['tage']
    zwei([(160,500),(240,500)],[(100,500),(300,500)]); nah=stand_graph()['tage']; assert nah<weit
    zwei([(196,400),(200,600)],[(196,470),(200,530)]); assert stand_graph()['tage']>nah, 'senkrechtes Zoomen'
    foto(22); print('Wischen und Zoomen: ok')
    # Y-Achse (linker Rand der Grafik) bleibt beim Wischen und Zoomen pixelgleich
    g.click('[data-a=zoom][data-v=M]')
    def achse():
        g.wait_for_timeout(300); k=g.locator('#c').bounding_box()
        return g.screenshot(clip={'x':0,'y':k['y'],'width':36,'height':k['height']-60})
    a0=achse(); wische(80,500,330,500); wische(80,500,330,500); zwei([(160,500),(240,500)],[(100,500),(300,500)])
    assert achse()==a0, 'Y-Skala hat sich geändert'; print('Y-Skala fest: ok')
    # Werteliste: kWh <-> € umschalten (letzter Zähler der Auswahl = Wärmepumpe)
    g.click('[data-a=tab][data-v="1"]'); g.click('[data-v=m]'); g.locator('[data-menue]').last.click()
    g.click('[data-v=einheit]'); foto(25); g.locator('[data-menue]').last.click()
    assert '€' in g.locator('.fuss').inner_text() and '€' in g.locator('.row').first.inner_text(); foto(26)
    g.click('[data-v=einheit]'); g.locator('[data-menue]').first.click(); assert '€' not in g.locator('.fuss').inner_text()
    print('kWh/€ in der Werteliste: ok')
    g.click('[data-a=tab][data-v="3"]'); zeile1=lambda: g.locator('tbody td').first.inner_text()
    v=zeile1(); wische(200,300,205,560); assert zeile1()!=v, 'nach unten wischen wirkt nicht'
    wische(200,560,205,300); assert zeile1()==v, 'nach oben wischen wirkt nicht'; print('Jahr hoch/runter: ok')
    wische(200,300,205,340); assert zeile1()!=v and zeile1().split()[1]!=v.split()[1], zeile1()   # ein Monat zurück
    print('Ein Monat zurück:', v, '->', zeile1()); foto(27); wische(200,340,205,300); assert zeile1()==v
    g.click('[data-a=tab][data-v="3"]'); foto(23); assert g.locator('.schnitt').count()==1
    g.click('[data-v=m]'); g.locator('[data-menue]').last.click(); foto(24); print(g.locator('.schnitt').inner_text().replace(chr(10),' | '))
    g.wait_for_timeout(1500)
    H.func.do_GET = lambda self: self.send_error(404)
    g.reload(); print('Bei 404:', g.locator('.row').count(), 'Zähler')
    srv.shutdown(); srv.server_close(); g.reload(); print('Offline:', g.locator('.row').count(), 'Zähler')
    print('Fehler:', err); b.close()
