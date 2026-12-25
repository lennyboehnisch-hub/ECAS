# Rauchtest: Seite am Handyformat öffnen, alle Reiter fotografieren, Fehler sammeln
import pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':390,'height':780})
    err=[]; g.on('pageerror',lambda e:err.append(str(e)))
    g.goto(pathlib.Path(__file__).with_name('index.html').resolve().as_uri())
    def foto(n): g.screenshot(path=f'/tmp/{n}.png')
    foto(0)
    g.click('[data-a=tab][data-v="1"]'); foto(1)
    g.click('[data-a=tab][data-v="2"]'); foto(2)
    g.click('[data-a=tab][data-v="3"]'); foto(3)
    g.select_option('[data-f=ansicht]','B'); foto(4)
    g.click('[data-a=tab][data-v="1"]'); g.click('[data-a=neu]'); foto(5)
    print(err)
    b.close()
