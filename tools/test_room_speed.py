# 화면 크기가 달라도 방(680×200칸)과 걷는 속도가 같은지: python tools/test_room_speed.py
from testlib import *
U = serve(8853); ok = True
SHOT = os.environ.get('TEMP', HERE)
res = {}
with sync_playwright() as p:
    b = browser(p)
    for name, vp in (('노트북', (1280, 800)), ('큰모니터', (1920, 1080)), ('태블릿가로', (1180, 820)), ('태블릿세로', (820, 1180))):
        ctx = b.new_context(viewport={'width': vp[0], 'height': vp[1]}); ctx.add_init_script('window.__roomOn=1;try{localStorage.removeItem("sm-room")}catch(e){}'); ctx.add_init_script(MOCK)
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(U); pg.wait_for_timeout(800); signup(pg, '박도윤', '1', '3333'); pg.wait_for_timeout(900)
        R = pg.evaluate("window.__smTest.room()"); x0 = R['me']['x']
        pg.keyboard.down('ArrowRight'); pg.wait_for_timeout(1000); pg.keyboard.up('ArrowRight')
        R2 = pg.evaluate("window.__smTest.room()"); d = R2['me']['x'] - x0
        res[name] = d
        cw = pg.evaluate("(()=>{const c=document.getElementById('roomCv').getBoundingClientRect(),r=document.getElementById('room').getBoundingClientRect();return [c.height,r.height]})()")
        good = R['WW'] == 680 and R['H'] == 200 and abs(cw[0] - cw[1]) < 2 and not errs
        ok &= good; print(('✅ ' if good else '❌ ') + f"[{name}] 방 {R['WW']}×{R['H']}칸, 한 화면에 {R['W']}칸, 배율 {R['S']:.2f}, 1초에 {d:.0f}칸 이동")
        pg.screenshot(path=os.path.join(SHOT, f'room_sz_{name}.png'))
        ctx.close()
    b.close()
lo, hi = min(res.values()), max(res.values())
same = hi - lo < hi * .15
ok &= same; print(('✅ ' if same else '❌ ') + f'기기마다 걷는 속도가 같아요 ({lo:.0f}~{hi:.0f}칸/초)')
print('\n모두 통과!' if ok else '\n실패한 항목이 있어요.')
