# 느린·끊기는 인터넷 시험(v1.9.3): python tools/test_slownet.py
# 대장간 배경·캐릭터·망치 그림 받기가 처음 두 번 실패해도, 다시 받아서 결국 제대로 보이는지 봐요.
from testlib import *
U = serve(8868); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
# 방 캔버스에서 벽(위쪽)과 캐릭터 자리 색을 재요
PX = """(()=>{const c=document.getElementById('roomCv'),x=c.getContext('2d'),W=c.width,H=c.height;
  const avg=(x0,y0,w,h)=>{const d=x.getImageData(x0,y0,w,h).data;let s=0;for(let i=0;i<d.length;i+=4)s+=d[i]+d[i+1]+d[i+2];return s/(d.length/4)/3};
  const r=__smTest.room(),k=W/r.W;return {wall:avg(0,Math.round(H*.25),W,Math.round(H*.2)),hero:avg(Math.max(0,Math.round((r.me.x-r.camX-10)*k)),Math.round((r.me.y-50)*k),Math.round(20*k),Math.round(45*k))}})()"""
with sync_playwright() as p:
    b = browser(p)
    ctx = b.new_context(viewport={'width': 1100, 'height': 650}); ctx.add_init_script('window.__roomOn=1;' + MOCK)
    cnt = {}
    def flaky(route, req):
        k = req.url.split('?')[0]; cnt[k] = cnt.get(k, 0) + 1
        route.abort() if cnt[k] <= 2 else route.continue_()
    for pat in ['**/forge/room.webp*', '**/hero/*.png*', '**/img/hm-*.webp*', '**/forge/anvil.png*']: ctx.route(pat, flaky)
    pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(1200); signup(pg, '김가람', '1', '1111')
    pg.evaluate("document.getElementById('tutSkip')&&document.getElementById('tutSkip').click()")
    pg.wait_for_timeout(9000)
    v = pg.evaluate(PX)
    check('배경 그림이 두 번 실패해도 다시 받아서 보여요', v['wall'] > 40, v)
    check('캐릭터 그림도 다시 받아서 새 캐릭터로 보여요', pg.evaluate("(()=>{const i=[...performance.getEntriesByType('resource')].filter(e=>e.name.includes('hero/male'));return i.length>=1})()") and pg.evaluate("__smTest.room().me.x>0"))
    check('받기를 다시 시도했어요(배경 3번째에 성공)', any('forge/room.webp' in k and n >= 3 for k, n in cnt.items()), cnt)
    pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'slownet.png'))
    # 캔버스가 지워졌다 돌아온 경우(contextrestored)를 흉내: 미리 그린 그림을 다시 만들어도 오류 없이 그려져요
    pg.evaluate("__smTest.hm({wear:{body:Object.keys(window.COS_PX||{})[0]||''}})")
    pg.evaluate("document.getElementById('roomCv').dispatchEvent(new Event('contextrestored'))"); pg.wait_for_timeout(800)
    v2 = pg.evaluate(PX)
    check('캔버스가 돌아온 뒤에도 배경·캐릭터가 그려져요', v2['wall'] > 40 and v2['hero'] > 15, v2)
    check('화면 오류 없음', not pg.errs, pg.errs[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
