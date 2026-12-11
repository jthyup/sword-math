# 강화 화면 「5장 강화」「10장 강화」「연속 강화」(중지하기)
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
B5 = '#multiHit [data-multi="5"]'; B10 = '#multiHit [data-multi="10"]'; BC = '#multiHit [data-multi="0"]'
with sync_playwright() as p:
    b = browser(p); url = serve(8861)
    for nm, w, h in [('pc', 1280, 800), ('phone', 844, 390)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}); ctx.add_init_script('window.__roomOn=1'); ctx.add_init_script(MOCK); pg = ctx.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(800); signup(pg, '김가람' + nm, '1', '1111'); pg.wait_for_timeout(800)
        pg.evaluate("__smTest.hm({w:{L:0},tk:30,ward:0})"); pg.wait_for_timeout(400); stage(pg); pg.wait_for_timeout(1000)
        for sel in (B5, B10, BC):
            bx = pg.locator(sel).bounding_box()
            check(f'[{nm}] {sel[-3:]} 버튼 보이고 화면 안', pg.is_visible(sel) and bx and bx['x'] >= 0 and bx['x'] + bx['width'] <= w, bx)
        pg.screenshot(path=os.path.join(OUT, f'multi_{nm}.png'))
        # 5장 강화 (+0~+4는 파괴 0%)
        pg.click(B5); pg.wait_for_timeout(600)
        check(f'[{nm}] 누르면 「중지」로 바뀜', '중지' in pg.inner_text(B5), pg.inner_text(B5))
        check(f'[{nm}] 도는 동안 강화·다른 버튼 꺼짐', not pg.is_enabled('#hammer') and not pg.is_enabled(B10) and not pg.is_enabled(BC))
        pg.wait_for_function("!document.querySelector('#multiHit .run')", timeout=30000); pg.wait_for_timeout(300)
        st = pg.evaluate("__smTest.st()")
        check(f'[{nm}] 5장 강화 → 강화권 25장', st['tk'] == 25, st['tk'])
        check(f'[{nm}] 결과 안내', '5장 강화 5번' in pg.inner_text('#fb'), pg.inner_text('#fb'))
        check(f'[{nm}] 끝나면 버튼 원래대로', pg.inner_text(B5).strip() == '5장 강화' and pg.is_enabled('#hammer'))
        # 연속 강화 → 중지하기
        pg.click(BC); pg.wait_for_timeout(2500)
        check(f'[{nm}] 연속 강화 중 「중지하기」', '중지하기' in pg.inner_text(BC), pg.inner_text(BC))
        pg.screenshot(path=os.path.join(OUT, f'multi_run_{nm}.png'))
        pg.click(BC); pg.wait_for_function("!document.querySelector('#multiHit .run')", timeout=10000); pg.wait_for_timeout(300)
        st2 = pg.evaluate("__smTest.st()"); used = 25 - st2['tk']
        check(f'[{nm}] 중지하면 멈춤', 1 <= used <= 4 and '중지했어요' in pg.inner_text('#fb'), (used, pg.inner_text('#fb')))
        pg.wait_for_timeout(1500)
        check(f'[{nm}] 멈춘 뒤 더 안 씀', pg.evaluate("__smTest.st()")['tk'] == st2['tk'])
        # 강화권 2장일 때 10장 강화 → 2번 하고 멈춤
        pg.evaluate("__smTest.hm({tk:2,w:{L:0}})"); pg.wait_for_timeout(300)
        pg.click(B10); pg.wait_for_function("!document.querySelector('#multiHit .run')", timeout=20000); pg.wait_for_timeout(300)
        check(f'[{nm}] 강화권 떨어지면 멈춤', pg.evaluate("__smTest.st()")['tk'] == 0 and '떨어졌' in pg.inner_text('#fb'), pg.inner_text('#fb'))
        check(f'[{nm}] 강화권 0이면 버튼 꺼짐', not pg.is_enabled(B5) and not pg.is_enabled(BC))
        # 파괴되면 멈춤: 파멸 망치 + 높은 단계
        pg.evaluate("__smTest.hm({tk:50,w:{L:60},ham:'ruin',hams:['ruin'],ward:0})"); pg.wait_for_timeout(300)
        pg.click(BC)
        for _ in range(600):
            if pg.is_visible('.collectbtn'): pg.click('.collectbtn')
            if not pg.evaluate("!!document.querySelector('#multiHit .run')"): break
            pg.wait_for_timeout(300)
        pg.wait_for_timeout(800)
        t = pg.inner_text('#fb')
        check(f'[{nm}] 검이 부서지면 멈춤', '부서졌어요' in t and pg.inner_text('#lvl').strip() == '+0', t)
        check(f'[{nm}] 오류 없음', not errs, errs)
        ctx.close()
    b.close()
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
