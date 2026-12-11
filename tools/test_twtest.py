# 테스트 모드(창조주)에서 시험의 탑: 입장권 무제한·층 자유 이동·메달 넉넉히, 끝내면 원래대로: python tools/test_twtest.py
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
with sync_playwright() as p:
    b = browser(p); U = serve(8876); ctx, pg = page(b)
    pg.goto(U); pg.wait_for_timeout(800); admin(pg); pg.wait_for_timeout(1500)
    if pg.is_visible('#hHome'): pg.click('#hHome'); pg.wait_for_timeout(600)
    pg.evaluate("document.getElementById('testOn').click()"); pg.wait_for_timeout(1500)
    pg.evaluate("document.getElementById('tabTower').hidden=false"); pg.evaluate("document.getElementById('tabTower').click()"); pg.wait_for_timeout(800)
    if pg.is_visible('#twEnter'): pg.click('#twEnter'); pg.wait_for_timeout(1500)
    t = pg.inner_text('#tabPanels') if pg.locator('#tabPanels').count() else pg.inner_text('body')
    check('입장권 ∞(테스트)', '∞' in t and '테스트' in t)
    check('10층씩 이동 버튼', pg.is_visible('#twNext10'))
    for i in range(12): pg.evaluate("document.getElementById('twNext10')&&document.getElementById('twNext10').click()"); pg.wait_for_timeout(80)
    check('100층까지 갈 수 있어요', '100층' in pg.inner_text('body'))
    med = pg.evaluate("__smTest.twg().med"); check('메달 넉넉히', med >= 999000, med)
    pg.screenshot(path=os.path.join(sys.argv[1] if len(sys.argv) > 1 else '.', 'twtest.png'))
    check('오류 없음', not pg.errs, pg.errs[:2])
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
