from contextlib import contextmanager
from urllib.parse import quote
from urllib.request import urlopen, Request
from threading import Thread
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
import show_xdu

@contextmanager
def local():
    s=show_xdu.ThreadingHTTPServer(('127.0.0.1',0),show_xdu.Reader)
    t=Thread(target=s.serve_forever,daemon=True)
    t.start()
    try:yield 'http://127.0.0.1:'+str(s.server_port)
    finally:s.shutdown();t.join();s.server_close()

def check(base):
    groups=json.loads((show_xdu.gallery/'chapters.json').read_text('utf8'))
    count=sum(len(row[3]) for row in groups)
    assert len(groups)==15
    for g in groups:
        for k in g[3]:
            url=base+'/'+quote(k+'.jpg')
            f=show_xdu.gallery/(k+'.jpg')
            with urlopen(Request(url,method='HEAD'),timeout=5) as resp:
                assert resp.info().get_content_type()=='image/jpeg'
                assert int(resp.getheader('Content-Length'))==f.stat().st_size
    with urlopen(base+'/shots')as resp:
        size=len(resp.read())
        assert size<350000
    movie=show_xdu.base/'dist'/show_xdu.movie
    dorm=show_xdu.base/'dist'/show_xdu.dorm
    clock=show_xdu.base/'dist'/show_xdu.clock_cut
    with urlopen(base+'/suite') as resp:
        assert resp.info().get_content_type()=='image/svg+xml'
        assert resp.read()==(show_xdu.base/'docs'/'707套间.svg').read_bytes()
    for film,alias in ((movie,'/movie'),(dorm,'/dorm'),(clock,'/clock-cut')):
        if not film.exists():continue
        total=film.stat().st_size
        for path in [alias,'/dist/'+quote(film.name)]:
            with urlopen(Request(base+path,headers={'Range':'bytes=393-1780'})) as resp:
                assert resp.status==206
                assert resp.getheader('Content-Range')==f'bytes 393-1780/{total}'
                assert resp.info().get_content_type()=='video/mp4'
                with film.open('rb') as raw:
                    raw.seek(393)
                    assert resp.read()==raw.read(1388)
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True)
        for w,h in [(1366,815),(390,844)]:
            errors=[]
            page=b.new_page(viewport={'width':w,'height':h})
            page.set_default_timeout(5200)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('response',lambda r:errors.append((r.status,r.url[:90])) if r.status>=400 else None)
            js=page.evaluate
            page.goto(base+'/shots#02')
            page.wait_for_selector('.pair:visible img')
            assert js('items.length')==count
            assert js('active.length')==len(groups[1][3])
            for n,g in enumerate(groups,1):
                page.locator('nav select').select_option(str(n))
                page.wait_for_selector('section:visible button')
                assert js('active.length')==len(g[3])
                assert js('document.body.scrollWidth<=window.innerWidth')
                if n==14:
                    page.wait_for_selector('#suiteGuide:visible')
                    assert js('Object.keys(positions).length')==10
                    assert js('Array.from(document.querySelectorAll("#layout a")).every(a=>a.getAttribute("xlink:href").split("#14-")[1] in positions)')
                    assert js("document.querySelectorAll('#suiteGuide .angles button').length") == 4
                    for key in js('Object.keys(positions)'):
                        page.locator('#suiteGuide .spots [data-key="'+key+'"]').click()
                        page.wait_for_function("""key=>{const im=document.querySelector('#suiteGuide img')
                            return im.complete && im.naturalWidth>0 && im.src===new URL(V[positions[key][1]],location.href).href}""",arg=key)
                        assert js("document.querySelector('#suiteGuide .see a').hash")=='#14-'+key
                    page.locator('#layout [aria-label="左室门口"]').first.click()
                    assert js("document.querySelector('#suiteGuide .see a').hash")=='#14-room'
                    page.locator('#suiteGuide .focused').click()
                    assert js("items[ix].name===positions.room[1]")
                    page.keyboard.press('Escape')
                if n in (2,9,14):
                    if {2:movie,9:clock,14:dorm}[n].exists():
                        selector={2:'#reel',9:'#clockReel',14:'#dormReel'}[n]
                        video=page.locator(selector+' video')
                        assert video.count()==1
                        checks=[(2,7.3),(4,12),(7,27),(0,0)] if n==2 else [(2,8.6),(6,32),(9,40.5),(10,46.4),(11,54.5),(0,0)] if n==14 else [(1,1.9),(2,3.8),(3,5.6),(0,0)]
                        for j,start in checks:
                            page.locator(selector+' .cuts button').nth(j).click()
                            page.wait_for_function("""([start,selector])=>{
                                const v=document.querySelector(selector+' video');
                                return v.readyState>=2&&!v.seeking&&!v.paused
                                    &&v.currentTime>start&&v.currentTime<start+1.5
                            }""",arg=[start,selector])
                            assert video.evaluate('v=>v.videoWidth>=1000&&v.videoHeight>=720&&v.duration>'+str({2:30,14:64,9:7}[n]))
                            video.evaluate('v=>v.pause()')
                    for button in page.locator('.pair:visible button').all():
                        button.click()
                        page.wait_for_function("Array.from(document.querySelectorAll('section:not([hidden]) .pair img')).every(i=>i.naturalWidth>0&&i.complete)")
                page.locator('section:visible .grid button').first.click()
                page.wait_for_function("document.querySelector('dialog img').complete && document.querySelector('dialog img').naturalWidth>0")
                page.keyboard.press('ArrowLeft')
                assert js('ix===active[active.length-1]')
                page.keyboard.press('Escape')
                page.wait_for_function("!document.querySelector('dialog').open")
            if js('available'):
                page.locator('nav #allDoors').click()
                for i in range(1,15):
                    page.locator('#doorView .numbers button').nth(i-1).click()
                    page.wait_for_function("Array.from(document.querySelectorAll('#doorView img')).every(i=>i.naturalWidth>0&&i.complete)")
                    assert js("document.querySelectorAll('#doorView img').length===6 && active.every(i=>i>=0)")
                    assert js("document.body.scrollWidth<=window.innerWidth && location.hash==='#door-'+doorNumber")
                    slider=page.locator('#doorView input')
                    slider.focus()
                    page.keyboard.press('ArrowRight')
                    assert js("document.querySelector('#doorView input').value==='51'")
                    if i in (1,14):
                        page.locator('#doorView .grid button').first.click()
                        assert js('ix===active[2]')
                        page.keyboard.press('ArrowLeft')
                        assert js('ix===active[1]')
                        page.keyboard.press('Escape')
                        page.wait_for_function("!document.querySelector('dialog').open")
                page.locator('nav button[data-group="14"]').click()
                assert js("document.querySelector('#doorView').hidden && active.length===groups[13][3].length")
            assert not errors,errors
            for url in js("Array.from(new Set([...document.querySelectorAll('a[href*=html]')].map(x=>x.href.split('#')[0])))"):
                with urlopen(Request(url,method='HEAD')) as resp:
                    assert resp.status==200
            print('Album',w,'pixels,',len(groups),'maps,',count,'original shots,',size,'bytes of HTML.',flush=True)
            page.close()
        b.close()

if __name__=='__main__':
    with local() as url:check(url)
