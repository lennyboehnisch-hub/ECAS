# Prüft Eintragen, Ändern, Löschen und CSV-Export mit einer nachgebauten Datenbank
import pathlib
from playwright.sync_api import sync_playwright
MOCK = """
window.store={readings:{},meters:{}}; window.cb={};
const push=s=>cb[s]&&cb[s]({docs:Object.values(store[s]).map(o=>({data:()=>o}))});
window.claude={use:async n=> n==='db'?{doc:p=>{const [s,i]=p.split('/');return{set:async o=>{store[s][i]=o;push(s)}}},
 collection:s=>({onSnapshot:f=>{cb[s]=f;push(s)}})}:{save:async o=>{window.csv=o.data}}};
"""
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':390,'height':780}); err=[]
    g.on('pageerror',lambda e:err.append(str(e))); g.add_init_script(MOCK)
    g.goto(pathlib.Path(__file__).with_name('index.html').resolve().as_uri())
    g.click('[data-a=waehle][data-v=m3]')
    alt=g.locator('.row').first.inner_text().split()[0]
    g.click('[data-a=neu]'); g.fill('[data-w=v]','999999,5'); g.click('[data-a=speichern]')
    oben=g.locator('.row').first.inner_text(); assert '999.999,5' in oben, oben
    g.locator('.row').first.click(); g.fill('[data-w=v]','888888'); g.click('[data-a=speichern]')
    assert '888.888' in g.locator('.row').first.inner_text()
    g.locator('.row').first.click(); g.click('[data-a=loeschen]'); g.click('[data-a=loeschen]')
    assert g.locator('.row').first.inner_text().split()[0]==alt
    g.click('[data-a=tab][data-v="0"]'); g.click('[data-a=export]'); g.wait_for_timeout(200)
    print('Zeilen CSV:', g.evaluate('csv.split("\\n").length'))
    g.click('[data-a=tab][data-v="2"]'); g.screenshot(path='/tmp/g.png')
    for z in ['A','M','W','J']: g.click(f'[data-a=zoom][data-v={z}]')
    for m in range(1,12):
        if g.locator(f'[data-f=m] option[value=m{m}]').count():
            g.select_option('[data-f=m]',f'm{m}')
            for t in '123': g.click(f'[data-a=tab][data-v="{t}"]')
    print('Fehler:',err)
    b.close()
