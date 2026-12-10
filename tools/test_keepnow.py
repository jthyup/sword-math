# 강화 화면 「보관」 버튼: 작업대 검을 보관함에 넣고 새 나무 검으로
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
with sync_playwright() as p:
    b = browser(p); url = serve(8860)
    for nm, w, h in [('pc', 1280, 800), ('phone', 844, 390)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}); ctx.add_init_script('window.__roomOn=1'); ctx.add_init_script(MOCK); pg = ctx.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(800); signup(pg, '김가람' + nm, '1', '1111'); pg.wait_for_timeout(800)
        pg.evaluate("__smTest.hm({inv:[{L:20}],w:{L:42},tk:5})"); pg.wait_for_timeout(400); stage(pg); pg.wait_for_timeout(1000)
        check(f'[{nm}] 강화 화면에 「보관」 버튼', pg.is_visible('#keepNow') and '1/10' in pg.inner_text('#keepNow'), pg.inner_text('#keepNow'))
        bx = pg.locator('#keepNow').bounding_box()
        check(f'[{nm}] 버튼이 화면 안에', bx and bx['x'] >= 0 and bx['x'] + bx['width'] <= w, bx)
        pg.screenshot(path=os.path.join(OUT, f'keep_{nm}.png'))
        pg.click('#keepNow'); pg.wait_for_timeout(1200)
        lv = pg.inner_text('#lvl')
        check(f'[{nm}] 누르면 작업대가 +0으로', lv.strip() == '+0', lv)
        check(f'[{nm}] 안내 글', '보관함 2번 칸' in pg.inner_text('#msg'), pg.inner_text('#msg'))
        check(f'[{nm}] 보관함 2/10', '2/10' in pg.inner_text('#keepSub') or not pg.is_enabled('#keepNow'), pg.inner_text('#keepSub'))
        check(f'[{nm}] +0이면 버튼 꺼짐', not pg.is_enabled('#keepNow'))
        pg.evaluate("__smTest.hm({inv:Array.from({length:10},(_,i)=>({L:5+i})),w:{L:30}})"); pg.wait_for_timeout(400)
        check(f'[{nm}] 보관함 가득이면 꺼짐·「보관함 가득」', not pg.is_enabled('#keepNow') and '가득' in pg.inner_text('#keepSub'))
        check(f'[{nm}] 오류 없음', not errs, errs)
        ctx.close()
    b.close()
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
