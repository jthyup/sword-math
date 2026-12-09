# 망치 강화 시험(v1.7.1): python tools/test_hammer.py
from testlib import *
U = serve(8844); ok = True
SHOT = os.environ.get('TEMP', HERE)
def check(name, cond):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name)
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b, 1100, 1000)
    pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '김가람', '1', '1111')
    # 드워프 망치를 사서 주 망치로 들고, 골드·조각을 넉넉히 줘요
    pg.evaluate("__smTest.hm({gold:200000,frag:200,hams:['stone','iron','dwarf'],ham:'dwarf'})")
    pg.evaluate("__smTest.go('equip')"); pg.wait_for_timeout(400)
    pg.click('[data-eqsel="dwarf"]'); pg.wait_for_timeout(300)
    box = pg.inner_text('.hamup')
    check('강화 칸이 보이고 다음 단계 효과가 나와요', '+0 → +1' in box and '파괴 확률 21% 감소' in box and '1,600 골드' in box)
    g0 = pg.evaluate("__smTest.hm().gold")
    pg.click('[data-hamup="dwarf"]'); pg.wait_for_timeout(300)
    s1 = pg.evaluate("__smTest.hm()")
    check('강화하면 +1이 되고 골드가 줄어요', s1['hamLv'].get('dwarf') == 1 and s1['gold'] == g0 - 1600)
    check('주 망치 효과가 세져요 (파괴 21% 감소, 강화 +2.1%p)', abs(s1['cur']['boomCut'] - 0.21) < 1e-9 and abs(s1['cur']['up'] - 2.1) < 1e-9)
    for _ in range(3): pg.click('[data-hamup="dwarf"]'); pg.wait_for_timeout(200)
    s4 = pg.evaluate("__smTest.hm()")
    check('+4부터 검 조각도 써요', s4['hamLv']['dwarf'] == 4 and s4['frag'] == 200 - (5 + 5 * 2))
    pg.screenshot(path=os.path.join(SHOT, 'hammer_up.png'))
    pg.click('[data-hamup="dwarf"]'); pg.wait_for_timeout(300)
    s5 = pg.evaluate("__smTest.hm()")
    check('+5 드워프: 파괴 25% 감소, +6도 열려 있어요', abs(s5['cur']['boomCut'] - 0.25) < 1e-9 and '+5 → +6' in pg.inner_text('.hamup'))
    pg.evaluate("__smTest.hm({gold:999999,frag:999})"); pg.wait_for_timeout(200)
    f5 = pg.evaluate("__smTest.hm().frag"); pg.click('[data-hamup="dwarf"]'); pg.wait_for_timeout(300)
    check('+6은 조각 1.5배(드워프 45개)', pg.evaluate("__smTest.hm().frag") == f5 - 45)
    for _ in range(4): pg.click('[data-hamup="dwarf"]'); pg.wait_for_timeout(200)
    s5 = pg.evaluate("__smTest.hm()")
    check('+10이 최대예요', s5['hamLv']['dwarf'] == 10 and '최대 단계' in pg.inner_text('.hamup') and pg.locator('[data-hamup]').count() == 0)
    check('+10 드워프: 파괴 30% 감소', abs(s5['cur']['boomCut'] - 0.30) < 1e-9)
    pg.screenshot(path=os.path.join(SHOT, 'hammer_max.png'))
    # 돈이 모자라면 버튼이 꺼져요
    pg.evaluate("__smTest.hm({gold:10,frag:0})"); pg.click('[data-eqsel="iron"]'); pg.wait_for_timeout(200)
    check('골드가 모자라면 강화 버튼이 꺼져요', pg.is_disabled('[data-hamup="iron"]'))
    # 파괴 감소 최대 60%
    pg.evaluate("__smTest.hm({hams:['stone','iron','dwarf','void'],ham:'void',ham2:'dwarf',hamLv:{void:10,dwarf:10}})")
    check('파괴 감소는 합쳐서 60%를 넘지 않아요', pg.evaluate("__smTest.hm().cut") <= 0.6 + 1e-9)
    # 저장했다가 다시 불러와도 단계가 남아요
    pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_timeout(1200)
    if pg.is_visible('#gate'): login(pg, '김가람', '1111'); pg.keyboard.press('Escape')  # 가짜 서버는 새로고침하면 로그아웃돼요
    check('새로고침해도 단계가 남아요', pg.evaluate("__smTest.hm().hamLv").get('dwarf') == 10)
    check('화면 오류 없음', not pg.errs)
    if pg.errs: print(pg.errs)
print('\n모두 통과!' if ok else '\n실패한 항목이 있어요.')
