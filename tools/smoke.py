# 핵심 기능 한 번에 시험: python tools/smoke.py
from testlib import *
U = serve(8841); ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name)
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b)
    pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '김가람', '1', '1111')
    s0 = pg.evaluate("__smTest.st()")
    for _ in range(12): solve(pg)
    s1 = pg.evaluate("__smTest.st()")
    check('문제 풀면 강화권이 늘어요', s1['tk'] > s0['tk'])
    pg.evaluate("__smTest.bt(3)"); pg.evaluate("__smTest.setBest(60)")
    pg.click('#tabBoss'); pg.wait_for_timeout(400)
    if pg.is_visible('#bhOk'): pg.click('#bhOk')
    pg.click('#bEnter'); pg.wait_for_timeout(2800); pg.click('#bAtk'); pg.wait_for_timeout(2500)
    bd = store(pg, 'sm_boss/')
    check('보스 공격이 서버에 기록돼요', any(v.get('dmg', 0) > 0 for v in bd.values()))
    pg.click('#bBack'); pg.wait_for_timeout(1200)
    ctx2, ad = page(b); ad.goto(U); ad.wait_for_timeout(900); admin(ad)
    check('관리자 로그인과 관리 탭', ad.is_visible('[data-asub="ros"]'))
    check('화면 오류 없음', not pg.errs and not ad.errs)
    if pg.errs or ad.errs: print(pg.errs, ad.errs)
print('\n모두 통과!' if ok else '\n실패한 항목이 있어요.')
