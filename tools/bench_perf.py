# 저사양 흉내 성능 재기: python tools/bench_perf.py   (CPU를 6배 느리게 하고 화면마다 초당 화면 수·바쁜 시간·DB 쓰기 횟수를 재요)
from testlib import *
import json, sys
U = serve(8857)
CNT = """
window.__raf=0;(function f(){window.__raf++;requestAnimationFrame(f)})();
"""
def run(pg, cdp, sec=4, repeat=None):
    def m(): return {x['name']: x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    a = m(); f0 = pg.evaluate('__raf')
    pg.wait_for_timeout(int(sec*1000))
    z = m(); f1 = pg.evaluate('__raf')
    dt = z['Timestamp'] - a['Timestamp']
    return dict(fps=round((f1-f0)/dt, 1), busy=round((z['TaskDuration']-a['TaskDuration'])/dt*100), script=round((z['ScriptDuration']-a['ScriptDuration'])/dt*100))
def show(n, r): print(f"{n:<22} 초당 {r['fps']:>5}장  바쁨 {r['busy']:>3}%  스크립트 {r['script']:>3}%")
with sync_playwright() as p:
    b = browser(p)
    ctx = b.new_context(viewport={'width': 1366, 'height': 768})
    ctx.add_init_script('window.__roomOn=1;try{localStorage.removeItem("sm-room")}catch(e){}'); ctx.add_init_script(MOCK); ctx.add_init_script(CNT)
    if 'lite' in sys.argv: ctx.add_init_script('try{localStorage.setItem("sm-lite","on")}catch(e){}')
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    cdp = ctx.new_cdp_session(pg); cdp.send('Performance.enable')
    pg.goto(U); pg.wait_for_timeout(1500)
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': 6})
    show('로그인 화면', run(pg, cdp))
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
    signup(pg, '박도윤', '1', '3333'); pg.wait_for_timeout(900)
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': 6}); pg.wait_for_timeout(1500)
    show('대장간 방(가만히)', run(pg, cdp))
    pg.keyboard.down('ArrowRight'); show('대장간 방(걷기)', run(pg, cdp, 2)); pg.keyboard.up('ArrowRight')
    pg.evaluate("__smTest.warp('anvil')"); pg.wait_for_timeout(600)
    pg.evaluate("document.getElementById('roomGo').click()"); pg.wait_for_timeout(1500)
    show('강화 화면', run(pg, cdp))
    pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'bench_forge.png'))
    print('errors:', errs[:3])
    b.close()
