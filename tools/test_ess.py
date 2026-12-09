# 보스 정수 상점 시험: 정수로 강화권·보스 전용 염색 사기
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
with sync_playwright() as p:
    b = browser(p); url = serve(8850)
    ctx, pg = page(b); pg.goto(url); pg.wait_for_timeout(800)
    signup(pg, '김가람', '1', '1111')
    pg.evaluate("__smTest.hm({ess:20,tk:0})")
    pg.click('#tabBoss'); pg.wait_for_timeout(500)
    if pg.is_visible('#bhOk'): pg.click('#bhOk')
    check('보스 입구에 정수 상점', pg.locator('.essbox').count() == 1 and '20' in pg.inner_text('.essme'))
    pg.click('[data-essbuy="tk"]'); pg.wait_for_timeout(300)
    st = pg.evaluate("__smTest.cosSt()")
    check('강화권 5장 = 정수 4', st['ess'] == 16 and st['tk'] == 5, st.get('ess'))
    pg.click('[data-essbuy="dye_lava"]'); pg.wait_for_timeout(300)
    st = pg.evaluate("__smTest.cosSt()")
    check('화산 불꽃 머리 = 정수 15, 바로 물들임', pg.evaluate("__smTest.cosSt().ess") == 1 and 'dye_lava' in st['cos'] and st['wear'].get('dye') == 'dye_lava', st)
    check('정수 모자라면 버튼 꺼짐', pg.is_disabled('[data-essbuy="wd"]'))
    pg.locator('.essbox').screenshot(path=os.path.join(OUT, 'ess_shop.png'))
    check('오류 없음', not pg.errs, pg.errs)
    b.close()
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
