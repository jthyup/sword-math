"""가짜 학생으로 걷기·강화·입장·탑을 시험한다. --video 로 장면별 시각도 출력."""
from testlib import *
import sys, time, tempfile

video = '--video' in sys.argv
with sync_playwright() as p:
    b = browser(p)
    size = dict(width=1152, height=648)
    opts = dict(record_video_dir=tempfile.gettempdir(), record_video_size=size) if video else {}
    ctx = b.new_context(viewport=size, **opts)
    if '--lite' in sys.argv:
        ctx.add_init_script("localStorage.setItem('sm-lite','on')")
    ctx.add_init_script('window.__roomOn=1;' + MOCK)
    url = serve(8879)
    start = time.monotonic()
    pg = ctx.new_page()
    pg.set_default_timeout(6000)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url)
    wait, js = pg.wait_for_timeout, pg.evaluate
    def mark(label):
        print(label, round(time.monotonic()-start,2), errs[:2], flush=True)
    def walk(key, ms):
        pg.keyboard.down(key)
        wait(ms)
        pg.keyboard.up(key)
        wait(240)
    def room():
        return js('__smTest.room()')
    wait(800)
    signup(pg,'김가람','1','1111')
    wait(1100)
    js("""()=>{const wear={hat:'hat_crown',body:'body_royal',leg:'leg_royal',acc:'acc_icecape',pet:'pet_dragon',trail:'trail_star',fx:'fx_rainbow'};
      __smTest.hm({cos:[...Object.values(wear),'acc_twwing'],wear,tk:30,best:100,w:{L:0},tw:{...__smTest.twg(),best:100}})}""")
    js("__smTest.warp('anvil')")
    wait(500)
    mark('walk')
    print(room()['me'],room()['S'],js('__smTest.cosSt().wear'))
    walk('ArrowLeft',1100)
    walk('ArrowRight',850)
    pg.keyboard.down('ArrowUp')
    wait(700)
    r=room()
    wait(300)
    assert r['north'] and not r['walking'] and r['walkT']==room()['walkT'], (r,errs)
    pg.keyboard.up('ArrowUp')
    walk('ArrowDown',490)
    wait(700)
    mark('forge')
    stage(pg)
    wait(700)
    for i in range(2):
        pg.click('#hammer')
        mark('swing')
        wait(1150)
    assert js('__smTest.room().scene')=='forge'
    pg.click('#roomBack')
    wait(500)
    js("__smTest.hm({wear:{...__smTest.cosSt().wear,acc:'acc_twwing',aura:'aura_tower'}})")
    js("__smTest.warp('shop')")
    wait(600)
    mark('shop')
    walk('ArrowRight',420)
    walk('ArrowLeft',420)
    if room()['near']!='shop':
        js("__smTest.warp('shop')")
        wait(300)
    assert room()['near']=='shop'
    js("document.getElementById('roomGo').click()")
    wait(3200)
    assert room()['scene']=='shop', (room(),errs)
    walk('ArrowRight',1250)
    wait(550)
    mark('tower')
    js("""()=>{__smTest.hm({w:{L:90}});document.getElementById('tabTower').click()}""")
    wait(600)
    if pg.is_visible('#twEnter'):
        pg.click('#twEnter')
    pg.click('#twGo')
    wait(3000)
    mark('battle')
    pg.wait_for_function("document.getElementById('twRes')?.classList.contains('on')",timeout=22000)
    wait(1400)
    mark('end')
    print(pg.inner_text('#twRes')[:90])
    ctx.close()
    if video:
        print(pg.video.path())
    b.close()
    assert not errs, errs
